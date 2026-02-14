# -*- coding: utf-8 -*-
from odoo import models, fields, api


class MedicalVitalSigns(models.Model):
    _name = 'medical.vital.signs'
    _description = 'Signos Vitales'
    _order = 'date desc, id desc'

    episode_id = fields.Many2one(
        'medical.episode',
        string='Episodio',
        required=True,
        ondelete='cascade',
        index=True,
    )
    patient_id = fields.Many2one(
        related='episode_id.patient_id',
        store=True,
        string='Paciente',
    )
    date = fields.Datetime(
        string='Fecha/Hora',
        default=fields.Datetime.now,
        required=True,
    )
    author_id = fields.Many2one(
        'res.users',
        string='Registrado por',
        default=lambda self: self.env.user,
        required=True,
        readonly=True,
    )

    # Signos vitales
    systolic_bp = fields.Integer(string='TA Sistólica (mmHg)')
    diastolic_bp = fields.Integer(string='TA Diastólica (mmHg)')
    heart_rate = fields.Integer(string='Frec. Cardíaca (lpm)')
    respiratory_rate = fields.Integer(string='Frec. Respiratoria (rpm)')
    temperature = fields.Float(string='Temperatura (°C)', digits=(3, 1))
    oxygen_saturation = fields.Float(string='Saturación O2 (%)', digits=(4, 1))
    weight = fields.Float(string='Peso (kg)', digits=(5, 2))
    height = fields.Float(string='Talla (cm)', digits=(5, 1))
    bmi = fields.Float(
        string='IMC',
        compute='_compute_bmi',
        digits=(4, 1),
    )
    glycemia = fields.Integer(string='Glucemia (mg/dl)')
    pain_scale = fields.Integer(string='Dolor (0-10)')

    blood_pressure_display = fields.Char(
        string='TA',
        compute='_compute_blood_pressure_display',
    )

    @api.depends('weight', 'height')
    def _compute_bmi(self):
        for rec in self:
            if rec.weight and rec.height and rec.height > 0:
                height_m = rec.height / 100.0
                rec.bmi = rec.weight / (height_m * height_m)
            else:
                rec.bmi = 0

    @api.depends('systolic_bp', 'diastolic_bp')
    def _compute_blood_pressure_display(self):
        for rec in self:
            if rec.systolic_bp and rec.diastolic_bp:
                rec.blood_pressure_display = f"{rec.systolic_bp}/{rec.diastolic_bp}"
            else:
                rec.blood_pressure_display = ''
