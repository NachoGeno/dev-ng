# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError


class MedicalEvolution(models.Model):
    _name = 'medical.evolution'
    _description = 'Evolución Médica'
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
        string='Autor',
        default=lambda self: self.env.user,
        required=True,
        readonly=True,
    )
    evolution_type = fields.Selection(
        selection=[
            ('medical', 'Médica'),
            ('nursing', 'Enfermería'),
        ],
        string='Tipo',
        default='medical',
        required=True,
    )
    content = fields.Html(
        string='Contenido',
        required=True,
    )
    state = fields.Selection(
        selection=[
            ('draft', 'Borrador'),
            ('confirmed', 'Confirmado'),
            ('signed', 'Firmado'),
            ('cancelled', 'Anulado'),
        ],
        string='Estado',
        default='draft',
    )
    signed_by_id = fields.Many2one(
        'res.users',
        string='Firmado por',
        readonly=True,
    )
    signature_date = fields.Datetime(
        string='Fecha de Firma',
        readonly=True,
    )

    def action_confirm(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError('Solo se pueden confirmar evoluciones en borrador.')
            rec.write({'state': 'confirmed'})

    def action_sign(self):
        for rec in self:
            if rec.state != 'confirmed':
                raise UserError('Solo se pueden firmar evoluciones confirmadas.')
            rec.write({
                'state': 'signed',
                'signed_by_id': self.env.user.id,
                'signature_date': fields.Datetime.now(),
            })

    def action_cancel(self):
        for rec in self:
            if rec.state == 'signed':
                raise UserError('No se puede anular una evolución firmada.')
            rec.write({'state': 'cancelled'})
