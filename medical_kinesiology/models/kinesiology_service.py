from odoo import models, fields, api
from odoo.exceptions import ValidationError


class KinesiologyService(models.Model):
    _name = 'kinesiology.service'
    _description = 'Prestación de Kinesiología'
    _order = 'name'

    name = fields.Char('Nombre', required=True)
    code = fields.Char('Código', help='Código de nomenclador o interno')
    description = fields.Text('Descripción')
    default_duration = fields.Integer(
        'Duración Estándar (min)', default=30,
        help='Duración estándar de cada sesión en minutos'
    )
    default_sessions = fields.Integer(
        'Sesiones Habituales', default=10,
        help='Cantidad habitual de sesiones para esta prestación'
    )
    active = fields.Boolean('Activo', default=True)

    _sql_constraints = [
        ('code_uniq', 'UNIQUE(code)', 'El código de prestación debe ser único.'),
    ]

    @api.constrains('default_duration')
    def _check_default_duration(self):
        for record in self:
            if record.default_duration <= 0:
                raise ValidationError('La duración estándar debe ser mayor a 0.')

    @api.constrains('default_sessions')
    def _check_default_sessions(self):
        for record in self:
            if record.default_sessions <= 0:
                raise ValidationError('La cantidad de sesiones habituales debe ser mayor a 0.')
