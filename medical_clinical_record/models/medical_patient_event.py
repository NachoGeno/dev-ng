# -*- coding: utf-8 -*-
from odoo import models, fields


class MedicalPatientEvent(models.Model):
    _name = 'medical.patient.event'
    _description = 'Evento de Historia Clínica'
    _order = 'date desc, id desc'

    clinical_record_id = fields.Many2one(
        'medical.clinical.record',
        string='Historia Clínica',
        required=True,
        ondelete='cascade',
        index=True,
    )
    patient_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        required=True,
        index=True,
    )
    date = fields.Datetime(
        string='Fecha/Hora',
        default=fields.Datetime.now,
        required=True,
        index=True,
    )
    event_type = fields.Selection(
        selection=[
            ('appointment_reserved', 'Turno Reservado'),
            ('appointment_confirmed', 'Turno Confirmado'),
            ('appointment_done', 'Turno Finalizado'),
            ('appointment_no_show', 'Ausencia a Turno'),
            ('appointment_cancelled', 'Turno Cancelado'),
            ('episode_started', 'Atención Iniciada'),
            ('evolution_added', 'Evolución Registrada'),
            ('vital_signs_added', 'Signos Vitales Registrados'),
            ('diagnosis_added', 'Diagnóstico Registrado'),
            ('indication_added', 'Indicación Registrada'),
            ('episode_signed', 'Episodio Firmado'),
            ('episode_closed', 'Episodio Cerrado'),
            ('episode_escalated', 'Tipo Episodio Cambiado'),
            ('antecedent_added', 'Antecedente Registrado'),
            ('allergy_added', 'Alergia Registrada'),
            ('medication_added', 'Medicación Registrada'),
            ('interconsultation_notified', 'Interconsulta Solicitada'),
            ('interconsultation_responded', 'Interconsulta Respondida'),
            ('note', 'Nota'),
        ],
        string='Tipo de Evento',
        required=True,
        index=True,
    )
    summary = fields.Char(
        string='Resumen',
        required=True,
    )
    description = fields.Text(
        string='Detalle',
    )
    author_id = fields.Many2one(
        'res.users',
        string='Registrado por',
        default=lambda self: self.env.user,
        readonly=True,
    )

    # Referencia genérica al registro origen
    ref_model = fields.Char(
        string='Modelo Origen',
    )
    ref_id = fields.Integer(
        string='ID Origen',
    )

    # Icono/color para el timeline
    icon = fields.Char(
        compute='_compute_icon',
    )
    color = fields.Char(
        compute='_compute_color',
    )

    def _compute_icon(self):
        icon_map = {
            'appointment_reserved': 'fa-calendar',
            'appointment_confirmed': 'fa-calendar-check-o',
            'appointment_done': 'fa-check-circle',
            'appointment_no_show': 'fa-times-circle',
            'appointment_cancelled': 'fa-ban',
            'episode_started': 'fa-stethoscope',
            'evolution_added': 'fa-file-text',
            'vital_signs_added': 'fa-heartbeat',
            'diagnosis_added': 'fa-medkit',
            'indication_added': 'fa-prescription',
            'episode_signed': 'fa-pencil-square',
            'episode_closed': 'fa-lock',
            'episode_escalated': 'fa-exchange',
            'antecedent_added': 'fa-history',
            'allergy_added': 'fa-exclamation-triangle',
            'medication_added': 'fa-pills',
            'interconsultation_notified': 'fa-exchange',
            'interconsultation_responded': 'fa-reply',
            'note': 'fa-sticky-note',
        }
        for rec in self:
            rec.icon = icon_map.get(rec.event_type, 'fa-circle')

    def _compute_color(self):
        color_map = {
            'appointment_reserved': '#3498db',
            'appointment_confirmed': '#2ecc71',
            'appointment_done': '#27ae60',
            'appointment_no_show': '#e74c3c',
            'appointment_cancelled': '#95a5a6',
            'episode_started': '#2980b9',
            'evolution_added': '#8e44ad',
            'vital_signs_added': '#e67e22',
            'diagnosis_added': '#c0392b',
            'indication_added': '#16a085',
            'episode_signed': '#2c3e50',
            'episode_closed': '#7f8c8d',
            'episode_escalated': '#f39c12',
            'antecedent_added': '#f39c12',
            'allergy_added': '#e74c3c',
            'medication_added': '#1abc9c',
            'interconsultation_notified': '#8e44ad',
            'interconsultation_responded': '#27ae60',
            'note': '#bdc3c7',
        }
        for rec in self:
            rec.color = color_map.get(rec.event_type, '#95a5a6')
