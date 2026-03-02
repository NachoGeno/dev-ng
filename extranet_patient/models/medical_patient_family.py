# -*- coding: utf-8 -*-
from odoo import models, fields


class MedicalPatientFamily(models.Model):
    _name = 'medical.patient.family'
    _description = 'Familiar / Contacto del Paciente'
    _order = 'is_emergency_contact desc, name'

    patient_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        required=True,
        ondelete='cascade',
        domain=[('is_patient', '=', True)],
        index=True,
    )
    name = fields.Char('Nombre Completo', required=True)
    document_number = fields.Char('DNI')
    birth_date = fields.Date('Fecha de Nacimiento')
    relationship = fields.Selection([
        ('father', 'Padre'),
        ('mother', 'Madre'),
        ('son_daughter', 'Hijo/a'),
        ('spouse', 'Cónyuge'),
        ('sibling', 'Hermano/a'),
        ('companion', 'Acompañante'),
        ('tutor', 'Tutor/a'),
        ('other', 'Otro'),
    ], string='Parentesco')
    phone = fields.Char('Teléfono')
    is_emergency_contact = fields.Boolean(
        'Contacto de Emergencia',
        default=False,
    )
    related_partner_id = fields.Many2one(
        'res.partner',
        string='Persona en el Sistema',
        ondelete='set null',
        help='Si el familiar ya existe como contacto en el sistema, '
             'vincularlo aquí.',
    )
