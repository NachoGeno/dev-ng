# -*- coding: utf-8 -*-
from odoo import models, fields


class MedicalAntecedent(models.Model):
    _name = 'medical.antecedent'
    _description = 'Antecedente del Paciente'
    _order = 'date desc, id desc'

    patient_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        required=True,
        ondelete='cascade',
        domain=[('is_patient', '=', True)],
        index=True,
    )
    type_id = fields.Many2one(
        'medical.antecedent.type',
        string='Tipo de Antecedente',
        required=True,
    )
    category = fields.Selection(
        related='type_id.category',
        string='Categoría',
        store=True,
    )
    description = fields.Text(
        string='Descripción',
        required=True,
    )
    date = fields.Date(
        string='Fecha (aproximada)',
    )
    active = fields.Boolean(
        string='Activo',
        default=True,
    )
    notes = fields.Text(
        string='Notas',
    )
    registered_by_id = fields.Many2one(
        'res.users',
        string='Registrado por',
        default=lambda self: self.env.user,
        readonly=True,
    )
    registration_date = fields.Datetime(
        string='Fecha de Registro',
        default=fields.Datetime.now,
        readonly=True,
    )
