# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class MedicalBranch(models.Model):
    _name = 'medical.branch'
    _description = 'Sucursal del Centro Médico'
    _order = 'name'

    name = fields.Char(
        string='Nombre',
        required=True,
        help='Nombre de la sucursal'
    )
    code = fields.Char(
        string='Código',
        copy=False,
        readonly=False,
        help='Código identificador de la sucursal (auto-generado, editable)'
    )

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'El código de sucursal debe ser único.'),
    ]
    active = fields.Boolean(
        string='Activo',
        default=True
    )
    
    # Dirección
    street = fields.Char(string='Calle')
    street2 = fields.Char(string='Calle 2')
    city = fields.Char(string='Ciudad')
    state_id = fields.Many2one(
        'res.country.state',
        string='Provincia'
    )
    zip = fields.Char(string='Código Postal')
    country_id = fields.Many2one(
        'res.country',
        string='País',
        default=lambda self: self.env.ref('base.ar').id
    )
    
    # Contacto
    phone = fields.Char(string='Teléfono')
    mobile = fields.Char(string='Móvil')
    email = fields.Char(string='Email')
    website = fields.Char(string='Sitio Web')
    
    # Horarios de atención
    opening_hours = fields.Text(
        string='Horarios de Atención',
        help='Horarios de atención de la sucursal'
    )
    monday_from = fields.Float(string='Lunes Desde')
    monday_to = fields.Float(string='Lunes Hasta')
    tuesday_from = fields.Float(string='Martes Desde')
    tuesday_to = fields.Float(string='Martes Hasta')
    wednesday_from = fields.Float(string='Miércoles Desde')
    wednesday_to = fields.Float(string='Miércoles Hasta')
    thursday_from = fields.Float(string='Jueves Desde')
    thursday_to = fields.Float(string='Jueves Hasta')
    friday_from = fields.Float(string='Viernes Desde')
    friday_to = fields.Float(string='Viernes Hasta')
    saturday_from = fields.Float(string='Sábado Desde')
    saturday_to = fields.Float(string='Sábado Hasta')
    sunday_from = fields.Float(string='Domingo Desde')
    sunday_to = fields.Float(string='Domingo Hasta')
    
    # Relaciones
    sector_ids = fields.One2many(
        'medical.sector',
        'branch_id',
        string='Pisos'
    )
    sector_count = fields.Integer(
        string='Cantidad de Pisos',
        compute='_compute_counts'
    )
    area_count = fields.Integer(
        string='Cantidad de Áreas',
        compute='_compute_counts'
    )
    office_ids = fields.One2many(
        'medical.office',
        'branch_id',
        string='Consultorios'
    )
    office_count = fields.Integer(
        string='Cantidad de Consultorios',
        compute='_compute_counts'
    )
    
    # Notas
    notes = fields.Text(string='Notas')
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('code'):
                vals['code'] = self.env['ir.sequence'].next_by_code('medical.branch')
        return super().create(vals_list)

    @api.depends('sector_ids', 'sector_ids.area_ids', 'office_ids')
    def _compute_counts(self):
        for branch in self:
            branch.sector_count = len(branch.sector_ids)
            branch.area_count = sum(len(s.area_ids) for s in branch.sector_ids)
            branch.office_count = len(branch.office_ids)

    def action_view_sectors(self):
        self.ensure_one()
        return {
            'name': 'Pisos',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.sector',
            'view_mode': 'list,form',
            'domain': [('branch_id', '=', self.id)],
            'context': {'default_branch_id': self.id},
        }

    def action_view_areas(self):
        self.ensure_one()
        return {
            'name': 'Áreas',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.area',
            'view_mode': 'list,form',
            'domain': [('sector_id.branch_id', '=', self.id)],
            'context': {'default_branch_id': self.id},
        }

    def action_view_offices(self):
        self.ensure_one()
        return {
            'name': 'Consultorios',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.office',
            'view_mode': 'list,form',
            'domain': [('branch_id', '=', self.id)],
            'context': {'default_branch_id': self.id},
        }
