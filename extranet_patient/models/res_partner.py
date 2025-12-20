# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ResPartner(models.Model):
    _inherit = 'res.partner'

    # Datos de identificación
    patient_birth_date = fields.Date('Fecha de Nacimiento')
    
    # Datos de obra social
    patient_prestadora_id = fields.Many2one(
        'medical.prestadora', 
        string='Obra Social/Prepaga'
    )
    patient_prestadora_plan = fields.Char('Plan')
    patient_prestadora_number = fields.Char('Número de Afiliado')
    
    # Contacto de emergencia
    patient_emergency_contact = fields.Char('Contacto de Emergencia')
    patient_emergency_phone = fields.Char('Teléfono de Emergencia')
    
    # Información médica
    patient_blood_type = fields.Selection([
        ('a+', 'A+'), ('a-', 'A-'),
        ('b+', 'B+'), ('b-', 'B-'),
        ('ab+', 'AB+'), ('ab-', 'AB-'),
        ('o+', 'O+'), ('o-', 'O-')
    ], string='Grupo Sanguíneo')
    patient_allergies = fields.Text('Alergias')
    
    @api.model
    def _get_default_afip_responsibility_type(self):
        """Set Consumidor Final as default for patients"""
        consumidor_final = self.env['l10n_ar.afip.responsibility.type'].search([
            ('code', '=', '5')
        ], limit=1)
        return consumidor_final.id if consumidor_final else False
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to set default AFIP responsibility for patients"""
        for vals in vals_list:
            if vals.get('is_patient') and not vals.get('l10n_ar_afip_responsibility_type_id'):
                vals['l10n_ar_afip_responsibility_type_id'] = self._get_default_afip_responsibility_type()
        return super(ResPartner, self).create(vals_list)
