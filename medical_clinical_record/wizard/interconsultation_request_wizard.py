# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError


class InterconsultationRequestWizard(models.TransientModel):
    _name = 'medical.interconsultation.request.wizard'
    _description = 'Solicitar Interconsulta'

    episode_id = fields.Many2one(
        'medical.episode',
        string='Episodio',
        required=True,
        readonly=True,
    )
    requesting_doctor_id = fields.Many2one(
        'res.partner',
        string='Médico Solicitante',
        domain=[('is_doctor', '=', True)],
        required=True,
    )
    specialty_id = fields.Many2one(
        'medical.specialty',
        string='Especialidad Consultada',
        required=True,
    )
    priority = fields.Selection([
        ('normal', 'Normal'),
        ('urgent', 'Urgente'),
        ('emergency', 'Emergencia'),
    ], string='Prioridad', default='normal', required=True)
    reason = fields.Text(
        string='Motivo de la Interconsulta',
        required=True,
    )
    notes = fields.Text(
        string='Notas Adicionales',
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        episode_id = self.env.context.get('default_episode_id') or self.env.context.get('active_id')
        if episode_id:
            episode = self.env['medical.episode'].browse(episode_id)
            if episode.exists():
                res['episode_id'] = episode.id
                if episode.doctor_id:
                    res['requesting_doctor_id'] = episode.doctor_id.id
        return res

    def action_confirm(self):
        self.ensure_one()
        episode = self.episode_id

        if episode.state not in ('draft', 'in_progress'):
            raise UserError(
                'Solo se pueden solicitar interconsultas en episodios en borrador o en curso.'
            )

        ic = self.env['medical.interconsultation'].create({
            'episode_id': episode.id,
            'requesting_doctor_id': self.requesting_doctor_id.id,
            'specialty_id': self.specialty_id.id,
            'priority': self.priority,
            'reason': self.reason,
            'notes': self.notes or False,
        })

        ic.action_notify()

        return {'type': 'ir.actions.act_window_close'}
