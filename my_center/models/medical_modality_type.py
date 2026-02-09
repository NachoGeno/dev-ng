# -*- coding: utf-8 -*-
from odoo import models, fields


class MedicalModalityType(models.Model):
    _name = 'medical.modality.type'
    _description = 'Tipo de Modalidad Médica'
    _order = 'name'

    name = fields.Char(
        string='Nombre',
        required=True,
        help='Nombre del tipo de modalidad (ej: Tomografía, Ecografía)'
    )
    code = fields.Char(
        string='Código',
        help='Código estándar DICOM de la modalidad (ej: CT, US, MR)'
    )
    active = fields.Boolean(
        string='Activo',
        default=True
    )
    description = fields.Text(
        string='Descripción',
        help='Descripción del tipo de modalidad y sus usos'
    )

    # Relación inversa
    modality_ids = fields.One2many(
        'medical.modality',
        'modality_type_id',
        string='Equipos'
    )
    modality_count = fields.Integer(
        string='Cantidad de Equipos',
        compute='_compute_modality_count'
    )

    _unique_name = models.Constraint(
        'UNIQUE(name)',
        'Ya existe un tipo de modalidad con este nombre.',
    )

    def _compute_modality_count(self):
        for rec in self:
            rec.modality_count = len(rec.modality_ids)

    def action_view_modalities(self):
        self.ensure_one()
        return {
            'name': 'Equipos',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.modality',
            'view_mode': 'list,form',
            'domain': [('modality_type_id', '=', self.id)],
            'context': {'default_modality_type_id': self.id},
        }
