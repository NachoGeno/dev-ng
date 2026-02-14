# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class MedicalModality(models.Model):
    _name = 'medical.modality'
    _description = 'Modalidad / Equipo Médico'
    _order = 'branch_id, name'

    name = fields.Char(
        string='Nombre',
        required=True,
        help='Nombre identificatorio del equipo (ej: Tomógrafo Siemens 128, Ecógrafo Sala 3)'
    )
    code = fields.Char(
        string='Código',
        copy=False,
        readonly=False,
        help='Código identificador del equipo (auto-generado, editable)'
    )

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'El código de modalidad debe ser único.'),
    ]
    active = fields.Boolean(
        string='Activo',
        default=True
    )

    # Tipo de modalidad
    modality_type_id = fields.Many2one(
        'medical.modality.type',
        string='Tipo de Modalidad',
        required=True,
        ondelete='restrict',
        help='Tipo de modalidad (Tomografía, Ecografía, etc.)'
    )

    # Ubicación
    branch_id = fields.Many2one(
        'medical.branch',
        string='Sucursal',
        required=True,
        ondelete='restrict'
    )
    sector_id = fields.Many2one(
        'medical.sector',
        string='Piso',
        ondelete='restrict',
        domain="[('branch_id', '=', branch_id)]",
        help='Piso donde se encuentra el equipo'
    )
    area_id = fields.Many2one(
        'medical.area',
        string='Área',
        ondelete='restrict',
        domain="[('sector_id', '=', sector_id)]",
        help='Área dentro del piso'
    )
    location_id = fields.Many2one(
        'medical.office',
        string='Sala / Consultorio',
        ondelete='set null',
        help='Sala o consultorio donde se encuentra el equipo (opcional)'
    )

    # Características
    brand = fields.Char(
        string='Marca',
        help='Marca del equipo'
    )
    model_name = fields.Char(
        string='Modelo',
        help='Modelo del equipo'
    )
    serial_number = fields.Char(
        string='Número de Serie'
    )

    # Disponibilidad
    available_for_appointments = fields.Boolean(
        string='Disponible para Turnos',
        default=True,
        help='Indica si este equipo puede recibir turnos'
    )

    # Notas
    notes = fields.Text(string='Notas')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('code'):
                vals['code'] = self.env['ir.sequence'].next_by_code('medical.modality')
        return super().create(vals_list)

    @api.depends('name', 'modality_type_id', 'branch_id')
    def _compute_display_name(self):
        for rec in self:
            parts = []
            if rec.branch_id:
                parts.append(rec.branch_id.name)
            if rec.modality_type_id:
                parts.append(rec.modality_type_id.name)
            parts.append(rec.name or '')
            rec.display_name = ' - '.join(parts)
