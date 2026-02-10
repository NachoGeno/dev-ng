# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MedicalResourceTransfer(models.TransientModel):
    _name = 'medical.resource.transfer'
    _description = 'Trasladar Paciente entre Recursos'

    occupation_id = fields.Many2one(
        'medical.resource.occupation',
        string='Ocupación Actual',
        required=True,
        readonly=True,
        domain=[('state', '=', 'active')]
    )
    source_resource_id = fields.Many2one(
        'medical.resource',
        string='Recurso Origen',
        related='occupation_id.resource_id',
        readonly=True
    )
    patient_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        related='occupation_id.patient_id',
        readonly=True
    )
    doctor_id = fields.Many2one(
        'res.partner',
        string='Médico Actual',
        related='occupation_id.doctor_id',
        readonly=True
    )

    target_resource_id = fields.Many2one(
        'medical.resource',
        string='Recurso Destino',
        required=True,
        domain=[
            ('operational_state', '=', 'in_service'),
            ('occupation_state', '=', 'available'),
        ]
    )
    new_doctor_id = fields.Many2one(
        'res.partner',
        string='Nuevo Médico Responsable',
        domain=[('is_doctor', '=', True)],
        help='Dejar vacío para mantener el médico actual'
    )
    new_occupation_type = fields.Selection([
        ('internacion', 'Internación'),
        ('cirugia', 'Cirugía'),
        ('guardia', 'Guardia'),
        ('terapia_intensiva', 'Terapia Intensiva'),
        ('otro', 'Otro'),
    ], string='Tipo de Ocupación Destino')
    reason = fields.Text(
        string='Motivo del Traslado',
        required=True
    )

    @api.onchange('occupation_id')
    def _onchange_occupation_id(self):
        if self.occupation_id:
            self.new_occupation_type = self.occupation_id.occupation_type

    def action_transfer(self):
        self.ensure_one()
        if not self.occupation_id or self.occupation_id.state != 'active':
            raise ValidationError('La ocupación de origen ya no está activa.')
        if self.target_resource_id == self.source_resource_id:
            raise ValidationError('El recurso destino debe ser diferente al origen.')
        if self.target_resource_id.operational_state != 'in_service':
            raise ValidationError('El recurso destino no está en servicio.')
        if self.target_resource_id.occupation_state == 'occupied':
            raise ValidationError('El recurso destino ya está ocupado.')

        source_occupation = self.occupation_id
        source_occupation.write({
            'state': 'done',
            'end_datetime': fields.Datetime.now(),
            'notes': (source_occupation.notes or '') +
                      f'\n[Trasladado a {self.target_resource_id.name}] {self.reason}',
        })

        new_occupation = self.env['medical.resource.occupation'].create({
            'resource_id': self.target_resource_id.id,
            'patient_id': source_occupation.patient_id.id,
            'doctor_id': (self.new_doctor_id or source_occupation.doctor_id).id if (self.new_doctor_id or source_occupation.doctor_id) else False,
            'occupation_type': self.new_occupation_type or source_occupation.occupation_type,
            'start_datetime': fields.Datetime.now(),
            'planned_end_datetime': source_occupation.planned_end_datetime,
            'diagnosis': source_occupation.diagnosis,
            'notes': f'[Trasladado desde {self.source_resource_id.name}] {self.reason}',
            'state': 'active',
        })

        return {
            'name': 'Ocupación',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.resource.occupation',
            'res_id': new_occupation.id,
            'view_mode': 'form',
            'target': 'current',
        }
