# -*- coding: utf-8 -*-
from odoo import models, fields, api


class MedicalResourceType(models.Model):
    _name = 'medical.resource.type'
    _description = 'Tipo de Recurso Médico'
    _order = 'name'

    name = fields.Char(
        string='Nombre',
        required=True,
        help='Nombre del tipo de recurso (ej: Habitación, Cama, Quirófano)'
    )
    code = fields.Char(
        string='Código',
        required=True,
        help='Código corto identificador (ej: HAB, CAMA, QUIR)'
    )
    active = fields.Boolean(
        string='Activo',
        default=True
    )
    icon = fields.Char(
        string='Icono',
        help='Clase CSS del icono (para dashboard)'
    )
    color = fields.Integer(
        string='Color',
        help='Color para vistas kanban'
    )
    description = fields.Text(
        string='Descripción'
    )

    # Flags de comportamiento
    requires_patient = fields.Boolean(
        string='Requiere Paciente',
        default=True,
        help='La ocupación de este tipo de recurso requiere un paciente asignado'
    )
    requires_doctor = fields.Boolean(
        string='Requiere Médico',
        default=False,
        help='La ocupación de este tipo de recurso requiere un médico responsable'
    )
    is_bookable = fields.Boolean(
        string='Reservable',
        default=False,
        help='Este tipo de recurso se puede reservar con anticipación'
    )

    # Relación inversa
    resource_ids = fields.One2many(
        'medical.resource',
        'resource_type_id',
        string='Recursos'
    )
    resource_count = fields.Integer(
        string='Cantidad de Recursos',
        compute='_compute_resource_count'
    )

    _unique_code = models.Constraint(
        'UNIQUE(code)',
        'Ya existe un tipo de recurso con este código.',
    )
    _unique_name = models.Constraint(
        'UNIQUE(name)',
        'Ya existe un tipo de recurso con este nombre.',
    )

    @api.depends('resource_ids')
    def _compute_resource_count(self):
        for rec in self:
            rec.resource_count = len(rec.resource_ids)

    def action_view_resources(self):
        self.ensure_one()
        return {
            'name': 'Recursos',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.resource',
            'view_mode': 'list,form',
            'domain': [('resource_type_id', '=', self.id)],
            'context': {'default_resource_type_id': self.id},
        }
