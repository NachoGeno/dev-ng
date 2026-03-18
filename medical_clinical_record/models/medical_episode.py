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
    original_episode_type_id = fields.Many2one(
        'medical.episode.type',
        string='Tipo Original',
        readonly=True,
        help='Tipo de episodio con el que se creó originalmente',
    )
    previous_type_ids = fields.Many2many(
        'medical.episode.type',
        'medical_episode_previous_types_rel',
        'episode_id',
        'episode_type_id',
        string='Tipos Anteriores',
        readonly=True,
    )
    was_escalated = fields.Boolean(
        string='Fue Escalado',
        compute='_compute_was_escalated',
        store=True,
    )

    @api.depends('previous_type_ids')
    def _compute_was_escalated(self):
        for rec in self:
            rec.was_escalated = bool(rec.previous_type_ids)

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
    occupation_id = fields.Many2one(
        'medical.resource.occupation',
        string='Cama / Habitación',
        tracking=True,
        help='Ocupación de recurso (cama/habitación) asociada a este episodio',
    )
    resource_id = fields.Many2one(
        related='occupation_id.resource_id',
        string='Recurso',
        store=True,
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
    order_ids = fields.One2many(
        'medical.order',
        'episode_id',
        string='Órdenes Médicas',
    )
    nursing_sheet_ids = fields.One2many(
        'medical.nursing.sheet',
        'episode_id',
        string='Hojas de Enfermería',
    )
    surgical_sheet_ids = fields.One2many(
        'medical.surgical.sheet',
        'episode_id',
        string='Fojas Quirúrgicas',
    )
    interconsultation_ids = fields.One2many(
        'medical.interconsultation',
        'episode_id',
        string='Interconsultas',
    )

    # Secciones habilitadas (acumulativas: una vez habilitada, no se deshabilita)
    has_evolution = fields.Boolean(
        string='Evoluciones',
        compute='_compute_enabled_sections',
        store=True,
    )
    has_vital_signs = fields.Boolean(
        string='Signos Vitales',
        compute='_compute_enabled_sections',
        store=True,
    )
    has_diagnosis = fields.Boolean(
        string='Diagnósticos',
        compute='_compute_enabled_sections',
        store=True,
    )
    has_indications = fields.Boolean(
        string='Indicaciones',
        compute='_compute_enabled_sections',
        store=True,
    )
    has_orders = fields.Boolean(
        string='Órdenes Médicas',
        compute='_compute_enabled_sections',
        store=True,
    )
    has_nursing = fields.Boolean(
        string='Enfermería',
        compute='_compute_enabled_sections',
        store=True,
    )
    has_surgery = fields.Boolean(
        string='Cirugía',
        compute='_compute_enabled_sections',
        store=True,
    )
    has_interconsultation = fields.Boolean(
        string='Interconsultas',
        compute='_compute_enabled_sections',
        store=True,
    )
    is_hospitalization = fields.Boolean(
        string='Es Internación',
        compute='_compute_enabled_sections',
        store=True,
    )

    @api.depends('episode_type_id', 'previous_type_ids')
    def _compute_enabled_sections(self):
        """Las secciones se acumulan: si algún tipo (actual o anterior) las habilita, quedan habilitadas."""
        section_fields = [
            'has_evolution', 'has_vital_signs', 'has_diagnosis',
            'has_indications', 'has_orders', 'has_nursing',
            'has_surgery', 'has_interconsultation', 'is_hospitalization',
        ]
        for rec in self:
            all_types = rec.episode_type_id | rec.previous_type_ids
            for field_name in section_fields:
                setattr(rec, field_name, any(getattr(t, field_name, False) for t in all_types))

    # ── Datos de Ingreso (solo internación) ──
    admission_service = fields.Char(
        string='Servicio de Internación',
        help='Ej: Clínica Médica, Cirugía, UTI, Guardia',
    )
    admission_diagnosis = fields.Text(
        string='Diagnóstico de Ingreso',
    )

    # Responsable / Acompañante
    responsible_name = fields.Char(string='Nombre del Responsable')
    responsible_document = fields.Char(string='DNI Responsable')
    responsible_relationship = fields.Selection([
        ('father', 'Padre'),
        ('mother', 'Madre'),
        ('son_daughter', 'Hijo/a'),
        ('spouse', 'Cónyuge'),
        ('sibling', 'Hermano/a'),
        ('companion', 'Acompañante'),
        ('tutor', 'Tutor/a'),
        ('other', 'Otro'),
    ], string='Parentesco')
    responsible_phone = fields.Char(string='Teléfono Responsable')
    responsible_address = fields.Char(string='Domicilio Responsable')

    # Consentimiento
    consent_signed = fields.Boolean(
        string='Consentimiento Firmado',
        default=False,
        help='Indica si el paciente/responsable firmó el consentimiento '
             '(la firma física se adjunta como archivo escaneado)',
    )
    consent_attachment_ids = fields.Many2many(
        'ir.attachment',
        'medical_episode_consent_rel',
        'episode_id',
        'attachment_id',
        string='Consentimiento Adjunto',
        help='Escaneo del consentimiento firmado',
    )

    # ── Epicrisis / Alta (solo internación) ──
    discharge_date = fields.Datetime(
        string='Fecha/Hora de Egreso',
        tracking=True,
    )
    discharge_type = fields.Selection([
        ('medical', 'Alta Médica'),
        ('voluntary', 'Alta Voluntaria'),
        ('transfer', 'Derivación / Traslado'),
        ('death', 'Óbito'),
        ('escape', 'Fuga'),
        ('other', 'Otro'),
    ], string='Tipo de Alta', tracking=True)
    discharge_diagnosis_id = fields.Many2one(
        'medical.cie10',
        string='Diagnóstico de Egreso (CIE-10)',
    )
    discharge_diagnosis_text = fields.Text(
        string='Diagnóstico de Egreso',
    )
    comorbidities = fields.Text(
        string='Comorbilidades',
        help='Enfermedades concomitantes relevantes durante la internación',
    )
    epicrisis_summary = fields.Html(
        string='Resumen de Epicrisis',
        help='Resumen de la internación: motivo, evolución, procedimientos, tratamiento',
    )
    treatment_plan = fields.Text(
        string='Plan Terapéutico al Alta',
        help='Indicaciones, medicación, dieta, cuidados al alta',
    )
    next_appointment = fields.Text(
        string='Próximo Control',
        help='Fecha y lugar del próximo control, estudios pendientes',
    )
    transfer_destination = fields.Char(
        string='Destino de Derivación',
        help='Institución o servicio al que se deriva (solo si Tipo Alta = Derivación)',
    )
    days_hospitalized = fields.Integer(
        string='Días de Internación',
        compute='_compute_days_hospitalized',
    )

    @api.depends('date_start', 'discharge_date', 'date_end')
    def _compute_days_hospitalized(self):
        for rec in self:
            end = rec.discharge_date or rec.date_end
            if rec.date_start and end:
                delta = end - rec.date_start
                rec.days_hospitalized = max(delta.days, 1)
            else:
                rec.days_hospitalized = 0

    # Datos del paciente (para mostrar en el episodio)
    patient_age = fields.Integer(related='patient_id.patient_age', string='Edad')
    patient_prestadora_id = fields.Many2one(
        related='patient_id.patient_prestadora_id',
        string='Obra Social',
    )
    patient_prestadora_plan = fields.Char(
        related='patient_id.patient_prestadora_plan',
        string='Plan',
    )
    patient_prestadora_number = fields.Char(
        related='patient_id.patient_prestadora_number',
        string='Nro Afiliado',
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
    interconsultation_count = fields.Integer(compute='_compute_counts')

    def _compute_counts(self):
        for rec in self:
            rec.evolution_count = len(rec.evolution_ids)
            rec.vital_signs_count = len(rec.vital_signs_ids)
            rec.diagnosis_count = len(rec.diagnosis_ids)
            rec.indication_count = len(rec.indication_ids)
            rec.interconsultation_count = len(rec.interconsultation_ids)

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
            if vals.get('episode_type_id') and not vals.get('original_episode_type_id'):
                vals['original_episode_type_id'] = vals['episode_type_id']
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
            if rec.has_evolution:
                confirmed = rec.evolution_ids.filtered(
                    lambda e: e.state in ('confirmed', 'signed')
                )
                if not confirmed:
                    raise UserError(
                        'Debe confirmar al menos una evolución antes de enviar a firma.'
                    )
            if rec.has_diagnosis:
                if not rec.diagnosis_ids and not rec.main_diagnosis_id:
                    raise UserError(
                        'Debe registrar al menos un diagnóstico antes de enviar a firma.'
                    )
            if rec.is_hospitalization:
                if not rec.consent_signed:
                    raise UserError(
                        'Debe confirmar que el consentimiento fue firmado antes de enviar a firma.'
                    )
            rec.write({'state': 'awaiting_signature'})

    def action_sign(self):
        self.ensure_one()
        if self.state != 'awaiting_signature':
            raise UserError('Solo se pueden firmar episodios en estado "Esperando Firma".')
        return {
            'name': 'Confirmar Firma del Episodio',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.episode.sign.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_episode_id': self.id,
            },
        }

    def _do_sign(self):
        self.ensure_one()
        if self.state != 'awaiting_signature':
            raise UserError('Solo se pueden firmar episodios en estado "Esperando Firma".')
        self.write({
            'state': 'signed',
            'signed_by_id': self.env.user.id,
            'signature_date': fields.Datetime.now(),
        })
        self._log_event(
            'episode_signed',
            f'Episodio firmado - {self.name}',
            f'Firmado por: {self.env.user.name}',
        )

    def action_close(self):
        for rec in self:
            if rec.state != 'signed':
                raise UserError('Solo se pueden cerrar episodios firmados.')
            # Validar epicrisis para internación
            if rec.is_hospitalization:
                if not rec.discharge_type:
                    raise UserError(
                        'Debe completar el Tipo de Alta en la pestaña '
                        '"Epicrisis / Alta" antes de cerrar el episodio.'
                    )
                if not rec.discharge_date:
                    rec.discharge_date = fields.Datetime.now()
            rec.write({
                'state': 'closed',
                'date_end': fields.Datetime.now(),
            })
            # Log en HC
            desc = f'Diagnóstico principal: {rec.main_diagnosis_id.display_name or "-"}'
            if rec.is_hospitalization:
                desc += (
                    f'\nTipo alta: {dict(rec._fields["discharge_type"].selection).get(rec.discharge_type, "-")}'
                    f'\nDías internación: {rec.days_hospitalized}'
                    f'\nDx egreso: {rec.discharge_diagnosis_id.display_name or rec.discharge_diagnosis_text or "-"}'
                )
            rec._log_event(
                'episode_closed',
                f'Episodio cerrado - {rec.name}',
                desc,
            )

    def action_escalate_episode(self):
        """Abre wizard para cambiar el tipo de episodio (escalar)."""
        self.ensure_one()
        if self.state not in ('draft', 'in_progress'):
            raise UserError('Solo se puede cambiar el tipo de episodios en borrador o en curso.')
        return {
            'name': 'Cambiar Tipo de Episodio',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.episode.escalate.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_episode_id': self.id,
                'default_current_type_id': self.episode_type_id.id,
            },
        }

    def action_open_interconsultation_wizard(self):
        """Abre wizard para solicitar una interconsulta entre especialidades."""
        self.ensure_one()
        if self.state not in ('draft', 'in_progress'):
            raise UserError('Solo se pueden solicitar interconsultas en episodios en borrador o en curso.')
        return {
            'name': 'Solicitar Interconsulta',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.interconsultation.request.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_episode_id': self.id,
            },
        }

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

    def action_print_clinical_record(self):
        """Imprime el PDF de la HC completa del paciente."""
        self.ensure_one()
        cr = self._ensure_clinical_record()
        return self.env.ref(
            'medical_clinical_record.action_report_clinical_record'
        ).report_action(cr)
