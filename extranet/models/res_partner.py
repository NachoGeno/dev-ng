# -*- coding: utf-8 -*-
from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    # Definimos los campos. Si ya existen (por medical_portal), se fusionan.
    is_patient = fields.Boolean(string='Es Paciente', default=False)
    is_doctor = fields.Boolean(string='Es Médico', default=False)
    is_administrative = fields.Boolean(string='Es Administrativo', default=False)

    # Permisos de Portal
    enable_portal_go = fields.Boolean(string='Habilitar Portal GO', default=False, help="Habilita la redirección a los portales personalizados (Pacientes, Médicos, Administrativos)")
