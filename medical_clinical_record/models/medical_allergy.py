# -*- coding: utf-8 -*-
from odoo import models, fields


class MedicalAllergy(models.Model):
    _name = 'medical.allergy'
    _description = 'Alergia del Paciente'
    _order = 'severity desc, id desc'

    patient_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        required=True,
        ondelete='cascade',
        domain=[('is_patient', '=', True)],
        index=True,
    )
    allergen = fields.Char(
        string='Alérgeno',
        required=True,
    )
    reaction_type = fields.Selection(
        selection=[
            ('skin', 'Cutánea'),
            ('respiratory', 'Respiratoria'),
            ('gastrointestinal', 'Gastrointestinal'),
            ('cardiovascular', 'Cardiovascular'),
            ('anaphylaxis', 'Anafilaxia'),
            ('other', 'Otra'),
        ],
        string='Tipo de Reacción',
    )
    severity = fields.Selection(
        selection=[
            ('mild', 'Leve'),
            ('moderate', 'Moderada'),
            ('severe', 'Grave'),
        ],
        string='Severidad',
        required=True,
        default='mild',
    )
    confirmed = fields.Boolean(
        string='Confirmada',
        default=False,
    )
    active = fields.Boolean(
        string='Activa',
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
