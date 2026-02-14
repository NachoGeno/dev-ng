# -*- coding: utf-8 -*-
from odoo import models, fields, api
from dateutil.relativedelta import relativedelta


class ResPartner(models.Model):
    _inherit = 'res.partner'

    # Campos clínicos adicionales
    patient_sex = fields.Selection(
        selection=[
            ('male', 'Masculino'),
            ('female', 'Femenino'),
            ('other', 'Otro'),
        ],
        string='Sexo Biológico',
    )
    patient_gender = fields.Char(
        string='Género Autopercibido',
    )
    patient_age = fields.Integer(
        string='Edad',
        compute='_compute_patient_age',
    )

    # Relaciones con modelos clínicos
    antecedent_ids = fields.One2many(
        'medical.antecedent',
        'patient_id',
        string='Antecedentes',
    )
    allergy_ids = fields.One2many(
        'medical.allergy',
        'patient_id',
        string='Alergias',
    )
    chronic_medication_ids = fields.One2many(
        'medical.chronic.medication',
        'patient_id',
        string='Medicación Crónica',
    )

    # Contadores
    antecedent_count = fields.Integer(
        string='Antecedentes',
        compute='_compute_clinical_counts',
    )
    allergy_count = fields.Integer(
        string='Alergias',
        compute='_compute_clinical_counts',
    )
    chronic_medication_count = fields.Integer(
        string='Medicación Crónica',
        compute='_compute_clinical_counts',
    )

    @api.depends('patient_birth_date')
    def _compute_patient_age(self):
        today = fields.Date.today()
        for rec in self:
            if rec.patient_birth_date:
                rec.patient_age = relativedelta(today, rec.patient_birth_date).years
            else:
                rec.patient_age = 0

    def _compute_clinical_counts(self):
        for rec in self:
            rec.antecedent_count = len(rec.antecedent_ids)
            rec.allergy_count = len(rec.allergy_ids.filtered('active'))
            rec.chronic_medication_count = len(rec.chronic_medication_ids.filtered('active'))
