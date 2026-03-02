import logging
import uuid
from datetime import datetime, time, timedelta

from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)


class KinesiologyAppointment(models.Model):
    _name = 'kinesiology.appointment'
    _description = 'Turno de Kinesiología'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'appointment_date desc, appointment_time desc'

    name = fields.Char(
        'Número', required=True, copy=False, readonly=True,
        default='Nuevo',
    )

    # ─── Orden ──────────────────────────────────────────────────────
    order_id = fields.Many2one(
        'kinesiology.order', string='Orden Médica', required=True,
        ondelete='restrict', tracking=True,
    )

    # ─── Participantes ──────────────────────────────────────────────
    patient_id = fields.Many2one(
        'res.partner', string='Paciente',
        related='order_id.patient_id', store=True, readonly=True,
    )
    therapist_id = fields.Many2one(
        'res.partner', string='Kinesiólogo',
        domain=[('is_doctor', '=', True)], required=True, tracking=True,
    )
    prestadora_id = fields.Many2one(
        'medical.prestadora', string='Obra Social',
        related='order_id.prestadora_id', store=True, readonly=True,
    )
    service_id = fields.Many2one(
        'kinesiology.service', string='Prestación',
        related='order_id.service_id', store=True, readonly=True,
    )

    # ─── Fecha y hora ───────────────────────────────────────────────
    appointment_date = fields.Date(
        'Fecha', required=True, tracking=True,
    )
    appointment_time = fields.Float(
        'Hora', required=True, tracking=True,
    )
    duration = fields.Integer(
        'Duración (min)', default=30,
    )
    location_id = fields.Many2one(
        'medical.office', string='Consultorio',
    )

    appointment_datetime = fields.Datetime(
        'Fecha y Hora', compute='_compute_datetime', store=True,
    )
    appointment_end_datetime = fields.Datetime(
        'Fecha y Hora Fin', compute='_compute_end_datetime', store=True,
    )

    # ─── Estado ─────────────────────────────────────────────────────
    state = fields.Selection([
        ('reserved', 'Reservado'),
        ('done', 'Atendido'),
        ('absent', 'Ausente'),
        ('canceled', 'Cancelado'),
    ], string='Estado', default='reserved', tracking=True, index=True)

    session_number = fields.Integer(
        'Nro. Sesión', help='Número de sesión dentro de la orden',
    )

    notes = fields.Text('Observaciones')
    cancellation_reason = fields.Text('Motivo Cancelación')

    # ─── Plus ─────────────────────────────────────────────────────
    cashbox_line_ids = fields.One2many(
        'kinesiology.cashbox.line', 'appointment_id', string='Plus Cobrados',
    )
    has_plus = fields.Boolean(
        'Plus Cobrado', compute='_compute_has_plus', store=True,
    )

    # ─── Computed ───────────────────────────────────────────────────

    @api.depends('cashbox_line_ids')
    def _compute_has_plus(self):
        for rec in self:
            rec.has_plus = bool(rec.cashbox_line_ids)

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

    @api.depends('appointment_datetime', 'duration')
    def _compute_end_datetime(self):
        for rec in self:
            if rec.appointment_datetime and rec.duration:
                rec.appointment_end_datetime = (
                    rec.appointment_datetime + timedelta(minutes=rec.duration)
                )
            else:
                rec.appointment_end_datetime = False

    # ─── Constrains ─────────────────────────────────────────────────

    @api.constrains('therapist_id', 'appointment_date', 'appointment_time', 'state')
    def _check_concurrent_capacity(self):
        """Valida que no se supere el cupo simultáneo del profesional."""
        for rec in self:
            if rec.state == 'canceled':
                continue
            if not rec.therapist_id or not rec.appointment_date:
                continue

            # Buscar la agenda del profesional para este día/hora
            agenda = self._find_agenda(
                rec.therapist_id, rec.appointment_date, rec.appointment_time
            )
            max_capacity = agenda.concurrent_capacity if agenda else 1

            # Contar turnos activos en el mismo slot
            domain = [
                ('therapist_id', '=', rec.therapist_id.id),
                ('appointment_date', '=', rec.appointment_date),
                ('appointment_time', '=', rec.appointment_time),
                ('state', '!=', 'canceled'),
                ('id', '!=', rec.id if rec.id else 0),
            ]
            concurrent = self.search_count(domain)

            if concurrent >= max_capacity:
                raise ValidationError(
                    f'El kinesiólogo {rec.therapist_id.name} ya tiene '
                    f'{concurrent} turno(s) a las '
                    f'{int(rec.appointment_time):02d}:'
                    f'{int((rec.appointment_time % 1) * 60):02d} '
                    f'el {rec.appointment_date} '
                    f'(cupo máximo: {max_capacity}).'
                )

    def _find_agenda(self, therapist, date, time_float):
        """Busca la agenda del profesional que aplica para una fecha/hora."""
        Agenda = self.env['medical.agenda']
        weekday = date.weekday()
        day_field_map = {
            0: 'monday', 1: 'tuesday', 2: 'wednesday',
            3: 'thursday', 4: 'friday', 5: 'saturday', 6: 'sunday',
        }
        day_field = day_field_map.get(weekday)
        if not day_field:
            return False

        agendas = Agenda.search([
            ('doctor_id', '=', therapist.id),
            ('agenda_type', '=', 'kinesiology'),
            ('active', '=', True),
            ('date_from', '<=', date),
            '|', ('date_to', '=', False), ('date_to', '>=', date),
            (day_field, '=', True),
            ('time_from', '<=', time_float),
            ('time_to', '>', time_float),
        ], limit=1)
        return agendas if agendas else False

    # ─── CRUD ───────────────────────────────────────────────────────

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'kinesiology.appointment') or 'Nuevo'
        records = super().create(vals_list)
        # Pasar la orden a "en curso" si estaba confirmada
        for rec in records:
            if rec.order_id.state == 'confirmed':
                rec.order_id.action_start()
        return records

    # ─── Actions (transiciones de estado) ───────────────────────────

    def action_done(self):
        """Marcar turno como atendido."""
        self.ensure_one()
        if self.state != 'reserved':
            raise UserError('Solo se pueden marcar como atendidos turnos reservados.')
        self.write({'state': 'done'})
        # Verificar si la orden se completó
        self._check_order_completion()

    def action_absent(self):
        """Marcar turno como ausente."""
        self.ensure_one()
        if self.state != 'reserved':
            raise UserError('Solo se puede marcar ausente en turnos reservados.')
        self.write({'state': 'absent'})
        # Si ausente descuenta, verificar completitud
        if self.order_id.absent_deducts:
            self._check_order_completion()

    def action_cancel(self):
        """Cancelar turno (libera cupo automáticamente)."""
        self.ensure_one()
        if self.state == 'done':
            raise UserError('No se puede cancelar un turno atendido.')
        self.write({'state': 'canceled'})

    def _check_order_completion(self):
        """Verifica si la orden completó todas las sesiones y la finaliza."""
        self.ensure_one()
        order = self.order_id
        # Forzar recompute
        order._compute_sessions()
        if order.pending_sessions <= 0 and order.state == 'in_progress':
            order.action_done()
            _logger.info(
                'Orden %s finalizada automáticamente (sesiones completadas).',
                order.name,
            )

    def action_charge_plus(self):
        """Abre formulario de movimiento de caja prellenado con datos del turno."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Cobrar Plus',
            'res_model': 'kinesiology.cashbox.line',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_move_type': 'income',
                'default_origin': 'differential',
                'default_patient_id': self.patient_id.id,
                'default_appointment_id': self.id,
                'default_concept': f'Plus sesión {self.session_number} - {self.patient_id.name}',
            },
        }
