# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MedicalPatientInsurance(models.Model):
    _name = 'medical.patient.insurance'
    _description = 'Cobertura Médica del Paciente'
    _order = 'is_primary desc, id'

    patient_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        required=True,
        ondelete='cascade',
        domain=[('is_patient', '=', True)],
        index=True,
    )
    prestadora_id = fields.Many2one(
        'medical.prestadora',
        string='Obra Social / Prepaga',
        required=True,
        ondelete='restrict',
    )
    plan = fields.Char('Plan')
    affiliate_number = fields.Char('Nro Afiliación')
    is_primary = fields.Boolean(
        'Principal',
        default=False,
        help='Marcar como cobertura principal del paciente',
    )
    verified = fields.Boolean('Verificada', default=False)
    verification_date = fields.Date('Fecha Verificación')
    notes = fields.Text('Notas')

    @api.constrains('is_primary', 'patient_id')
    def _check_single_primary(self):
        for rec in self:
            if rec.is_primary:
                other_primary = self.search([
                    ('patient_id', '=', rec.patient_id.id),
                    ('is_primary', '=', True),
                    ('id', '!=', rec.id),
                ], limit=1)
                if other_primary:
                    raise ValidationError(
                        'El paciente ya tiene una cobertura marcada como principal '
                        f'({other_primary.prestadora_id.name}). '
                        'Solo puede haber una cobertura principal.'
                    )
