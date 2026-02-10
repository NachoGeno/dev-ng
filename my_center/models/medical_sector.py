# -*- coding: utf-8 -*-
from odoo import models, fields, api


class MedicalSector(models.Model):
    _name = 'medical.sector'
    _description = 'Sector'
    _order = 'branch_id, sequence, name'

    name = fields.Char(
        string='Nombre',
        required=True,
        help='Nombre del sector (ej: Ala Norte, Pabellón de Imágenes, Bloque Quirúrgico)'
    )
    code = fields.Char(
        string='Código',
        help='Código identificador del sector'
    )
    active = fields.Boolean(
        string='Activo',
        default=True
    )
    sequence = fields.Integer(
        string='Secuencia',
        default=10
    )

    # Relación con sucursal
    branch_id = fields.Many2one(
        'medical.branch',
        string='Sucursal',
        required=True,
        ondelete='restrict'
    )

    # Ubicación
    floor = fields.Char(
        string='Piso',
        help='Piso o nivel donde se encuentra el sector'
    )

    description = fields.Text(
        string='Descripción',
        help='Descripción del sector'
    )

    # Relaciones inversas
    area_ids = fields.One2many(
        'medical.area',
        'sector_id',
        string='Áreas'
    )
    area_count = fields.Integer(
        string='Nro. Áreas',
        compute='_compute_area_count'
    )
    office_ids = fields.One2many(
        'medical.office',
        'sector_id',
        string='Consultorios'
    )
    office_count = fields.Integer(
        string='Nro. Consultorios',
        compute='_compute_office_count'
    )

    @api.depends('area_ids')
    def _compute_area_count(self):
        for rec in self:
            rec.area_count = len(rec.area_ids)

    @api.depends('office_ids')
    def _compute_office_count(self):
        for rec in self:
            rec.office_count = len(rec.office_ids)

    def action_view_areas(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Áreas',
            'res_model': 'medical.area',
            'view_mode': 'list,form',
            'domain': [('sector_id', '=', self.id)],
            'context': {'default_sector_id': self.id},
        }

    def action_view_offices(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Consultorios',
            'res_model': 'medical.office',
            'view_mode': 'list,form',
            'domain': [('sector_id', '=', self.id)],
            'context': {'default_sector_id': self.id, 'default_branch_id': self.branch_id.id},
        }

    @api.depends('name', 'branch_id')
    def _compute_display_name(self):
        for rec in self:
            if rec.branch_id:
                rec.display_name = f"{rec.branch_id.name} - {rec.name}"
            else:
                rec.display_name = rec.name
