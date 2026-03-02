# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError


class MedicalSurgicalSheet(models.Model):
    _name = 'medical.surgical.sheet'
    _description = 'Foja Quirúrgica'
    _inherit = ['mail.thread']
    _order = 'surgery_date desc, id desc'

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
    clinical_record_id = fields.Many2one(
        related='episode_id.clinical_record_id',
        store=True,
        string='Historia Clínica',
    )

    state = fields.Selection([
        ('draft', 'Borrador'),
        ('scheduled', 'Programada'),
        ('in_progress', 'En Curso'),
        ('completed', 'Completada'),
        ('cancelled', 'Cancelada'),
    ], string='Estado', default='draft', required=True, tracking=True)

    # ── Datos generales ──
    name = fields.Char(
        string='Procedimiento',
        required=True,
        tracking=True,
        help='Nombre del procedimiento quirúrgico',
    )
    surgery_type = fields.Selection([
        ('programmed', 'Programada'),
        ('urgent', 'Urgencia'),
        ('emergency', 'Emergencia'),
    ], string='Tipo de Cirugía', required=True, default='programmed', tracking=True)

    laterality = fields.Selection([
        ('na', 'No Aplica'),
        ('left', 'Izquierda'),
        ('right', 'Derecha'),
        ('bilateral', 'Bilateral'),
    ], string='Lateralidad', default='na')

    # ── Diagnósticos ──
    preoperative_diagnosis = fields.Text(
        string='Diagnóstico Preoperatorio',
        tracking=True,
    )
    postoperative_diagnosis = fields.Text(
        string='Diagnóstico Postoperatorio',
    )

    # ── Tiempos quirúrgicos ──
    surgery_date = fields.Date(
        string='Fecha Cirugía',
        default=fields.Date.today,
        required=True,
        tracking=True,
    )
    time_entry_or = fields.Float(
        string='Ingreso a Quirófano',
        help='Hora en formato 24h (ej: 14.30 = 14:30)',
    )
    time_anesthesia_start = fields.Float(
        string='Inicio Anestesia',
    )
    time_incision = fields.Float(
        string='Incisión',
    )
    time_closure = fields.Float(
        string='Cierre',
    )
    time_anesthesia_end = fields.Float(
        string='Fin Anestesia',
    )
    time_exit_or = fields.Float(
        string='Salida de Quirófano',
    )
    surgical_duration = fields.Float(
        string='Duración Quirúrgica (min)',
        compute='_compute_surgical_duration',
    )

    @api.depends('time_incision', 'time_closure')
    def _compute_surgical_duration(self):
        for rec in self:
            if rec.time_incision and rec.time_closure and rec.time_closure > rec.time_incision:
                rec.surgical_duration = (rec.time_closure - rec.time_incision) * 60
            else:
                rec.surgical_duration = 0

    # ── Equipo quirúrgico ──
    surgeon_id = fields.Many2one(
        'res.partner',
        string='Cirujano Principal',
        tracking=True,
    )
    first_assistant_id = fields.Many2one(
        'res.partner',
        string='Primer Ayudante',
    )
    second_assistant_id = fields.Many2one(
        'res.partner',
        string='Segundo Ayudante',
    )
    anesthesiologist_id = fields.Many2one(
        'res.partner',
        string='Anestesiólogo',
    )
    instrumentist_id = fields.Many2one(
        'res.partner',
        string='Instrumentadora',
    )
    circulating_nurse_id = fields.Many2one(
        'res.users',
        string='Enfermero/a Circulante',
    )

    # ── Anestesia ──
    anesthesia_type = fields.Selection([
        ('general', 'General'),
        ('regional', 'Regional'),
        ('local', 'Local'),
        ('spinal', 'Raquídea'),
        ('epidural', 'Epidural'),
        ('combined', 'Combinada'),
        ('sedation', 'Sedación'),
    ], string='Tipo de Anestesia')
    asa_classification = fields.Selection([
        ('I', 'ASA I - Sano'),
        ('II', 'ASA II - Enfermedad leve'),
        ('III', 'ASA III - Enfermedad severa'),
        ('IV', 'ASA IV - Riesgo vital'),
        ('V', 'ASA V - Moribundo'),
        ('VI', 'ASA VI - Muerte cerebral'),
    ], string='Clasificación ASA')
    anesthesia_notes = fields.Text(
        string='Notas de Anestesia',
    )

    # ── Técnica quirúrgica ──
    surgical_approach = fields.Selection([
        ('open', 'Abierta'),
        ('laparoscopic', 'Laparoscópica'),
        ('robotic', 'Robótica'),
        ('endoscopic', 'Endoscópica'),
        ('arthroscopic', 'Artroscópica'),
        ('percutaneous', 'Percutánea'),
        ('mixed', 'Mixta'),
    ], string='Abordaje')
    technique_description = fields.Html(
        string='Descripción de Técnica',
        help='Descripción detallada del procedimiento quirúrgico realizado',
    )
    findings = fields.Html(
        string='Hallazgos',
    )

    # ── Conteo quirúrgico ──
    gauze_count_initial = fields.Integer(string='Gasas Inicio')
    gauze_count_final = fields.Integer(string='Gasas Final')
    gauze_count_ok = fields.Boolean(
        string='Conteo Gasas Correcto',
        compute='_compute_gauze_count',
    )
    instrument_count_ok = fields.Boolean(
        string='Conteo Instrumental Correcto',
        default=True,
    )
    count_notes = fields.Text(
        string='Observaciones Conteo',
    )

    @api.depends('gauze_count_initial', 'gauze_count_final')
    def _compute_gauze_count(self):
        for rec in self:
            if rec.gauze_count_initial and rec.gauze_count_final:
                rec.gauze_count_ok = rec.gauze_count_initial == rec.gauze_count_final
            else:
                rec.gauze_count_ok = True

    # ── Muestras / Biopsias ──
    has_biopsy = fields.Boolean(string='Envío de Muestra/Biopsia')
    biopsy_description = fields.Text(
        string='Descripción Muestra',
        help='Material enviado a anatomía patológica',
    )

    # ── Implantes / Prótesis ──
    has_implant = fields.Boolean(string='Implante/Prótesis')
    implant_description = fields.Text(
        string='Descripción Implante',
        help='Tipo, marca, lote, vencimiento del implante',
    )

    # ── Complicaciones ──
    has_complications = fields.Boolean(string='Complicaciones')
    complications = fields.Text(
        string='Detalle Complicaciones',
    )

    # ── Sangrado y transfusiones ──
    estimated_blood_loss = fields.Float(
        string='Pérdida Sanguínea Estimada (ml)',
        digits=(8, 0),
    )
    transfusion = fields.Boolean(string='Transfusión')
    transfusion_detail = fields.Text(
        string='Detalle Transfusión',
        help='Tipo de hemoderivado, volumen, unidades',
    )

    # ── Drenajes ──
    drains_placed = fields.Text(
        string='Drenajes Colocados',
        help='Tipo y ubicación de drenajes',
    )

    # ── Indicaciones postoperatorias ──
    postoperative_destination = fields.Selection([
        ('ward', 'Sala/Piso'),
        ('icu', 'UTI'),
        ('recovery', 'Recuperación'),
        ('ambulatory', 'Alta ambulatoria'),
    ], string='Destino Postoperatorio')
    postoperative_notes = fields.Text(
        string='Indicaciones Postoperatorias',
    )

    # ── Observaciones generales ──
    notes = fields.Text(
        string='Observaciones',
    )

    # ── Checklist seguridad quirúrgica (OMS) ──
    checklist_patient_id = fields.Boolean(string='Identidad paciente verificada')
    checklist_site_marked = fields.Boolean(string='Sitio quirúrgico marcado')
    checklist_consent = fields.Boolean(string='Consentimiento firmado')
    checklist_allergies_checked = fields.Boolean(string='Alergias verificadas')
    checklist_antibiotics = fields.Boolean(string='Profilaxis antibiótica administrada')
    checklist_equipment = fields.Boolean(string='Equipamiento verificado')

    def _float_to_time_str(self, value):
        """Convierte float (14.30) a string '14:30'."""
        if not value:
            return ''
        hours = int(value)
        minutes = int(round((value - hours) * 60))
        return f'{hours:02d}:{minutes:02d}'

    def action_schedule(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError('Solo se pueden programar fojas en borrador.')
            rec.write({'state': 'scheduled'})

    def action_start(self):
        for rec in self:
            if rec.state not in ('draft', 'scheduled'):
                raise UserError('Solo se pueden iniciar fojas en borrador o programadas.')
            rec.write({'state': 'in_progress'})

    def action_complete(self):
        for rec in self:
            if rec.state != 'in_progress':
                raise UserError('Solo se pueden completar fojas en curso.')
            rec.write({'state': 'completed'})
            # Log en HC
            if rec.clinical_record_id:
                rec.clinical_record_id.log_event(
                    'procedure',
                    f'Cirugía completada: {rec.name}',
                    f'Cirujano: {rec.surgeon_id.name or "-"}\n'
                    f'Tipo: {dict(rec._fields["surgery_type"].selection).get(rec.surgery_type, "-")}\n'
                    f'Anestesia: {dict(rec._fields["anesthesia_type"].selection).get(rec.anesthesia_type, "-")}\n'
                    f'Duración: {rec.surgical_duration:.0f} min\n'
                    f'Complicaciones: {"Sí" if rec.has_complications else "No"}',
                    ref_model='medical.surgical.sheet',
                    ref_id=rec.id,
                )

    def action_cancel(self):
        for rec in self:
            if rec.state == 'completed':
                raise UserError('No se puede cancelar una foja completada.')
            rec.write({'state': 'cancelled'})
