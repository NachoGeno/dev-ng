# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ResPartner(models.Model):
    _inherit = 'res.partner'

    # ── Identificación ──
    patient_birth_date = fields.Date('Fecha de Nacimiento')
    patient_document_type = fields.Selection([
        ('dni', 'DNI'),
        ('passport', 'Pasaporte'),
        ('lc', 'Libreta Cívica'),
        ('le', 'Libreta de Enrolamiento'),
        ('ci_ext', 'CI Extranjera'),
    ], string='Tipo Documento')
    patient_document_number = fields.Char('Nro Documento')
    patient_cuil = fields.Char('CUIL', size=13)
    patient_civil_status = fields.Selection([
        ('single', 'Soltero/a'),
        ('married', 'Casado/a'),
        ('divorced', 'Divorciado/a'),
        ('widowed', 'Viudo/a'),
        ('cohabiting', 'Unión de Hecho'),
        ('other', 'Otro'),
    ], string='Estado Civil')
    patient_nationality_id = fields.Many2one(
        'res.country',
        string='Nacionalidad',
    )
    patient_data_incomplete = fields.Boolean(
        'Datos Incompletos',
        default=False,
        help='Marcar si faltan datos del paciente por completar',
    )

    # ── Coberturas múltiples ──
    insurance_ids = fields.One2many(
        'medical.patient.insurance',
        'patient_id',
        string='Coberturas',
    )

    # ── Computed desde cobertura principal ──
    patient_prestadora_id = fields.Many2one(
        'medical.prestadora',
        string='Obra Social/Prepaga',
        compute='_compute_primary_insurance',
        store=True,
    )
    patient_prestadora_plan = fields.Char(
        'Plan',
        compute='_compute_primary_insurance',
        store=True,
    )
    patient_prestadora_number = fields.Char(
        'Número de Afiliado',
        compute='_compute_primary_insurance',
        store=True,
    )

    @api.depends('insurance_ids', 'insurance_ids.is_primary',
                 'insurance_ids.prestadora_id', 'insurance_ids.plan',
                 'insurance_ids.affiliate_number')
    def _compute_primary_insurance(self):
        for rec in self:
            primary = rec.insurance_ids.filtered('is_primary')[:1]
            if not primary and rec.insurance_ids:
                primary = rec.insurance_ids[:1]
            rec.patient_prestadora_id = primary.prestadora_id if primary else False
            rec.patient_prestadora_plan = primary.plan if primary else False
            rec.patient_prestadora_number = primary.affiliate_number if primary else False

    # ── Contacto de emergencia (legacy) ──
    patient_emergency_contact = fields.Char('Contacto de Emergencia')
    patient_emergency_phone = fields.Char('Teléfono de Emergencia')

    # ── Familiares / Contactos ──
    family_ids = fields.One2many(
        'medical.patient.family',
        'patient_id',
        string='Familiares',
    )

    # ── Información médica ──
    patient_blood_type = fields.Selection([
        ('a+', 'A+'), ('a-', 'A-'),
        ('b+', 'B+'), ('b-', 'B-'),
        ('ab+', 'AB+'), ('ab-', 'AB-'),
        ('o+', 'O+'), ('o-', 'O-'),
    ], string='Grupo Sanguíneo')
    patient_allergies = fields.Text('Alergias')

    # ── Datos complementarios ──
    patient_employment_status = fields.Selection([
        ('employed', 'Empleado/a'),
        ('unemployed', 'Desempleado/a'),
        ('retired', 'Jubilado/a'),
        ('pensioner', 'Pensionado/a'),
        ('student', 'Estudiante'),
        ('homemaker', 'Ama de Casa'),
        ('self_employed', 'Autónomo/a'),
        ('other', 'Otro'),
    ], string='Situación Laboral')
    patient_occupation = fields.Char('Ocupación Habitual')
    patient_education_level = fields.Selection([
        ('none', 'Ninguno'),
        ('primary_incomplete', 'Primario Incompleto'),
        ('primary_complete', 'Primario Completo'),
        ('secondary_incomplete', 'Secundario Incompleto'),
        ('secondary_complete', 'Secundario Completo'),
        ('tertiary', 'Terciario'),
        ('university_incomplete', 'Universitario Incompleto'),
        ('university_complete', 'Universitario Completo'),
        ('postgraduate', 'Posgrado'),
    ], string='Nivel de Instrucción')
    patient_is_literate = fields.Boolean('Alfabeto', default=True)
    patient_employer_name = fields.Char('Empleador')
    patient_employer_phone = fields.Char('Teléfono Empleador')
    patient_employer_address = fields.Char('Dirección Empleador')
    patient_employer_cuit = fields.Char('CUIT Empleador')
    patient_employer_email = fields.Char('Email Empleador')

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
