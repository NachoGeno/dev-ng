# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ResPartner(models.Model):
    _inherit = 'res.partner'

    # Datos de identificación
    patient_dni = fields.Char('DNI')
    patient_birth_date = fields.Date('Fecha de Nacimiento')
    patient_phone = fields.Char('Teléfono de Contacto')
    patient_email = fields.Char('Email de Contacto')
    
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
    patient_medical_notes = fields.Text('Observaciones Médicas')
