# -*- coding: utf-8 -*-
from odoo import models, fields


class MedicalIndication(models.Model):
    _name = 'medical.indication'
    _description = 'Indicación Médica'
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
    indication_type = fields.Selection(
        selection=[
            ('medication', 'Medicación'),
            ('diet', 'Dieta'),
            ('care', 'Cuidados'),
            ('study', 'Estudios'),
            ('other', 'Otro'),
        ],
        string='Tipo',
        default='medication',
        required=True,
    )
    description = fields.Text(
        string='Descripción',
        required=True,
    )
    date = fields.Datetime(
        string='Fecha/Hora',
        default=fields.Datetime.now,
        required=True,
    )
    valid_until = fields.Datetime(
        string='Vigente Hasta',
    )
    state = fields.Selection(
        selection=[
            ('active', 'Activa'),
            ('suspended', 'Suspendida'),
            ('completed', 'Cumplida'),
        ],
        string='Estado',
        default='active',
    )
    author_id = fields.Many2one(
        'res.users',
        string='Autor',
        default=lambda self: self.env.user,
        required=True,
        readonly=True,
    )
