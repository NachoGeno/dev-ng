# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class MedicalArea(models.Model):
    _name = 'medical.area'
    _description = 'Área'
    _order = 'sector_id, sequence, name'

    name = fields.Char(
        string='Nombre',
        required=True,
        help='Nombre del área (ej: Tomografía, Ecografía, Laboratorio Zona A)'
    )
    code = fields.Char(
        string='Código',
        copy=False,
        readonly=False,
        help='Código identificador del área (auto-generado, editable)'
    )

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'El código de área debe ser único.'),
    ]
    active = fields.Boolean(
        string='Activo',
        default=True
    )
    sequence = fields.Integer(
        string='Secuencia',
        default=10
    )

    # Relación con piso
    sector_id = fields.Many2one(
        'medical.sector',
        string='Piso',
        required=True,
        ondelete='restrict'
    )

    # Related
    branch_id = fields.Many2one(
        'medical.branch',
        string='Sucursal',
        related='sector_id.branch_id',
        store=True,
        readonly=True
    )

    description = fields.Text(
        string='Descripción',
        help='Descripción del área'
    )

    # Relaciones inversas
    office_ids = fields.One2many(
        'medical.office',
        'area_id',
        string='Consultorios'
    )
    office_count = fields.Integer(
        string='Nro. Consultorios',
        compute='_compute_office_count'
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('code'):
                vals['code'] = self.env['ir.sequence'].next_by_code('medical.area')
        return super().create(vals_list)

    @api.depends('office_ids')
    def _compute_office_count(self):
        for rec in self:
            rec.office_count = len(rec.office_ids)

    def action_view_sector(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Piso',
            'res_model': 'medical.sector',
            'view_mode': 'form',
            'res_id': self.sector_id.id,
        }

    def action_view_offices(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Consultorios',
            'res_model': 'medical.office',
            'view_mode': 'list,form',
            'domain': [('area_id', '=', self.id)],
            'context': {
                'default_area_id': self.id,
                'default_sector_id': self.sector_id.id,
                'default_branch_id': self.branch_id.id,
            },
        }

    @api.depends('name', 'sector_id')
    def _compute_display_name(self):
        for rec in self:
            if rec.sector_id:
                rec.display_name = f"{rec.sector_id.display_name} - {rec.name}"
            else:
                rec.display_name = rec.name
