# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError, AccessDenied


class MedicalEpisodeSignWizard(models.TransientModel):
    _name = 'medical.episode.sign.wizard'
    _description = 'Confirmar Firma del Episodio'

    episode_id = fields.Many2one(
        'medical.episode',
        string='Episodio',
        required=True,
        readonly=True,
    )
    signed_by_id = fields.Many2one(
        'res.users',
        string='Firmado por',
        default=lambda self: self.env.user,
        readonly=True,
    )
    password = fields.Char(
        string='PIN / Contraseña',
        required=True,
    )

    def action_confirm_sign(self):
        self.ensure_one()
        try:
            self.env.user._check_credentials(
                {'type': 'password', 'password': self.password},
                {'interactive': True},
            )
        except AccessDenied:
            raise UserError('Contraseña incorrecta. No se puede firmar.')
        self.episode_id._do_sign()
        return {'type': 'ir.actions.act_window_close'}
