import uuid
from datetime import datetime, time

from odoo import models, fields, api
from odoo.exceptions import UserError


class MedicalAppointment(models.Model):
    _name = 'medical.appointment'
    _description = 'Turno Médico'
    # _inherit = ['mail.thread', 'mail.activity.mixin']  # Temporarily disabled
    _order = 'appointment_date desc, appointment_time desc'

    name = fields.Char(
        'Número', 
        required=True, 
        copy=False, 
        readonly=True, 
        default='Nuevo'
    )
    
    doctor_id = fields.Many2one(
        'res.partner', 
        string='Médico', 
        required=True,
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
    location_id = fields.Many2one(
        'medical.office', 
        string='Consultorio'
    )
    prestadora_id = fields.Many2one(
        'medical.prestadora', 
        string='Obra Social'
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

    _sql_constraints = [
        ('unique_appointment',
         'unique(doctor_id, appointment_date, appointment_time)',
         'Ya existe un turno para este médico en esta fecha y hora.')
    ]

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
