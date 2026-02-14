# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class MedicalResource(models.Model):
    _name = 'medical.resource'
    _description = 'Recurso Médico'
    _inherit = ['mail.thread']
    _order = 'branch_id, resource_type_id, name'

    name = fields.Char(
        string='Nombre',
        required=True,
        help='Nombre del recurso (ej: Habitación 201, Cama A, Quirófano 1)'
    )
    code = fields.Char(
        string='Código',
        copy=False,
        readonly=False,
        help='Código identificador del recurso (auto-generado, editable)'
    )

    active = fields.Boolean(
        string='Activo',
        default=True
    )

    # Tipo
    resource_type_id = fields.Many2one(
        'medical.resource.type',
        string='Tipo de Recurso',
        required=True,
        ondelete='restrict',
        index=True
    )

    # Ubicación jerárquica (reutiliza my_center)
    branch_id = fields.Many2one(
        'medical.branch',
        string='Sucursal',
        required=True,
        ondelete='restrict',
        index=True
    )
    sector_id = fields.Many2one(
        'medical.sector',
        string='Piso',
        ondelete='restrict',
        domain="[('branch_id', '=', branch_id)]"
    )
    area_id = fields.Many2one(
        'medical.area',
        string='Área',
        ondelete='restrict',
        domain="[('sector_id', '=', sector_id)]"
    )
    # Jerarquía padre/hijo
    parent_id = fields.Many2one(
        'medical.resource',
        string='Recurso Padre',
        ondelete='restrict',
        index=True,
        help='Recurso contenedor (ej: Habitación para una Cama)'
    )
    child_ids = fields.One2many(
        'medical.resource',
        'parent_id',
        string='Recursos Hijos'
    )
    child_count = fields.Integer(
        string='Cantidad de Hijos',
        compute='_compute_child_count'
    )

    # Floor Plan (posicionamiento visual)
    floor_id = fields.Many2one(
        'medical.resource.floor',
        string='Planta Visual',
        ondelete='set null',
        index=True,
        help='Planta donde se muestra este recurso en el plano visual'
    )
    position_h = fields.Float(
        string='Posición Horizontal',
        default=10
    )
    position_v = fields.Float(
        string='Posición Vertical',
        default=10
    )
    floor_width = fields.Float(
        string='Ancho (px)',
        default=80
    )
    floor_height = fields.Float(
        string='Alto (px)',
        default=80
    )
    shape = fields.Selection([
        ('square', 'Cuadrado'),
        ('round', 'Redondo'),
    ], string='Forma', default='square')
    display_color = fields.Char(
        string='Color Override',
        help='Color CSS personalizado (hex). Si está vacío, se usa el color automático por estado.'
    )

    # Características
    equipment = fields.Text(
        string='Equipamiento',
        help='Descripción del equipamiento disponible'
    )

    # Estado operativo (manual)
    operational_state = fields.Selection([
        ('in_service', 'En Servicio'),
        ('maintenance', 'Mantenimiento'),
        ('out_of_service', 'Fuera de Servicio'),
    ], string='Estado Operativo', default='in_service', required=True, tracking=True, index=True)

    # Estado de ocupación (computed)
    occupation_state = fields.Selection([
        ('available', 'Disponible'),
        ('occupied', 'Ocupado'),
        ('cleaning', 'En Limpieza'),
    ], string='Estado de Ocupación', compute='_compute_occupation_state', store=True, index=True)

    # Limpieza
    cleaning_order_id = fields.Many2one(
        'medical.cleaning.order',
        string='Orden de Limpieza Activa',
        ondelete='set null',
        help='Orden de limpieza activa que mantiene el recurso en estado de limpieza',
    )
    cleaning_order_ids = fields.One2many(
        'medical.cleaning.order',
        'resource_id',
        string='Órdenes de Limpieza',
    )

    notes = fields.Text(string='Notas')

    # Ocupaciones
    occupation_ids = fields.One2many(
        'medical.resource.occupation',
        'resource_id',
        string='Ocupaciones'
    )
    current_occupation_id = fields.Many2one(
        'medical.resource.occupation',
        string='Ocupación Actual',
        compute='_compute_current_occupation',
        store=True
    )
    current_patient_id = fields.Many2one(
        'res.partner',
        string='Paciente Actual',
        compute='_compute_current_occupation',
        store=True
    )
    occupation_count = fields.Integer(
        string='Total Ocupaciones',
        compute='_compute_occupation_count'
    )

    _unique_code = models.Constraint(
        'UNIQUE(code)',
        'Ya existe un recurso con este código.',
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('code'):
                vals['code'] = self.env['ir.sequence'].next_by_code('medical.resource')
        return super().create(vals_list)

    @api.depends('child_ids')
    def _compute_child_count(self):
        for rec in self:
            rec.child_count = len(rec.child_ids)

    @api.depends('occupation_ids.state', 'cleaning_order_id')
    def _compute_occupation_state(self):
        for rec in self:
            active_occupation = rec.occupation_ids.filtered(lambda o: o.state == 'active')
            if active_occupation:
                rec.occupation_state = 'occupied'
            elif rec.cleaning_order_id and rec.cleaning_order_id.state in ('pending', 'in_progress'):
                rec.occupation_state = 'cleaning'
            else:
                rec.occupation_state = 'available'

    @api.depends('occupation_ids.state')
    def _compute_current_occupation(self):
        for rec in self:
            active = rec.occupation_ids.filtered(lambda o: o.state == 'active')
            if active:
                rec.current_occupation_id = active[0].id
                rec.current_patient_id = active[0].patient_id.id
            else:
                rec.current_occupation_id = False
                rec.current_patient_id = False

    def _compute_occupation_count(self):
        for rec in self:
            rec.occupation_count = len(rec.occupation_ids)

    # --- Acciones de estado operativo ---

    def action_set_in_service(self):
        self.ensure_one()
        self.write({'operational_state': 'in_service'})

    def action_set_maintenance(self):
        self.ensure_one()
        if self.occupation_state == 'occupied':
            raise ValidationError(
                'No se puede poner en mantenimiento un recurso ocupado. '
                'Finalice la ocupación primero.'
            )
        self.write({'operational_state': 'maintenance'})

    def action_set_out_of_service(self):
        self.ensure_one()
        if self.occupation_state == 'occupied':
            raise ValidationError(
                'No se puede sacar de servicio un recurso ocupado. '
                'Finalice la ocupación primero.'
            )
        self.write({'operational_state': 'out_of_service'})

    # --- Onchange cascada ubicación ---

    @api.onchange('branch_id')
    def _onchange_branch_id(self):
        if self.sector_id and self.sector_id.branch_id != self.branch_id:
            self.sector_id = False
            self.area_id = False

    @api.onchange('sector_id')
    def _onchange_sector_id(self):
        if self.area_id and self.area_id.sector_id != self.sector_id:
            self.area_id = False

    # --- Display name ---

    @api.depends('name', 'resource_type_id', 'branch_id')
    def _compute_display_name(self):
        for rec in self:
            parts = []
            if rec.branch_id:
                parts.append(rec.branch_id.name)
            if rec.resource_type_id:
                parts.append(rec.resource_type_id.name)
            parts.append(rec.name or '')
            rec.display_name = ' - '.join(parts)

    def action_view_occupations(self):
        self.ensure_one()
        return {
            'name': 'Ocupaciones',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.resource.occupation',
            'view_mode': 'list,form',
            'domain': [('resource_id', '=', self.id)],
            'context': {'default_resource_id': self.id},
        }

    def action_view_children(self):
        self.ensure_one()
        return {
            'name': 'Recursos Hijos',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.resource',
            'view_mode': 'list,form',
            'domain': [('parent_id', '=', self.id)],
            'context': {'default_parent_id': self.id, 'default_branch_id': self.branch_id.id},
        }

    def action_occupy(self):
        self.ensure_one()
        if self.operational_state != 'in_service':
            raise ValidationError(
                'No se puede ocupar un recurso que no está en servicio.'
            )
        if self.occupation_state == 'occupied':
            raise ValidationError(
                'Este recurso ya está ocupado. Libérelo primero.'
            )
        return {
            'name': 'Nueva Ocupación',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.resource.occupation',
            'view_mode': 'form',
            'target': 'current',
            'context': {
                'default_resource_id': self.id,
                'default_occupation_type': self._get_default_occupation_type(),
            },
        }

    def _get_default_occupation_type(self):
        type_map = {
            'UTI': 'terapia_intensiva',
            'QUIR': 'cirugia',
            'BOX': 'guardia',
            'HAB': 'internacion',
            'CAMA': 'internacion',
        }
        code = self.resource_type_id.code
        return type_map.get(code, 'otro')

    def action_release(self):
        self.ensure_one()
        if self.occupation_state != 'occupied':
            raise ValidationError('Este recurso no está ocupado.')
        if not self.current_occupation_id:
            raise ValidationError('No se encontró la ocupación activa.')
        self.current_occupation_id.action_finalize()
