# -*- coding: utf-8 -*-
from odoo import models, fields, api


class MedicalCie10(models.Model):
    _name = 'medical.cie10'
    _description = 'Catálogo CIE-10'
    _order = 'code'

    code = fields.Char(
        string='Código',
        required=True,
        index=True,
    )
    name = fields.Char(
        string='Descripción',
        required=True,
        index=True,
    )
    chapter = fields.Char(
        string='Capítulo',
        index=True,
    )
    category = fields.Char(
        string='Categoría',
    )
    active = fields.Boolean(
        string='Activo',
        default=True,
    )

    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'El código CIE-10 debe ser único.'),
    ]

    def _compute_display_name(self):
        for rec in self:
            if rec.code and rec.name:
                rec.display_name = f"[{rec.code}] {rec.name}"
            else:
                rec.display_name = rec.name or rec.code or ''
