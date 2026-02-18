# -*- coding: utf-8 -*-
import logging
from odoo import models, fields, api

_logger = logging.getLogger(__name__)


class MedicalAppointmentInherit(models.Model):
    _inherit = 'medical.appointment'

    episode_id = fields.Many2one(
        'medical.episode',
        string='Episodio Generado',
    )

    def _log_hce_event(self, event_type, summary, description=False):
        """Registra un evento en la HC del paciente desde el turno."""
        for rec in self:
            if rec.patient_id:
                cr = self.env['medical.clinical.record'].get_or_create(rec.patient_id.id)
                cr.log_event(event_type, summary, description,
                             ref_model='medical.appointment', ref_id=rec.id)

    def action_reserve(self):
        res = super().action_reserve()
        for rec in self:
            rec._log_hce_event(
                'appointment_reserved',
                f'Turno reservado - {rec.name}',
                f'Médico: {rec.doctor_id.name or "-"}\nEspecialidad: {rec.specialty_id.name or "-"}\nFecha: {rec.appointment_date}',
            )
        return res

    def action_confirm(self):
        res = super().action_confirm()
        for rec in self:
            rec._log_hce_event(
                'appointment_confirmed',
                f'Turno confirmado - {rec.name}',
                f'Médico: {rec.doctor_id.name or "-"}\nFecha: {rec.appointment_date}',
            )
        return res

    def action_no_show(self):
        res = super().action_no_show()
        for rec in self:
            rec._log_hce_event(
                'appointment_no_show',
                f'Ausencia a turno - {rec.name}',
                f'Médico: {rec.doctor_id.name or "-"}\nFecha: {rec.appointment_date}',
            )
        return res

    def _get_episode_type_for_agenda(self):
        """Map agenda_type to episode_type"""
        self.ensure_one()
        EpisodeType = self.env['medical.episode.type']
        if self.agenda_type == 'consultation':
            ep_type = self.env.ref(
                'medical_clinical_record.episode_type_consultation',
                raise_if_not_found=False,
            )
        else:
            ep_type = self.env.ref(
                'medical_clinical_record.episode_type_procedure',
                raise_if_not_found=False,
            )
        if not ep_type:
            ep_type = EpisodeType.search([], limit=1)
        return ep_type

    def _create_episode(self):
        """Create or link a medical episode for this appointment"""
        self.ensure_one()
        if self.episode_id:
            return self.episode_id
        if not self.patient_id:
            return False

        # Check if patient already has an open episode — link it instead of creating a new one
        open_episode = self.env['medical.episode'].search([
            ('patient_id', '=', self.patient_id.id),
            ('state', 'in', ('draft', 'in_progress', 'awaiting_signature')),
        ], limit=1)
        if open_episode:
            _logger.info('Linking existing open episode %s to appointment %s', open_episode.name, self.name)
            self.episode_id = open_episode
            if not open_episode.appointment_id:
                open_episode.appointment_id = self.id
            return open_episode

        ep_type = self._get_episode_type_for_agenda()
        if not ep_type:
            return False
        episode = self.env['medical.episode'].create({
            'patient_id': self.patient_id.id,
            'doctor_id': self.doctor_id.id if self.doctor_id else False,
            'specialty_id': self.specialty_id.id if self.specialty_id else False,
            'episode_type_id': ep_type.id,
            'date_start': self.appointment_datetime or fields.Datetime.now(),
            'origin_type': 'appointment',
            'appointment_id': self.id,
        })
        self.episode_id = episode
        return episode

    def action_done(self):
        res = super().action_done()
        for rec in self:
            episode = rec._create_episode()
            if episode and episode.state == 'draft':
                episode.action_start()
            rec._log_hce_event(
                'appointment_done',
                f'Turno finalizado - {rec.name}',
                f'Médico: {rec.doctor_id.name or "-"}\nFecha: {rec.appointment_date}',
            )
        return res

    def action_cancel(self):
        for rec in self:
            if rec.episode_id and rec.episode_id.state != 'cancelled':
                rec.episode_id.action_cancel()
        res = super().action_cancel()
        for rec in self:
            rec._log_hce_event(
                'appointment_cancelled',
                f'Turno cancelado - {rec.name}',
                f'Motivo: {rec.cancellation_reason or "-"}',
            )
        return res
