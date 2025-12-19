from odoo import models, fields


class MedicalSpecialty(models.Model):
    _name = 'medical.specialty'
    _description = 'Especialidad Médica'
    _order = 'name'

    name = fields.Char('Nombre', required=True)
    code = fields.Char('Código')
    active = fields.Boolean('Activo', default=True)
    description = fields.Text('Descripción')

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Ya existe una especialidad con este nombre.')
    ]
