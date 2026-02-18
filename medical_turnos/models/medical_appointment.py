import logging
import uuid
from datetime import datetime, time, timedelta

from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)


class MedicalAppointment(models.Model):
    _name = 'medical.appointment'
    _description = 'Turno Médico'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'appointment_date desc, appointment_time desc'

    name = fields.Char(
        'Número', 
        required=True, 
        copy=False, 
        readonly=True, 
        default='Nuevo'
    )
    
    agenda_type = fields.Selection([
        ('consultation', 'Consulta Médica'),
        ('imaging', 'Diagnóstico por Imágenes'),
        ('other', 'Otro Servicio'),
    ], string='Tipo', default='consultation', required=True, tracking=True)

    doctor_id = fields.Many2one(
        'res.partner', 
        string='Médico / Responsable', 
        domain=[('is_doctor', '=', True)], 
        tracking=True
    )
    patient_id = fields.Many2one(
        'res.partner', 
        string='Paciente',
        domain=[('is_patient', '=', True)], 
        tracking=True
    )
    specialty_id = fields.Many2one(
        'medical.specialty', 
        string='Especialidad'
    )
    modality_id = fields.Many2one(
        'medical.modality',
        string='Modalidad / Equipo',
        tracking=True
    )
    location_id = fields.Many2one(
        'medical.office', 
        string='Consultorio'
    )
    branch_id = fields.Many2one(
        'medical.branch',
        string='Sucursal',
        related='location_id.branch_id',
        store=True,
        readonly=True
    )
    sector_id = fields.Many2one(
        'medical.sector',
        string='Piso',
        related='location_id.sector_id',
        store=True,
        readonly=True
    )
    area_id = fields.Many2one(
        'medical.area',
        string='Área',
        related='location_id.area_id',
        store=True,
        readonly=True
    )
    prestadora_id = fields.Many2one(
        'medical.prestadora', 
        string='Obra Social'
    )
    prestadora_plan = fields.Char(
        string='Plan'
    )
    
    appointment_date = fields.Date(
        'Fecha', 
        required=True, 
        tracking=True
    )
    appointment_time = fields.Float(
        'Hora', 
        required=True, 
        tracking=True
    )
    duration = fields.Integer(
        'Duración (min)', 
        default=30
    )
    
    appointment_datetime = fields.Datetime(
        'Fecha y Hora', 
        compute='_compute_datetime', 
        store=True,
        readonly=False
    )
    appointment_end_time = fields.Float(
        'Hora Fin',
        compute='_compute_end_time',
        store=True
    )
    appointment_end_datetime = fields.Datetime(
        'Fecha y Hora Fin',
        compute='_compute_end_datetime',
        store=True
    )
    
    state = fields.Selection([
        ('draft', 'Borrador'),
        ('reserved', 'Reservado'),
        ('confirmed', 'Confirmado'),
        ('done', 'Finalizado'),
        ('no_show', 'No Asistió'),
        ('canceled', 'Cancelado')
    ], string='Estado', default='draft', tracking=True, index=True)
    
    notes = fields.Text('Observaciones')
    cancellation_reason = fields.Text('Motivo Cancelación')
    
    booking_source = fields.Selection([
        ('backend', 'Backend'),
        ('portal', 'Portal'),
        ('web', 'Web Pública')
    ], string='Origen', default='backend')
    
    requires_confirmation = fields.Boolean(
        'Requiere Confirmación',
        default=True
    )
    confirmation_token = fields.Char(
        'Token de Confirmación',
        copy=False
    )
    confirmation_date = fields.Datetime(
        'Fecha de Confirmación',
        readonly=True
    )
    
    reminder_sent = fields.Boolean(
        'Recordatorio Enviado',
        default=False
    )
    reminder_sent_date = fields.Datetime(
        'Fecha Envío Recordatorio'
    )

    @api.onchange('patient_id')
    def _onchange_patient_id(self):
        """Auto-fill prestadora from patient's data"""
        if self.patient_id:
            self.prestadora_id = self.patient_id.patient_prestadora_id
            self.prestadora_plan = self.patient_id.patient_prestadora_plan
        else:
            self.prestadora_id = False
            self.prestadora_plan = False

    @api.onchange('doctor_id')
    def _onchange_doctor_id(self):
        """Auto-fill specialty from doctor's specialties"""
        if self.doctor_id and self.doctor_id.specialty_ids:
            if not self.specialty_id or self.specialty_id not in self.doctor_id.specialty_ids:
                self.specialty_id = self.doctor_id.specialty_ids[0]
        elif not self.doctor_id:
            self.specialty_id = False

    @api.onchange('modality_id')
    def _onchange_modality_id(self):
        """Auto-fill location from modality"""
        if self.modality_id and self.modality_id.location_id:
            self.location_id = self.modality_id.location_id

    @api.constrains('agenda_type', 'doctor_id', 'modality_id')
    def _check_type_fields(self):
        for rec in self:
            if rec.state in ('canceled', 'no_show'):
                continue
            if rec.agenda_type == 'consultation' and not rec.doctor_id:
                raise ValidationError('Los turnos de consulta médica requieren un médico.')
            if rec.agenda_type == 'imaging' and not rec.modality_id:
                raise ValidationError('Los turnos de imágenes requieren una modalidad/equipo.')

    @api.constrains('doctor_id', 'appointment_date', 'appointment_time', 'state')
    def _check_agenda_block_overlap(self):
        """Verify appointment doesn't overlap with confirmed agenda blocks"""
        AgendaBlock = self.env['medical.agenda.block']
        for rec in self:
            if rec.state in ('canceled', 'no_show'):
                continue
            if not rec.doctor_id or not rec.appointment_date:
                continue
            blocks = AgendaBlock.search([
                ('doctor_id', '=', rec.doctor_id.id),
                ('state', '=', 'confirmed'),
                ('date_from', '<=', rec.appointment_date),
                ('date_to', '>=', rec.appointment_date),
            ])
            for block in blocks:
                if block.all_day:
                    raise ValidationError(
                        f'El médico {rec.doctor_id.name} tiene un bloqueo de agenda '
                        f'({block.name}) para el día {rec.appointment_date}.'
                    )
                if (block.time_from and block.time_to and
                        rec.appointment_time >= block.time_from and
                        rec.appointment_time < block.time_to):
                    raise ValidationError(
                        f'El médico {rec.doctor_id.name} tiene un bloqueo de agenda '
                        f'({block.name}) en ese horario.'
                    )

    _unique_consultation = models.Constraint(
        'UNIQUE(doctor_id, appointment_date, appointment_time)',
        'Ya existe un turno para este médico en esta fecha y hora.',
    )
    _unique_imaging = models.Constraint(
        'UNIQUE(modality_id, appointment_date, appointment_time)',
        'Ya existe un turno para esta modalidad en esta fecha y hora.',
    )

    @api.depends('appointment_date', 'appointment_time')
    def _compute_datetime(self):
        for rec in self:
            if rec.appointment_date and rec.appointment_time is not False:
                hours = int(rec.appointment_time)
                minutes = int((rec.appointment_time % 1) * 60)
                rec.appointment_datetime = datetime.combine(
                    rec.appointment_date, time(hour=hours, minute=minutes)
                )
            else:
                rec.appointment_datetime = False

    @api.depends('appointment_time', 'duration')
    def _compute_end_time(self):
        for rec in self:
            if rec.appointment_time is not False and rec.duration:
                rec.appointment_end_time = rec.appointment_time + (rec.duration / 60.0)
            else:
                rec.appointment_end_time = False

    @api.depends('appointment_datetime', 'duration')
    def _compute_end_datetime(self):
        for rec in self:
            if rec.appointment_datetime and rec.duration:
                rec.appointment_end_datetime = rec.appointment_datetime + timedelta(minutes=rec.duration)
            else:
                rec.appointment_end_datetime = False

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'medical.appointment') or 'Nuevo'
            if not vals.get('confirmation_token'):
                vals['confirmation_token'] = str(uuid.uuid4())
        return super().create(vals_list)

    def action_reserve(self):
        """Reservar turno"""
        self.ensure_one()
        if self.state != 'draft':
            raise UserError('Solo se pueden reservar turnos en borrador.')
        self.write({'state': 'reserved'})
        return True

    def action_confirm(self):
        """Confirmar turno"""
        self.ensure_one()
        if self.state != 'reserved':
            raise UserError('Solo se pueden confirmar turnos reservados.')
        self.write({
            'state': 'confirmed',
            'confirmation_date': fields.Datetime.now()
        })
        return True

    def action_done(self):
        """Finalizar turno"""
        self.ensure_one()
        self.write({'state': 'done'})
        return True

    def action_no_show(self):
        """Marcar como no asistió"""
        self.ensure_one()
        if self.state not in ['confirmed', 'reserved']:
            raise UserError('Solo se puede marcar no asistió en turnos confirmados o reservados.')
        self.write({'state': 'no_show'})
        return True

    def action_cancel(self):
        """Cancelar turno"""
        self.ensure_one()
        if self.state == 'done':
            raise UserError('No se puede cancelar un turno finalizado.')
        self.write({'state': 'canceled'})
        return True

    def action_draft(self):
        """Volver a borrador"""
        self.ensure_one()
        if self.state not in ['canceled']:
            raise UserError('Solo se pueden pasar a borrador turnos cancelados.')
        self.write({'state': 'draft'})
        return True

    # ─── Cron Methods ──────────────────────────────────────────────

    @api.model
    def _cron_send_reminders(self, days_before=2):
        """Send reminder emails for appointments X days from now.
        
        Finds reserved (unconfirmed) appointments happening in `days_before` days
        that haven't received a reminder yet, and sends the reminder email.
        """
        target_date = fields.Date.today() + timedelta(days=days_before)
        appointments = self.search([
            ('state', '=', 'reserved'),
            ('appointment_date', '=', target_date),
            ('reminder_sent', '=', False),
        ])

        if not appointments:
            _logger.info('Cron recordatorios: no hay turnos para recordar.')
            return

        template = self.env.ref(
            'medical_appointment_portal.mail_template_appointment_reminder',
            raise_if_not_found=False
        )

        sent_count = 0
        for appointment in appointments:
            if template and appointment.patient_id and appointment.patient_id.email:
                try:
                    template.send_mail(appointment.id, force_send=True)
                    sent_count += 1
                except Exception as e:
                    _logger.warning(
                        'Error enviando recordatorio para turno %s: %s',
                        appointment.name, str(e)
                    )
            appointment.write({
                'reminder_sent': True,
                'reminder_sent_date': fields.Datetime.now(),
            })

        _logger.info('Cron recordatorios: %d recordatorios enviados de %d turnos.', sent_count, len(appointments))

    @api.model
    def _cron_auto_cancel_unconfirmed(self):
        """Auto-cancel reserved appointments whose date has passed without confirmation.
        
        Finds appointments in 'reserved' state where the appointment date
        is in the past (before today) and cancels them automatically.
        """
        today = fields.Date.today()
        appointments = self.search([
            ('state', '=', 'reserved'),
            ('appointment_date', '<', today),
        ])

        if not appointments:
            _logger.info('Cron cancelación automática: no hay turnos para cancelar.')
            return

        for appointment in appointments:
            appointment.write({
                'state': 'canceled',
                'cancellation_reason': 'Cancelado automáticamente: turno no confirmado antes de la fecha.',
            })

        _logger.info('Cron cancelación automática: %d turnos cancelados.', len(appointments))
