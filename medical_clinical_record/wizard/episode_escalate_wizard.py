# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError


class MedicalEpisodeEscalateWizard(models.TransientModel):
    _name = 'medical.episode.escalate.wizard'
    _description = 'Cambiar Tipo de Episodio'

    episode_id = fields.Many2one(
        'medical.episode',
        string='Episodio',
        required=True,
        readonly=True,
    )
    current_type_id = fields.Many2one(
        'medical.episode.type',
        string='Tipo Actual',
        readonly=True,
    )
    new_type_id = fields.Many2one(
        'medical.episode.type',
        string='Nuevo Tipo',
        required=True,
        domain="[('id', '!=', current_type_id)]",
    )
    reason = fields.Text(
        string='Motivo del Cambio',
        required=True,
        help='Explique el motivo del cambio de tipo de episodio',
    )

    def action_confirm(self):
        self.ensure_one()
        episode = self.episode_id

        if episode.state not in ('draft', 'in_progress'):
            raise UserError(
                'Solo se puede cambiar el tipo de episodios en borrador o en curso.'
            )

        if self.new_type_id == episode.episode_type_id:
            raise UserError('El nuevo tipo debe ser diferente al actual.')

        old_type = episode.episode_type_id

        # Si no tiene tipo original, setearlo ahora
        vals = {
            'previous_type_ids': [(4, old_type.id)],
            'episode_type_id': self.new_type_id.id,
        }
        if not episode.original_episode_type_id:
            vals['original_episode_type_id'] = old_type.id

        episode.write(vals)

        # Registrar en timeline
        episode._log_event(
            'episode_escalated',
            f'Episodio cambiado de {old_type.name} a {self.new_type_id.name}',
            f'Motivo: {self.reason}\nUsuario: {self.env.user.name}',
        )

        return {'type': 'ir.actions.act_window_close'}
