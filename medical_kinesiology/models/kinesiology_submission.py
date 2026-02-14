from odoo import models, fields, api
from odoo.exceptions import UserError


class KinesiologySubmission(models.Model):
    _name = 'kinesiology.submission'
    _description = 'Presentación a Obra Social'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(
        'Número', required=True, copy=False, readonly=True,
        default='Nuevo',
    )

    # ─── Orden ──────────────────────────────────────────────────────
    order_id = fields.Many2one(
        'kinesiology.order', string='Orden Médica', required=True,
        ondelete='restrict', tracking=True,
    )

    # ─── Datos relacionados ─────────────────────────────────────────
    patient_id = fields.Many2one(
        'res.partner', string='Paciente',
        related='order_id.patient_id', store=True, readonly=True,
    )
    prestadora_id = fields.Many2one(
        'medical.prestadora', string='Obra Social',
        related='order_id.prestadora_id', store=True, readonly=True,
    )
    therapist_id = fields.Many2one(
        'res.partner', string='Kinesiólogo',
        related='order_id.therapist_id', store=True, readonly=True,
    )
    done_sessions = fields.Integer(
        'Sesiones Realizadas',
        related='order_id.done_sessions', readonly=True,
    )
    total_sessions = fields.Integer(
        'Sesiones Autorizadas',
        related='order_id.total_sessions', readonly=True,
    )
    absent_sessions = fields.Integer(
        'Sesiones Ausentes',
        compute='_compute_absent_sessions', store=True,
    )
    sessions_complete = fields.Boolean(
        'Sesiones Completas',
        compute='_compute_sessions_complete', store=True,
        help='Todas las sesiones fueron atendidas o marcadas como ausentes',
    )

    # ─── Documentación adjunta ──────────────────────────────────────
    order_scan = fields.Binary('Orden Médica Escaneada')
    order_scan_filename = fields.Char('Nombre Archivo Orden')
    attendance_sheet = fields.Binary('Planilla de Asistencia')
    attendance_sheet_filename = fields.Char('Nombre Archivo Planilla')
    clinical_report = fields.Binary('Evolutivo Clínico')
    clinical_report_filename = fields.Char('Nombre Archivo Evolutivo')
    authorization = fields.Binary('Autorización Obra Social')
    authorization_filename = fields.Char('Nombre Archivo Autorización')

    # ─── Checklist de documentación ─────────────────────────────────
    has_order_scan = fields.Boolean(
        'Orden Escaneada', compute='_compute_doc_checklist', store=True,
    )
    has_attendance_sheet = fields.Boolean(
        'Planilla Asistencia', compute='_compute_doc_checklist', store=True,
    )
    has_clinical_report = fields.Boolean(
        'Tiene Evolutivo', compute='_compute_doc_checklist', store=True,
    )
    has_authorization = fields.Boolean(
        'Autorización OS', compute='_compute_doc_checklist', store=True,
    )
    documentation_complete = fields.Boolean(
        'Documentación Completa', compute='_compute_doc_checklist', store=True,
    )

    # ─── Estado ─────────────────────────────────────────────────────
    state = fields.Selection([
        ('preparation', 'En Preparación'),
        ('complete', 'Completa'),
        ('sent', 'Enviada'),
        ('approved', 'Aprobada'),
        ('rejected', 'Rechazada'),
    ], string='Estado', default='preparation', tracking=True, index=True)

    notes = fields.Text('Observaciones')
    rejection_reason = fields.Text('Motivo de Rechazo')

    # ─── Computed ───────────────────────────────────────────────

    @api.depends('order_id.appointment_ids.state')
    def _compute_absent_sessions(self):
        for rec in self:
            if rec.order_id:
                rec.absent_sessions = len(rec.order_id.appointment_ids.filtered(
                    lambda a: a.state == 'absent'
                ))
            else:
                rec.absent_sessions = 0

    @api.depends('order_id.appointment_ids.state', 'order_id.total_sessions',
                 'order_id.absent_deducts')
    def _compute_sessions_complete(self):
        for rec in self:
            if not rec.order_id:
                rec.sessions_complete = False
                continue
            order = rec.order_id
            active_apts = order.appointment_ids.filtered(
                lambda a: a.state in ('done', 'absent')
            )
            consumed = len(active_apts)
            rec.sessions_complete = consumed >= order.total_sessions

    @api.depends('order_scan', 'attendance_sheet', 'clinical_report', 'authorization')
    def _compute_doc_checklist(self):
        for rec in self:
            rec.has_order_scan = bool(rec.order_scan)
            rec.has_attendance_sheet = bool(rec.attendance_sheet)
            rec.has_clinical_report = bool(rec.clinical_report)
            rec.has_authorization = bool(rec.authorization)
            rec.documentation_complete = all([
                rec.has_order_scan,
                rec.has_attendance_sheet,
                rec.has_clinical_report,
                rec.has_authorization,
            ])

    # ─── CRUD ───────────────────────────────────────────────────────

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'kinesiology.submission') or 'Nuevo'
        return super().create(vals_list)

    # ─── Actions ────────────────────────────────────────────────────

    def action_complete(self):
        self.ensure_one()
        if self.state != 'preparation':
            raise UserError('Solo se pueden completar presentaciones en preparación.')
        if not self.sessions_complete:
            raise UserError(
                f'Las sesiones no están completas. '
                f'Realizadas: {self.done_sessions}, Ausentes: {self.absent_sessions}, '
                f'Total autorizado: {self.total_sessions}. '
                f'Todos los turnos deben estar atendidos o marcados como ausentes.'
            )
        if not self.documentation_complete:
            raise UserError('La documentación no está completa. Adjunte todos los archivos requeridos.')
        self.write({'state': 'complete'})

    def action_send(self):
        self.ensure_one()
        if self.state != 'complete':
            raise UserError('Solo se pueden enviar presentaciones completas.')
        self.write({'state': 'sent'})

    def action_approve(self):
        self.ensure_one()
        if self.state != 'sent':
            raise UserError('Solo se pueden aprobar presentaciones enviadas.')
        self.write({'state': 'approved'})

    def action_reject(self):
        self.ensure_one()
        if self.state != 'sent':
            raise UserError('Solo se pueden rechazar presentaciones enviadas.')
        self.write({'state': 'rejected'})

    def action_back_to_preparation(self):
        self.ensure_one()
        if self.state not in ('complete', 'rejected'):
            raise UserError('Solo se pueden volver a preparación presentaciones completas o rechazadas.')
        self.write({'state': 'preparation', 'rejection_reason': False})
