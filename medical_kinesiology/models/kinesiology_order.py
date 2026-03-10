import logging
from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)


class KinesiologyOrder(models.Model):
    _name = 'kinesiology.order'
    _description = 'Orden Médica de Kinesiología'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(
        'Número', required=True, copy=False, readonly=True,
        default='Nuevo'
    )

    # ─── Paciente y cobertura ───────────────────────────────────────
    patient_id = fields.Many2one(
        'res.partner', string='Paciente', required=True,
        domain=[('is_patient', '=', True)], tracking=True,
    )
    prestadora_id = fields.Many2one(
        'medical.prestadora', string='Obra Social / ART',
        tracking=True,
    )
    prestadora_plan = fields.Char('Plan')
    prestadora_number = fields.Char('Nro. Afiliado')

    # ─── Archivo de la Orden ──────────────────────────────────────────
    order_file = fields.Binary('Archivo Orden Médica', attachment=True)
    order_filename = fields.Char('Nombre Archivo')

    # ─── Prescripción ───────────────────────────────────────────────
    prescriptor_id = fields.Many2one(
        'res.partner', string='Médico Prescriptor',
        help='Médico que emite la orden. Puede ser externo al sistema.',
        tracking=True,
    )
    prescriptor_name = fields.Char(
        'Nombre Prescriptor',
        help='Usar si el médico prescriptor no está cargado en el sistema',
    )
    service_id = fields.Many2one(
        'kinesiology.service', string='Prestación', required=True,
        tracking=True,
    )
    diagnosis = fields.Char('Diagnóstico')

    # ─── Profesional tratante ───────────────────────────────────────
    therapist_id = fields.Many2one(
        'res.partner', string='Kinesiólogo',
        domain=[('is_doctor', '=', True)], tracking=True,
    )

    # ─── Sesiones ───────────────────────────────────────────────────
    total_sessions = fields.Integer(
        'Sesiones Autorizadas', required=True, default=10, tracking=True,
    )
    done_sessions = fields.Integer(
        'Sesiones Realizadas', compute='_compute_sessions', store=True,
    )
    pending_sessions = fields.Integer(
        'Sesiones Pendientes', compute='_compute_sessions', store=True,
    )
    absent_deducts = fields.Boolean(
        'Ausente Descuenta Sesión', default=False,
        help='Si está activo, las inasistencias descuentan del total de sesiones autorizadas',
    )

    # ─── Fechas ─────────────────────────────────────────────────────
    date_emission = fields.Date(
        'Fecha Emisión', required=True, default=fields.Date.today,
        tracking=True,
    )
    date_expiry = fields.Date(
        'Fecha Vencimiento', required=True, tracking=True,
    )

    # ─── Estado ─────────────────────────────────────────────────────
    state = fields.Selection([
        ('draft', 'Borrador'),
        ('confirmed', 'Confirmada'),
        ('in_progress', 'En Curso'),
        ('done', 'Finalizada'),
        ('canceled', 'Cancelada'),
    ], string='Estado', default='draft', tracking=True, index=True)

    # ─── ART / Facturación ─────────────────────────────────────────
    siniestro_number = fields.Char(
        'Nro. Siniestro', tracking=True,
        help='Número de siniestro asignado por la ART',
    )
    unit_price = fields.Float(
        'Importe Unitario', digits=(12, 2), tracking=True,
        help='Importe unitario por sesión según la ART/OS',
    )
    first_session_date = fields.Date(
        'Primera Sesión', compute='_compute_session_dates', store=True,
    )
    last_session_date = fields.Date(
        'Última Sesión', compute='_compute_session_dates', store=True,
    )

    # ─── Relaciones ─────────────────────────────────────────────────
    appointment_ids = fields.One2many(
        'kinesiology.appointment', 'order_id', string='Turnos',
    )
    submission_ids = fields.One2many(
        'kinesiology.submission', 'order_id', string='Presentaciones',
    )
    appointment_count = fields.Integer(
        'Cant. Turnos', compute='_compute_appointment_count',
    )
    submission_count = fields.Integer(
        'Cant. Presentaciones', compute='_compute_submission_count',
    )

    notes = fields.Text('Observaciones')

    # ─── Computed ───────────────────────────────────────────────────

    @api.depends('appointment_ids.state', 'appointment_ids.appointment_date')
    def _compute_session_dates(self):
        for order in self:
            done_apts = order.appointment_ids.filtered(
                lambda a: a.state == 'done'
            ).sorted('appointment_date')
            order.first_session_date = done_apts[0].appointment_date if done_apts else False
            order.last_session_date = done_apts[-1].appointment_date if done_apts else False

    @api.depends('appointment_ids.state')
    def _compute_sessions(self):
        for order in self:
            done = 0
            absent = 0
            for apt in order.appointment_ids:
                if apt.state == 'done':
                    done += 1
                elif apt.state == 'absent':
                    absent += 1
            order.done_sessions = done
            if order.absent_deducts:
                order.pending_sessions = order.total_sessions - done - absent
            else:
                order.pending_sessions = order.total_sessions - done

    @api.depends('appointment_ids')
    def _compute_appointment_count(self):
        for order in self:
            order.appointment_count = len(order.appointment_ids)

    @api.depends('submission_ids')
    def _compute_submission_count(self):
        for order in self:
            order.submission_count = len(order.submission_ids)

    # ─── Constrains ─────────────────────────────────────────────────

    @api.constrains('total_sessions')
    def _check_total_sessions(self):
        for order in self:
            if order.total_sessions <= 0:
                raise ValidationError('Las sesiones autorizadas deben ser mayor a 0.')

    @api.constrains('date_emission', 'date_expiry')
    def _check_dates(self):
        for order in self:
            if order.date_expiry and order.date_emission:
                if order.date_expiry < order.date_emission:
                    raise ValidationError(
                        'La fecha de vencimiento debe ser posterior a la fecha de emisión.'
                    )

    # ─── CRUD ───────────────────────────────────────────────────────

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'kinesiology.order') or 'Nuevo'
        return super().create(vals_list)

    # ─── Onchange ───────────────────────────────────────────────────

    @api.onchange('patient_id')
    def _onchange_patient_id(self):
        if self.patient_id:
            self.prestadora_id = self.patient_id.patient_prestadora_id
            self.prestadora_plan = self.patient_id.patient_prestadora_plan
            self.prestadora_number = self.patient_id.patient_prestadora_number

    @api.onchange('prestadora_id')
    def _onchange_prestadora_id(self):
        if self.prestadora_id:
            art_config = self.env['kinesiology.art.config'].search([
                ('prestadora_id', '=', self.prestadora_id.id),
            ], limit=1)
            if art_config:
                self.unit_price = art_config.unit_price

    @api.onchange('service_id')
    def _onchange_service_id(self):
        if self.service_id:
            self.total_sessions = self.service_id.default_sessions

    # ─── Actions (transiciones de estado) ───────────────────────────

    def action_confirm(self):
        self.ensure_one()
        if self.state != 'draft':
            raise UserError('Solo se pueden confirmar órdenes en borrador.')
        self.write({'state': 'confirmed'})
        # Auto-crear presentación en borrador si no existe
        if not self.submission_ids:
            self.env['kinesiology.submission'].create({
                'order_id': self.id,
            })

    def action_start(self):
        self.ensure_one()
        if self.state != 'confirmed':
            raise UserError('Solo se pueden iniciar órdenes confirmadas.')
        self.write({'state': 'in_progress'})

    def action_done(self):
        self.ensure_one()
        if self.state not in ('confirmed', 'in_progress'):
            raise UserError('Solo se pueden finalizar órdenes confirmadas o en curso.')
        self.write({'state': 'done'})

    def action_cancel(self):
        self.ensure_one()
        if self.state == 'done':
            raise UserError('No se puede cancelar una orden finalizada.')
        self.write({'state': 'canceled'})

    def action_draft(self):
        self.ensure_one()
        if self.state != 'canceled':
            raise UserError('Solo se pueden pasar a borrador órdenes canceladas.')
        self.write({'state': 'draft'})

    # ─── Helpers ────────────────────────────────────────────────────

    def _check_can_generate_appointments(self):
        """Valida que la orden permita generar turnos nuevos."""
        self.ensure_one()
        if self.state not in ('confirmed', 'in_progress'):
            raise UserError('Solo se pueden generar turnos en órdenes confirmadas o en curso.')
        if self.date_expiry and self.date_expiry < fields.Date.today():
            raise UserError('La orden está vencida. No se pueden generar nuevos turnos.')
        active_appointments = self.appointment_ids.filtered(
            lambda a: a.state not in ('canceled',)
        )
        if len(active_appointments) >= self.total_sessions:
            raise UserError(
                f'Ya se generaron {len(active_appointments)} turnos para '
                f'{self.total_sessions} sesiones autorizadas.'
            )

    def action_open_generate_wizard(self):
        """Abre el wizard de generación de turnos desde la orden."""
        self.ensure_one()
        self._check_can_generate_appointments()
        active_appointments = self.appointment_ids.filtered(
            lambda a: a.state not in ('canceled',)
        )
        remaining = self.total_sessions - len(active_appointments)
        return {
            'type': 'ir.actions.act_window',
            'name': 'Generar Turnos',
            'res_model': 'kinesiology.generate.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_order_id': self.id,
                'default_therapist_id': self.therapist_id.id,
                'default_sessions_to_generate': remaining,
            },
        }

    def action_view_appointments(self):
        """Abre la lista de turnos de esta orden."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Turnos de la Orden',
            'res_model': 'kinesiology.appointment',
            'view_mode': 'list,form,calendar',
            'domain': [('order_id', '=', self.id)],
            'context': {'default_order_id': self.id},
        }

    def action_view_submissions(self):
        """Abre la lista de presentaciones de esta orden."""
        self.ensure_one()
        action = {
            'type': 'ir.actions.act_window',
            'name': 'Presentaciones',
            'res_model': 'kinesiology.submission',
            'view_mode': 'list,form',
            'domain': [('order_id', '=', self.id)],
            'context': {'default_order_id': self.id},
        }
        if self.submission_count == 1:
            action['view_mode'] = 'form'
            action['res_id'] = self.submission_ids[0].id
        return action
