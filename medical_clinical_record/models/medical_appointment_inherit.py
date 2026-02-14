# -*- coding: utf-8 -*-
from odoo import models, fields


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

    def action_cancel(self):
        res = super().action_cancel()
        for rec in self:
            rec._log_hce_event(
                'appointment_cancelled',
                f'Turno cancelado - {rec.name}',
                f'Motivo: {rec.cancellation_reason or "-"}',
            )
        return res
