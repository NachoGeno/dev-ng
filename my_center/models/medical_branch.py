# -*- coding: utf-8 -*-
from odoo import models, fields, api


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
        help='Código identificador de la sucursal'
    )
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
    office_ids = fields.One2many(
        'medical.office',
        'branch_id',
        string='Consultorios'
    )
    office_count = fields.Integer(
        string='Cantidad de Consultorios',
        compute='_compute_office_count'
    )
    
    # Notas
    notes = fields.Text(string='Notas')
    
    @api.depends('office_ids')
    def _compute_office_count(self):
        for branch in self:
            branch.office_count = len(branch.office_ids)
    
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
