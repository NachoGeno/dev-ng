# -*- coding: utf-8 -*-
from odoo import models, fields


class MedicalAntecedentType(models.Model):
    _name = 'medical.antecedent.type'
    _description = 'Tipo de Antecedente'
    _order = 'sequence, name'

    name = fields.Char(
        string='Nombre',
        required=True,
    )
    code = fields.Char(
        string='Código',
        required=True,
    )
    category = fields.Selection(
        selection=[
            ('personal', 'Personal Patológico'),
            ('surgical', 'Quirúrgico'),
            ('family', 'Familiar'),
            ('gyneco', 'Gineco-obstétrico'),
            ('habit', 'Hábito'),
            ('allergy', 'Alergia'),
            ('vaccine', 'Vacuna'),
        ],
        string='Categoría',
        required=True,
    )
    sequence = fields.Integer(
        string='Secuencia',
        default=10,
    )
    active = fields.Boolean(
        string='Activo',
        default=True,
    )

    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'El código del tipo de antecedente debe ser único.'),
    ]
