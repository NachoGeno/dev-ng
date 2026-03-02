# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError


class MedicalNursingSheet(models.Model):
    _name = 'medical.nursing.sheet'
    _description = 'Hoja de Enfermería'
    _inherit = ['mail.thread']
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
    clinical_record_id = fields.Many2one(
        related='episode_id.clinical_record_id',
        store=True,
        string='Historia Clínica',
    )

    # ── Turno / Guardia ──
    date = fields.Datetime(
        string='Fecha/Hora Inicio',
        default=fields.Datetime.now,
        required=True,
        tracking=True,
    )
    shift = fields.Selection([
        ('morning', 'Mañana (06-14)'),
        ('afternoon', 'Tarde (14-22)'),
        ('night', 'Noche (22-06)'),
    ], string='Turno', required=True, tracking=True)

    nurse_id = fields.Many2one(
        'res.users',
        string='Enfermero/a Responsable',
        default=lambda self: self.env.user,
        required=True,
        tracking=True,
    )

    state = fields.Selection([
        ('draft', 'Borrador'),
        ('in_progress', 'En Curso'),
        ('closed', 'Cerrado'),
        ('cancelled', 'Anulado'),
    ], string='Estado', default='draft', required=True, tracking=True)

    # ── Evaluación inicial del turno ──
    patient_condition = fields.Selection([
        ('stable', 'Estable'),
        ('guarded', 'Reservado'),
        ('serious', 'Grave'),
        ('critical', 'Crítico'),
    ], string='Estado General del Paciente')

    consciousness_level = fields.Selection([
        ('alert', 'Alerta'),
        ('verbal', 'Responde a voz'),
        ('pain', 'Responde a dolor'),
        ('unresponsive', 'No responde'),
    ], string='Nivel de Conciencia')

    # ── Vías y dispositivos ──
    peripheral_iv = fields.Boolean(string='Vía Periférica')
    peripheral_iv_location = fields.Char(string='Ubicación VP')
    central_iv = fields.Boolean(string='Vía Central')
    central_iv_type = fields.Char(string='Tipo/Ubicación VC')
    urinary_catheter = fields.Boolean(string='Sonda Vesical')
    nasogastric_tube = fields.Boolean(string='Sonda Nasogástrica')
    oxygen_therapy = fields.Boolean(string='Oxigenoterapia')
    oxygen_device = fields.Char(string='Dispositivo O2')
    oxygen_flow = fields.Char(string='Flujo O2 (L/min)')
    drains = fields.Text(string='Drenajes / Ostomías')
    other_devices = fields.Text(string='Otros Dispositivos')

    # ── Balance Hídrico ──
    intake_iv = fields.Float(string='Ingesta IV (ml)', digits=(8, 1))
    intake_oral = fields.Float(string='Ingesta Oral (ml)', digits=(8, 1))
    intake_other = fields.Float(string='Otros Ingresos (ml)', digits=(8, 1))
    output_urine = fields.Float(string='Diuresis (ml)', digits=(8, 1))
    output_drain = fields.Float(string='Drenajes (ml)', digits=(8, 1))
    output_vomit = fields.Float(string='Vómitos (ml)', digits=(8, 1))
    output_other = fields.Float(string='Otras Pérdidas (ml)', digits=(8, 1))
    total_intake = fields.Float(
        string='Total Ingresos',
        compute='_compute_balance',
        digits=(8, 1),
    )
    total_output = fields.Float(
        string='Total Egresos',
        compute='_compute_balance',
        digits=(8, 1),
    )
    hydric_balance = fields.Float(
        string='Balance Hídrico',
        compute='_compute_balance',
        digits=(8, 1),
    )

    @api.depends('intake_iv', 'intake_oral', 'intake_other',
                 'output_urine', 'output_drain', 'output_vomit', 'output_other')
    def _compute_balance(self):
        for rec in self:
            rec.total_intake = rec.intake_iv + rec.intake_oral + rec.intake_other
            rec.total_output = rec.output_urine + rec.output_drain + rec.output_vomit + rec.output_other
            rec.hydric_balance = rec.total_intake - rec.total_output

    # ── Cuidados de enfermería ──
    skin_assessment = fields.Selection([
        ('intact', 'Íntegra'),
        ('redness', 'Enrojecimiento'),
        ('wound', 'Herida/Lesión'),
        ('ulcer', 'Úlcera por presión'),
    ], string='Estado de Piel')
    skin_notes = fields.Text(string='Detalle de Piel')
    position_changes = fields.Boolean(string='Rotación de Decúbito')
    fall_risk = fields.Selection([
        ('low', 'Bajo'),
        ('medium', 'Medio'),
        ('high', 'Alto'),
    ], string='Riesgo de Caída')
    pain_assessment = fields.Integer(string='Dolor (EVA 0-10)')
    mobility = fields.Selection([
        ('ambulatory', 'Deambula'),
        ('assisted', 'Deambula con ayuda'),
        ('bedridden', 'En cama'),
    ], string='Movilidad')

    # ── Controles periódicos ──
    control_ids = fields.One2many(
        'medical.nursing.control',
        'sheet_id',
        string='Controles',
    )

    # ── Observaciones ──
    observations = fields.Html(
        string='Observaciones / Novedades',
        help='Novedades del turno, eventos relevantes, comunicaciones',
    )
    handover_notes = fields.Text(
        string='Pase de Guardia',
        help='Información relevante para el siguiente turno',
    )

    def action_start(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError('Solo se pueden iniciar hojas en borrador.')
            rec.write({'state': 'in_progress'})

    def action_close(self):
        for rec in self:
            if rec.state != 'in_progress':
                raise UserError('Solo se pueden cerrar hojas en curso.')
            rec.write({'state': 'closed'})
            # Log en HC
            if rec.clinical_record_id:
                shift_label = dict(rec._fields['shift'].selection).get(rec.shift, '')
                rec.clinical_record_id.log_event(
                    'note',
                    f'Hoja de Enfermería cerrada — Turno {shift_label}',
                    f'Enfermero/a: {rec.nurse_id.name}\n'
                    f'Balance hídrico: {rec.hydric_balance:+.0f} ml\n'
                    f'Estado paciente: {dict(rec._fields["patient_condition"].selection).get(rec.patient_condition, "-")}',
                    ref_model='medical.nursing.sheet',
                    ref_id=rec.id,
                )

    def action_cancel(self):
        for rec in self:
            if rec.state == 'closed':
                raise UserError('No se puede anular una hoja cerrada.')
            rec.write({'state': 'cancelled'})


class MedicalNursingControl(models.Model):
    _name = 'medical.nursing.control'
    _description = 'Control de Enfermería'
    _order = 'datetime, id'

    sheet_id = fields.Many2one(
        'medical.nursing.sheet',
        string='Hoja de Enfermería',
        required=True,
        ondelete='cascade',
        index=True,
    )
    patient_id = fields.Many2one(
        related='sheet_id.patient_id',
        store=True,
        string='Paciente',
    )

    datetime = fields.Datetime(
        string='Fecha/Hora',
        default=fields.Datetime.now,
        required=True,
    )
    nurse_id = fields.Many2one(
        'res.users',
        string='Enfermero/a',
        default=lambda self: self.env.user,
        required=True,
    )

    # ── Vínculo con signos vitales ──
    vital_signs_id = fields.Many2one(
        'medical.vital.signs',
        string='Signos Vitales',
        ondelete='set null',
        readonly=True,
        help='Registro de signos vitales generado automáticamente',
    )

    # ── Signos vitales ──
    systolic_bp = fields.Integer(string='TA Sist.')
    diastolic_bp = fields.Integer(string='TA Diast.')
    heart_rate = fields.Integer(string='FC')
    respiratory_rate = fields.Integer(string='FR')
    temperature = fields.Float(string='T° (°C)', digits=(3, 1))
    oxygen_saturation = fields.Float(string='SatO2 (%)', digits=(4, 1))
    glycemia = fields.Integer(string='Glucemia')

    blood_pressure_display = fields.Char(
        string='TA',
        compute='_compute_blood_pressure_display',
    )

    @api.depends('systolic_bp', 'diastolic_bp')
    def _compute_blood_pressure_display(self):
        for rec in self:
            if rec.systolic_bp and rec.diastolic_bp:
                rec.blood_pressure_display = f"{rec.systolic_bp}/{rec.diastolic_bp}"
            else:
                rec.blood_pressure_display = ''

    # ── Estado ──
    consciousness = fields.Selection([
        ('alert', 'Alerta'),
        ('verbal', 'Resp. Voz'),
        ('pain', 'Resp. Dolor'),
        ('unresponsive', 'No Responde'),
    ], string='Conciencia')
    pain_scale = fields.Integer(string='Dolor (0-10)')

    # ── Balance parcial ──
    intake_ml = fields.Float(string='Ingreso (ml)', digits=(8, 1))
    output_ml = fields.Float(string='Egreso (ml)', digits=(8, 1))

    # ── Cuidados realizados ──
    medication_administered = fields.Text(
        string='Medicación Administrada',
        help='Medicamentos administrados en este control',
    )
    care_performed = fields.Text(
        string='Cuidados Realizados',
        help='Curaciones, higiene, cambio de posición, etc.',
    )
    observations = fields.Text(
        string='Observaciones',
    )

    # ── Campos de signos vitales que se sincronizan ──
    VITAL_SIGN_FIELDS = [
        'systolic_bp', 'diastolic_bp', 'heart_rate',
        'respiratory_rate', 'temperature', 'oxygen_saturation',
        'glycemia', 'pain_scale',
    ]

    def _has_vital_data(self):
        """Retorna True si al menos un campo de signos vitales tiene valor."""
        return any(self[f] for f in self.VITAL_SIGN_FIELDS)

    def _prepare_vital_signs_vals(self):
        """Prepara los valores para crear/actualizar medical.vital.signs."""
        self.ensure_one()
        episode = self.sheet_id.episode_id
        vals = {
            'episode_id': episode.id,
            'date': self.datetime,
            'author_id': self.nurse_id.id,
            'systolic_bp': self.systolic_bp,
            'diastolic_bp': self.diastolic_bp,
            'heart_rate': self.heart_rate,
            'respiratory_rate': self.respiratory_rate,
            'temperature': self.temperature,
            'oxygen_saturation': self.oxygen_saturation,
            'glycemia': self.glycemia,
            'pain_scale': self.pain_scale,
        }
        return vals

    def _sync_vital_signs(self):
        """Crea o actualiza el registro de signos vitales vinculado."""
        VitalSigns = self.env['medical.vital.signs']
        for rec in self:
            if rec._has_vital_data():
                vals = rec._prepare_vital_signs_vals()
                if rec.vital_signs_id:
                    rec.vital_signs_id.write(vals)
                else:
                    vs = VitalSigns.create(vals)
                    rec.vital_signs_id = vs.id
            elif rec.vital_signs_id:
                # Si borraron todos los signos vitales, eliminar el vinculado
                rec.vital_signs_id.unlink()

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._sync_vital_signs()
        return records

    def write(self, vals):
        res = super().write(vals)
        # Solo sincronizar si se modificó algún campo de signos vitales
        if any(f in vals for f in self.VITAL_SIGN_FIELDS + ['datetime', 'nurse_id']):
            self._sync_vital_signs()
        return res
