# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class MedicalSector(models.Model):
    _name = 'medical.sector'
    _description = 'Piso'
    _order = 'branch_id, sequence, name'

    name = fields.Char(
        string='Nombre',
        required=True,
        help='Nombre del piso (ej: Sub Suelo, Planta Baja, 1er Piso, 2do Piso)'
    )
    code = fields.Char(
        string='Código',
        copy=False,
        readonly=False,
        help='Código identificador del piso (auto-generado, editable)'
    )

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'El código de piso debe ser único.'),
    ]
    active = fields.Boolean(
        string='Activo',
        default=True
    )
    sequence = fields.Integer(
        string='Secuencia',
        default=10,
        help='Orden de visualización en listas y desplegables. Números menores aparecen primero. '
             'Ej: Sub Suelo=5, Planta Baja=10, 1er Piso=15, 2do Piso=20.'
    )

    # Relación con sucursal
    branch_id = fields.Many2one(
        'medical.branch',
        string='Sucursal',
        required=True,
        ondelete='restrict'
    )

    description = fields.Text(
        string='Descripción',
        help='Descripción del piso'
    )

    # Relaciones inversas
    area_ids = fields.One2many(
        'medical.area',
        'sector_id',
        string='Áreas'
    )
    area_count = fields.Integer(
        string='Nro. Áreas',
        compute='_compute_counts'
    )
    office_count = fields.Integer(
        string='Nro. Consultorios',
        compute='_compute_counts'
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('code'):
                vals['code'] = self.env['ir.sequence'].next_by_code('medical.sector')
        return super().create(vals_list)

    @api.depends('area_ids', 'area_ids.office_ids')
    def _compute_counts(self):
        for rec in self:
            rec.area_count = len(rec.area_ids)
            rec.office_count = sum(len(a.office_ids) for a in rec.area_ids)

    def action_view_branch(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Sucursal',
            'res_model': 'medical.branch',
            'view_mode': 'form',
            'res_id': self.branch_id.id,
        }

    def action_view_offices(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Consultorios',
            'res_model': 'medical.office',
            'view_mode': 'list,form',
            'domain': [('sector_id', '=', self.id)],
            'context': {'default_sector_id': self.id, 'default_branch_id': self.branch_id.id},
        }

    def action_view_areas(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Áreas',
            'res_model': 'medical.area',
            'view_mode': 'list,form',
            'domain': [('sector_id', '=', self.id)],
            'context': {'default_sector_id': self.id},
        }

    @api.depends('name', 'branch_id')
    def _compute_display_name(self):
        for rec in self:
            if rec.branch_id:
                rec.display_name = f"{rec.branch_id.name} - {rec.name}"
            else:
                rec.display_name = rec.name
