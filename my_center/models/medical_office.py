# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class MedicalOffice(models.Model):
    _name = 'medical.office'
    _description = 'Consultorio'
    _order = 'branch_id, name'

    name = fields.Char(
        string='Nombre',
        required=True,
        help='Nombre o número del consultorio'
    )
    code = fields.Char(
        string='Código',
        copy=False,
        readonly=False,
        help='Código identificador del consultorio (auto-generado, editable)'
    )

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'El código de consultorio debe ser único.'),
    ]
    active = fields.Boolean(
        string='Activo',
        default=True
    )
    
    # Relación con sucursal
    branch_id = fields.Many2one(
        'medical.branch',
        string='Sucursal',
        required=True,
        ondelete='restrict'
    )

    # Ubicación jerárquica (opcionales)
    sector_id = fields.Many2one(
        'medical.sector',
        string='Piso',
        ondelete='restrict',
        domain="[('branch_id', '=', branch_id)]",
        help='Piso dentro de la sucursal (ej: Planta Baja, 1er Piso)'
    )
    area_id = fields.Many2one(
        'medical.area',
        string='Área',
        ondelete='restrict',
        domain="[('sector_id', '=', sector_id)]",
        help='Área dentro del piso (ej: UTI, Consultorios, Recepción)'
    )
    
    # Ubicación dentro de la sucursal
    room_number = fields.Char(string='Número de Consultorio')
    
    # Características
    capacity = fields.Integer(
        string='Capacidad',
        help='Cantidad de personas que puede atender simultáneamente'
    )
    equipment = fields.Text(
        string='Equipamiento',
        help='Descripción del equipamiento disponible'
    )
    
    # Disponibilidad
    available_for_appointments = fields.Boolean(
        string='Disponible para Turnos',
        default=True
    )
    
    # Notas
    notes = fields.Text(string='Notas')
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('code'):
                vals['code'] = self.env['ir.sequence'].next_by_code('medical.office')
        return super().create(vals_list)

    def action_view_area(self):
        self.ensure_one()
        if self.area_id:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Área',
                'res_model': 'medical.area',
                'view_mode': 'form',
                'res_id': self.area_id.id,
            }

    def action_view_sector(self):
        self.ensure_one()
        if self.sector_id:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Piso',
                'res_model': 'medical.sector',
                'view_mode': 'form',
                'res_id': self.sector_id.id,
            }

    @api.depends('name', 'branch_id')
    def _compute_display_name(self):
        for office in self:
            if office.branch_id:
                office.display_name = f"{office.branch_id.name} - {office.name}"
            else:
                office.display_name = office.name
