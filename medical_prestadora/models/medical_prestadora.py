from odoo import models, fields


class MedicalPrestadora(models.Model):
    _name = 'medical.prestadora'
    _description = 'Obra Social / Prepaga'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char('Nombre', required=True, tracking=True)
    code = fields.Char('Código', tracking=True, index=True)
    active = fields.Boolean('Activo', default=True)
    phone = fields.Char('Teléfono')
    email = fields.Char('Email')
    website = fields.Char('Sitio Web')
    notes = fields.Text('Notas')

    _sql_constraints = [
        ('code_unique', 'unique(code)', 'Ya existe una prestadora con este código.')
    ]
