# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError


class MedicalEpisode(models.Model):
    _name = 'medical.episode'
    _description = 'Episodio de Atención'
    _inherit = ['mail.thread']
    _order = 'date_start desc, id desc'

    name = fields.Char(
        string='Número',
        required=True,
        copy=False,
        readonly=True,
        default='Nuevo',
    )
    patient_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        required=True,
        domain=[('is_patient', '=', True)],
        index=True,
        tracking=True,
    )
    episode_type_id = fields.Many2one(
        'medical.episode.type',
        string='Tipo de Episodio',
        required=True,
        tracking=True,
    )
    date_start = fields.Datetime(
        string='Fecha/Hora Inicio',
        default=fields.Datetime.now,
        required=True,
        tracking=True,
    )
    date_end = fields.Datetime(
        string='Fecha/Hora Cierre',
        tracking=True,
    )
    doctor_id = fields.Many2one(
        'res.partner',
        string='Profesional Responsable',
        domain=[('is_doctor', '=', True)],
        required=True,
        tracking=True,
    )
    specialty_id = fields.Many2one(
        'medical.specialty',
        string='Especialidad',
        tracking=True,
    )
    state = fields.Selection(
        selection=[
            ('draft', 'Borrador'),
            ('in_progress', 'En Curso'),
            ('awaiting_signature', 'Esperando Firma'),
            ('signed', 'Firmado'),
            ('closed', 'Cerrado'),
            ('cancelled', 'Anulado'),
        ],
        string='Estado',
        default='draft',
        required=True,
        tracking=True,
        index=True,
    )
    origin_type = fields.Selection(
        selection=[
            ('appointment', 'Turno'),
            ('admission', 'Admisión'),
            ('spontaneous', 'Demanda Espontánea'),
        ],
        string='Origen',
        default='spontaneous',
        tracking=True,
    )
    clinical_record_id = fields.Many2one(
        'medical.clinical.record',
        string='Historia Clínica',
        index=True,
    )
    appointment_id = fields.Many2one(
        'medical.appointment',
        string='Turno Origen',
    )
    reason = fields.Text(
        string='Motivo de Consulta',
    )
    notes = fields.Text(
        string='Notas',
    )

    # Diagnósticos
    main_diagnosis_id = fields.Many2one(
        'medical.cie10',
        string='Diagnóstico Principal',
    )
    secondary_diagnosis_ids = fields.Many2many(
        'medical.cie10',
        'medical_episode_secondary_diagnosis_rel',
        'episode_id',
        'cie10_id',
        string='Diagnósticos Secundarios',
    )

    # Relaciones con eventos clínicos
    evolution_ids = fields.One2many(
        'medical.evolution',
        'episode_id',
        string='Evoluciones',
    )
    vital_signs_ids = fields.One2many(
        'medical.vital.signs',
        'episode_id',
        string='Signos Vitales',
    )
    diagnosis_ids = fields.One2many(
        'medical.diagnosis',
        'episode_id',
        string='Diagnósticos',
    )
    indication_ids = fields.One2many(
        'medical.indication',
        'episode_id',
        string='Indicaciones',
    )

    # Secciones habilitadas (desde tipo de episodio)
    has_evolution = fields.Boolean(related='episode_type_id.has_evolution')
    has_vital_signs = fields.Boolean(related='episode_type_id.has_vital_signs')
    has_diagnosis = fields.Boolean(related='episode_type_id.has_diagnosis')
    has_indications = fields.Boolean(related='episode_type_id.has_indications')
    has_orders = fields.Boolean(related='episode_type_id.has_orders')
    has_nursing = fields.Boolean(related='episode_type_id.has_nursing')

    # Datos del paciente (para mostrar en el episodio)
    patient_age = fields.Integer(related='patient_id.patient_age', string='Edad')
    patient_prestadora_id = fields.Many2one(
        related='patient_id.patient_prestadora_id',
        string='Obra Social',
    )

    # Firma
    signed_by_id = fields.Many2one(
        'res.users',
        string='Firmado por',
        readonly=True,
    )
    signature_date = fields.Datetime(
        string='Fecha de Firma',
        readonly=True,
    )

    # Contadores
    evolution_count = fields.Integer(compute='_compute_counts')
    vital_signs_count = fields.Integer(compute='_compute_counts')
    diagnosis_count = fields.Integer(compute='_compute_counts')
    indication_count = fields.Integer(compute='_compute_counts')

    def _compute_counts(self):
        for rec in self:
            rec.evolution_count = len(rec.evolution_ids)
            rec.vital_signs_count = len(rec.vital_signs_ids)
            rec.diagnosis_count = len(rec.diagnosis_ids)
            rec.indication_count = len(rec.indication_ids)

    def _ensure_clinical_record(self):
        """Asegura que el episodio tenga una HC asociada."""
        self.ensure_one()
        if not self.clinical_record_id and self.patient_id:
            cr = self.env['medical.clinical.record'].get_or_create(self.patient_id.id)
            self.clinical_record_id = cr.id
        return self.clinical_record_id

    def _log_event(self, event_type, summary, description=False):
        """Registra un evento en la HC del paciente."""
        for rec in self:
            cr = rec._ensure_clinical_record()
            if cr:
                cr.log_event(event_type, summary, description,
                             ref_model='medical.episode', ref_id=rec.id)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            # Validar que no exista un episodio abierto para el paciente
            if vals.get('patient_id'):
                open_episode = self.search([
                    ('patient_id', '=', vals['patient_id']),
                    ('state', 'in', ('draft', 'in_progress', 'awaiting_signature')),
                ], limit=1)
                if open_episode:
                    patient = self.env['res.partner'].browse(vals['patient_id'])
                    raise UserError(
                        f'El paciente {patient.name} ya tiene un episodio abierto '
                        f'({open_episode.name} - {open_episode.state}). '
                        f'Debe cerrarlo o anularlo antes de crear uno nuevo.'
                    )
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'medical.episode') or 'Nuevo'
            # Auto-asignar HC
            if vals.get('patient_id') and not vals.get('clinical_record_id'):
                cr = self.env['medical.clinical.record'].get_or_create(vals['patient_id'])
                vals['clinical_record_id'] = cr.id
        return super().create(vals_list)

    @api.onchange('doctor_id')
    def _onchange_doctor_id(self):
        if self.doctor_id and self.doctor_id.specialty_ids:
            if not self.specialty_id or self.specialty_id not in self.doctor_id.specialty_ids:
                self.specialty_id = self.doctor_id.specialty_ids[0]

    def action_start(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError('Solo se pueden iniciar episodios en borrador.')
            rec.write({'state': 'in_progress'})
            rec._log_event(
                'episode_started',
                f'Atención iniciada - {rec.episode_type_id.name}',
                f'Profesional: {rec.doctor_id.name}\nEspecialidad: {rec.specialty_id.name or "-"}\nMotivo: {rec.reason or "-"}',
            )

    def action_request_signature(self):
        for rec in self:
            if rec.state != 'in_progress':
                raise UserError('Solo se pueden enviar a firma episodios en curso.')
            rec.write({'state': 'awaiting_signature'})

    def action_sign(self):
        for rec in self:
            if rec.state != 'awaiting_signature':
                raise UserError('Solo se pueden firmar episodios en estado "Esperando Firma".')
            rec.write({
                'state': 'signed',
                'signed_by_id': self.env.user.id,
                'signature_date': fields.Datetime.now(),
            })
            rec._log_event(
                'episode_signed',
                f'Episodio firmado - {rec.name}',
                f'Firmado por: {self.env.user.name}',
            )

    def action_close(self):
        for rec in self:
            if rec.state != 'signed':
                raise UserError('Solo se pueden cerrar episodios firmados.')
            rec.write({
                'state': 'closed',
                'date_end': fields.Datetime.now(),
            })
            rec._log_event(
                'episode_closed',
                f'Episodio cerrado - {rec.name}',
                f'Diagnóstico principal: {rec.main_diagnosis_id.display_name or "-"}',
            )

    def action_cancel(self):
        for rec in self:
            if rec.state in ('closed',):
                raise UserError('No se puede anular un episodio cerrado.')
            rec.write({'state': 'cancelled'})

    def action_draft(self):
        for rec in self:
            if rec.state != 'cancelled':
                raise UserError('Solo se pueden reabrir episodios anulados.')
            rec.write({'state': 'draft'})
