# -*- coding: utf-8 -*-
from odoo import models, fields


class MedicalEpisodeType(models.Model):
    _name = 'medical.episode.type'
    _description = 'Tipo de Episodio'
    _order = 'sequence, name'

    name = fields.Char(
        string='Nombre',
        required=True,
    )
    code = fields.Char(
        string='Código',
        required=True,
    )
    description = fields.Text(
        string='Descripción',
    )
    sequence = fields.Integer(
        string='Secuencia',
        default=10,
    )
    active = fields.Boolean(
        string='Activo',
        default=True,
    )

    # Secciones habilitadas para este tipo de episodio
    has_evolution = fields.Boolean(
        string='Evoluciones',
        default=True,
        help='Habilitar sección de evoluciones médicas',
    )
    has_vital_signs = fields.Boolean(
        string='Signos Vitales',
        default=True,
        help='Habilitar sección de signos vitales',
    )
    has_diagnosis = fields.Boolean(
        string='Diagnósticos',
        default=True,
        help='Habilitar sección de diagnósticos',
    )
    has_indications = fields.Boolean(
        string='Indicaciones',
        default=True,
        help='Habilitar sección de indicaciones médicas',
    )
    has_orders = fields.Boolean(
        string='Órdenes Médicas',
        default=True,
        help='Habilitar sección de órdenes médicas',
    )
    has_nursing = fields.Boolean(
        string='Enfermería',
        default=False,
        help='Habilitar sección de registros de enfermería',
    )
    has_surgery = fields.Boolean(
        string='Cirugía',
        default=False,
        help='Habilitar sección de foja quirúrgica',
    )
    has_interconsultation = fields.Boolean(
        string='Interconsultas',
        default=False,
        help='Habilitar sección de interconsultas entre especialidades',
    )
    is_hospitalization = fields.Boolean(
        string='Es Internación',
        default=False,
        help='Habilitar datos de ingreso: responsable/acompañante, '
             'consentimiento, asignación de cama',
    )

    # Reglas
    requires_signature = fields.Boolean(
        string='Requiere Firma',
        default=True,
        help='El episodio requiere firma del profesional para cerrarse',
    )

    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'El código del tipo de episodio debe ser único.'),
    ]
