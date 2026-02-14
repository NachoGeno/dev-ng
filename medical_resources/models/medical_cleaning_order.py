# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MedicalCleaningOrder(models.Model):
    _name = 'medical.cleaning.order'
    _description = 'Orden de Limpieza'
    _order = 'requested_datetime desc'
    _inherit = ['mail.thread']

    name = fields.Char(
        string='Referencia',
        readonly=True,
        copy=False,
        default='Nuevo',
    )

    resource_id = fields.Many2one(
        'medical.resource',
        string='Recurso',
        required=True,
        ondelete='restrict',
        index=True,
        tracking=True,
    )
    occupation_id = fields.Many2one(
        'medical.resource.occupation',
        string='Ocupación Origen',
        ondelete='set null',
        help='Ocupación que originó esta orden de limpieza (vacío para rondas o manuales)',
    )
    round_id = fields.Many2one(
        'medical.cleaning.round',
        string='Ronda',
        ondelete='set null',
        help='Ronda de limpieza que generó esta orden',
    )

    cleaning_type = fields.Selection([
        ('post_occupation', 'Post-Ocupación'),
        ('routine', 'Rutina / Ronda'),
        ('deep', 'Limpieza Profunda'),
        ('emergency', 'Emergencia'),
    ], string='Tipo de Limpieza', required=True, default='post_occupation', tracking=True)

    priority = fields.Selection([
        ('0', 'Normal'),
        ('1', 'Urgente'),
        ('2', 'Crítica'),
    ], string='Prioridad', default='0', tracking=True)

    state = fields.Selection([
        ('pending', 'Pendiente'),
        ('in_progress', 'En Proceso'),
        ('done', 'Finalizada'),
        ('cancelled', 'Cancelada'),
    ], string='Estado', default='pending', required=True, tracking=True, index=True)

    assigned_to = fields.Many2one(
        'res.users',
        string='Asignado a',
        tracking=True,
        help='Personal de maestranza asignado',
    )

    requested_datetime = fields.Datetime(
        string='Solicitada',
        default=fields.Datetime.now,
        required=True,
    )
    start_datetime = fields.Datetime(
        string='Inicio Limpieza',
        tracking=True,
    )
    end_datetime = fields.Datetime(
        string='Fin Limpieza',
        tracking=True,
    )
    duration_minutes = fields.Float(
        string='Duración (min)',
        compute='_compute_duration_minutes',
        store=True,
    )

    notes = fields.Text(string='Observaciones')

    checklist_ids = fields.One2many(
        'medical.cleaning.checklist',
        'order_id',
        string='Checklist',
    )
    checklist_progress = fields.Float(
        string='Progreso (%)',
        compute='_compute_checklist_progress',
        store=True,
    )

    # Related para filtros
    branch_id = fields.Many2one(
        'medical.branch',
        string='Sucursal',
        related='resource_id.branch_id',
        store=True,
        readonly=True,
    )
    sector_id = fields.Many2one(
        'medical.sector',
        string='Piso',
        related='resource_id.sector_id',
        store=True,
        readonly=True,
    )
    resource_type_id = fields.Many2one(
        'medical.resource.type',
        string='Tipo de Recurso',
        related='resource_id.resource_type_id',
        store=True,
        readonly=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code('medical.cleaning.order') or 'Nuevo'
        return super().create(vals_list)

    # --- Computes ---

    @api.depends('start_datetime', 'end_datetime')
    def _compute_duration_minutes(self):
        for rec in self:
            if rec.start_datetime and rec.end_datetime:
                delta = rec.end_datetime - rec.start_datetime
                rec.duration_minutes = delta.total_seconds() / 60.0
            else:
                rec.duration_minutes = 0.0

    @api.depends('checklist_ids.done')
    def _compute_checklist_progress(self):
        for rec in self:
            total = len(rec.checklist_ids)
            if total:
                done = len(rec.checklist_ids.filtered('done'))
                rec.checklist_progress = (done / total) * 100
            else:
                rec.checklist_progress = 0.0

    @api.depends('name', 'resource_id')
    def _compute_display_name(self):
        for rec in self:
            parts = [rec.name or '']
            if rec.resource_id:
                parts.append(rec.resource_id.name)
            rec.display_name = ' - '.join(parts)

    # --- Acciones ---

    def action_start(self):
        self.ensure_one()
        if self.state != 'pending':
            raise ValidationError('Solo se pueden iniciar órdenes pendientes.')
        self.write({
            'state': 'in_progress',
            'start_datetime': fields.Datetime.now(),
            'assigned_to': self.assigned_to.id or self.env.uid,
        })

    def action_done(self):
        self.ensure_one()
        if self.state != 'in_progress':
            raise ValidationError('Solo se pueden finalizar órdenes en proceso.')
        self.write({
            'state': 'done',
            'end_datetime': fields.Datetime.now(),
        })
        # Liberar el recurso: quitar estado cleaning
        if self.resource_id.occupation_state == 'cleaning':
            self.resource_id.write({'cleaning_order_id': False})

    def action_cancel(self):
        self.ensure_one()
        if self.state in ('done', 'cancelled'):
            raise ValidationError('No se puede cancelar una orden ya finalizada o cancelada.')
        self.write({
            'state': 'cancelled',
            'end_datetime': fields.Datetime.now(),
        })
        # Si el recurso estaba en cleaning por esta orden, liberarlo
        if self.resource_id.cleaning_order_id.id == self.id:
            self.resource_id.write({'cleaning_order_id': False})
