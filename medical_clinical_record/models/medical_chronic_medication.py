# -*- coding: utf-8 -*-
from odoo import models, fields


class MedicalChronicMedication(models.Model):
    _name = 'medical.chronic.medication'
    _description = 'Medicación Crónica del Paciente'
    _order = 'active desc, date_start desc, id desc'

    patient_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        required=True,
        ondelete='cascade',
        domain=[('is_patient', '=', True)],
        index=True,
    )
    medication = fields.Char(
        string='Medicamento',
        required=True,
    )
    dose = fields.Char(
        string='Dosis',
    )
    frequency = fields.Char(
        string='Frecuencia',
    )
    date_start = fields.Date(
        string='Fecha Inicio',
    )
    date_end = fields.Date(
        string='Fecha Fin',
    )
    active = fields.Boolean(
        string='Activo',
        default=True,
    )
    prescriber = fields.Char(
        string='Prescriptor',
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
