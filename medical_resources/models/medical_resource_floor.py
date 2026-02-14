# -*- coding: utf-8 -*-
from odoo import models, fields, api


class MedicalResourceFloor(models.Model):
    _name = 'medical.resource.floor'
    _description = 'Planta Visual de Recursos Médicos'
    _order = 'sequence, name'

    name = fields.Char(
        string='Nombre',
        required=True,
        help='Nombre de la planta (ej: UTI, Piso 2 Internación, Guardia)'
    )
    active = fields.Boolean(
        string='Activo',
        default=True
    )
    sequence = fields.Integer(
        string='Secuencia',
        default=10
    )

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

    background_image = fields.Binary(
        string='Imagen de Fondo',
        help='Plano arquitectónico o imagen de fondo para la planta'
    )
    background_color = fields.Char(
        string='Color de Fondo',
        default='#f0f0f0',
        help='Color de fondo CSS (hex)'
    )

    resource_ids = fields.One2many(
        'medical.resource',
        'floor_id',
        string='Recursos'
    )
    resource_count = fields.Integer(
        string='Cantidad de Recursos',
        compute='_compute_resource_count'
    )

    @api.depends('resource_ids')
    def _compute_resource_count(self):
        for rec in self:
            rec.resource_count = len(rec.resource_ids)

    @api.onchange('branch_id')
    def _onchange_branch_id(self):
        if self.sector_id and self.sector_id.branch_id != self.branch_id:
            self.sector_id = False

    def action_view_resources(self):
        self.ensure_one()
        return {
            'name': 'Recursos',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.resource',
            'view_mode': 'list,form',
            'domain': [('floor_id', '=', self.id)],
            'context': {'default_floor_id': self.id, 'default_branch_id': self.branch_id.id},
        }

    def action_assign_resources(self):
        self.ensure_one()
        return {
            'name': 'Asignar Recursos a Planta',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.resource',
            'view_mode': 'list,form',
            'domain': [
                ('branch_id', '=', self.branch_id.id),
                ('floor_id', '=', False),
            ],
            'context': {
                'default_floor_id': self.id,
                'default_branch_id': self.branch_id.id,
            },
            'target': 'current',
        }
