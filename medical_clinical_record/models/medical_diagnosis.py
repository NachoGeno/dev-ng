# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MedicalDiagnosis(models.Model):
    _name = 'medical.diagnosis'
    _description = 'Diagnóstico del Episodio'
    _order = 'diagnosis_type, id'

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
    cie10_id = fields.Many2one(
        'medical.cie10',
        string='Código CIE-10',
        required=True,
    )
    diagnosis_type = fields.Selection(
        selection=[
            ('main', 'Principal'),
            ('secondary', 'Secundario'),
            ('complication', 'Complicación'),
        ],
        string='Tipo',
        default='secondary',
        required=True,
    )
    certainty = fields.Selection(
        selection=[
            ('presumptive', 'Presuntivo'),
            ('confirmed', 'Confirmado'),
        ],
        string='Certeza',
        default='presumptive',
        required=True,
    )
    date = fields.Date(
        string='Fecha Diagnóstico',
        default=fields.Date.today,
    )
    notes = fields.Text(
        string='Notas',
    )
    author_id = fields.Many2one(
        'res.users',
        string='Autor',
        default=lambda self: self.env.user,
        readonly=True,
    )

    @api.constrains('episode_id', 'diagnosis_type')
    def _check_single_main_diagnosis(self):
        for rec in self:
            if rec.diagnosis_type == 'main':
                existing = self.search([
                    ('episode_id', '=', rec.episode_id.id),
                    ('diagnosis_type', '=', 'main'),
                    ('id', '!=', rec.id),
                ])
                if existing:
                    raise ValidationError(
                        'Solo puede haber un diagnóstico principal por episodio.'
                    )
