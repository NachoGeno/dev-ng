# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ResPartner(models.Model):
    _inherit = 'res.partner'

    # Campos específicos para médicos
    specialty_ids = fields.Many2many(
        'medical.specialty',
        'partner_specialty_rel',
        'partner_id',
        'specialty_id',
        string='Especialidades Médicas'
    )
    doctor_license_number = fields.Char('Matrícula Profesional')
    doctor_phone = fields.Char('Teléfono Profesional')
    doctor_email = fields.Char('Email Profesional')
    
    # Relación con obras sociales
    doctor_prestadora_ids = fields.One2many(
        'doctor.prestadora.rel',
        'doctor_id',
        string='Obras Sociales'
    )
