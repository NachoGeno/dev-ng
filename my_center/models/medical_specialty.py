from odoo import models, fields, api, _


class MedicalSpecialty(models.Model):
    _name = 'medical.specialty'
    _description = 'Especialidad Médica'
    _order = 'name'

    name = fields.Char('Nombre', required=True)
    code = fields.Char(
        'Código',
        copy=False,
        readonly=False,
        help='Código identificador de la especialidad (auto-generado, editable)'
    )
    active = fields.Boolean('Activo', default=True)
    description = fields.Text('Descripción')

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Ya existe una especialidad con este nombre.'),
        ('code_uniq', 'unique(code)', 'El código de especialidad debe ser único.'),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('code'):
                vals['code'] = self.env['ir.sequence'].next_by_code('medical.specialty')
        return super().create(vals_list)
