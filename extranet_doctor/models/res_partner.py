# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ResPartner(models.Model):
    _inherit = 'res.partner'

    # Campos específicos para médicos
    doctor_specialty = fields.Char('Especialidad Médica')
    doctor_license_number = fields.Char('Matrícula Profesional')
    doctor_phone = fields.Char('Teléfono Profesional')
    doctor_email = fields.Char('Email Profesional')
