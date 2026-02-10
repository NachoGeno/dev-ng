# -*- coding: utf-8 -*-
from odoo import models, fields, api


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
        help='Código identificador del consultorio'
    )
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
        string='Sector',
        ondelete='restrict',
        domain="[('branch_id', '=', branch_id)]",
        help='Sector dentro de la sucursal (ej: Ala Norte, Pabellón de Imágenes)'
    )
    area_id = fields.Many2one(
        'medical.area',
        string='Área',
        ondelete='restrict',
        domain="[('sector_id', '=', sector_id)]",
        help='Área dentro del sector (ej: Tomografía, Ecografía)'
    )
    
    # Ubicación dentro de la sucursal
    floor = fields.Char(string='Piso')
    room_number = fields.Char(string='Número de Sala')
    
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
    
    @api.depends('name', 'branch_id')
    def _compute_display_name(self):
        for office in self:
            if office.branch_id:
                office.display_name = f"{office.branch_id.name} - {office.name}"
            else:
                office.display_name = office.name
