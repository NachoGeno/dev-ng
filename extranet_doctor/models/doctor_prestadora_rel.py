# -*- coding: utf-8 -*-
from odoo import models, fields, api


class DoctorPrestadoraRel(models.Model):
    _name = 'doctor.prestadora.rel'
    _description = 'Relación Médico-Obra Social con Plus'
    _order = 'doctor_id, prestadora_id'

    doctor_id = fields.Many2one(
        'res.partner',
        string='Médico',
        required=True,
        domain=[('is_doctor', '=', True)],
        ondelete='cascade'
    )
    prestadora_id = fields.Many2one(
        'medical.prestadora',
        string='Obra Social',
        required=True,
        ondelete='cascade'
    )
    plus_amount = fields.Monetary(
        string='Plus',
        currency_field='currency_id',
        default=0.0,
        help='Monto adicional que cobra el médico por esta obra social'
    )
    currency_id = fields.Many2one(
        'res.currency',
        string='Moneda',
        default=lambda self: self.env.company.currency_id
    )
    active = fields.Boolean('Activo', default=True)
    notes = fields.Text('Observaciones')

    _sql_constraints = [
        ('unique_doctor_prestadora',
         'unique(doctor_id, prestadora_id)',
         'Ya existe una relación para este médico y obra social.')
    ]
