# -*- coding: utf-8 -*-
from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    # Flags de rol (solo definición, sin lógica de negocio)
    is_patient = fields.Boolean(string='Es Paciente', default=False)
    is_doctor = fields.Boolean(string='Es Médico', default=False)
    is_administrative = fields.Boolean(string='Es Administrativo', default=False)

    # Control de acceso a portales personalizados
    enable_portal_go = fields.Boolean(
        string='Habilitar Portal GO', 
        default=False, 
        help="Habilita la redirección a los portales personalizados (Pacientes, Médicos, Administrativos)"
    )
    
    def get_portal_url(self):
        """Retorna la URL del portal según el rol del usuario"""
        self.ensure_one()
        if self.is_doctor:
            return '/my/doctor/home'
        elif self.is_administrative:
            return '/my/admin/home'
        elif self.is_patient:
            return '/my/patient/home'
        return '/my/home'
