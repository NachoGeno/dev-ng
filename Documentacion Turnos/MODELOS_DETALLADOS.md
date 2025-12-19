# MODELOS DETALLADOS
## Sistema de Gestión de Turnos Médicos

---

## 1. EXTENSIÓN DE res.partner

### 1.1 Campos para Médicos (is_doctor=True)

```python
# medical_appointment/models/res_partner.py

from odoo import models, fields, api

class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # ========== CAMPOS MÉDICOS ==========
    
    doctor_specialty = fields.Char(
        string='Especialidad Médica',
        help='Especialidad del médico'
    )
    
    doctor_license_number = fields.Char(
        string='Matrícula Profesional',
        help='Número de matrícula profesional'
    )
    
    doctor_phone = fields.Char(
        string='Teléfono Profesional',
        help='Teléfono de contacto profesional'
    )
    
    doctor_email = fields.Char(
        string='Email Profesional',
        help='Email de contacto profesional'
    )
    
    doctor_prestadora_rel_ids = fields.One2many(
        comodel_name='medical.doctor.prestadora',
        inverse_name='doctor_id',
        string='Relación Obras Sociales'
    )
    
    # Campos computados
    doctor_appointment_count = fields.Integer(
        string='Cantidad de Turnos',
        compute='_compute_doctor_appointment_count'
    )
    
    doctor_agenda_ids = fields.One2many(
        comodel_name='medical.agenda',
        inverse_name='doctor_id',
        string='Agendas'
    )
    
    doctor_agenda_block_ids = fields.One2many(
        comodel_name='medical.agenda.block',
        inverse_name='doctor_id',
        string='Bloques de Agenda'
    )
    
    @api.depends('is_doctor')
    def _compute_doctor_appointment_count(self):
        for partner in self:
            if partner.is_doctor:
                partner.doctor_appointment_count = self.env['medical.appointment'].search_count([
                    ('doctor_id', '=', partner.id)
                ])
            else:
                partner.doctor_appointment_count = 0
    
    # ========== CAMPOS PACIENTE ==========
    
    patient_dni = fields.Char(
        string='DNI',
        help='Documento Nacional de Identidad'
    )
    
    patient_birth_date = fields.Date(
        string='Fecha de Nacimiento'
    )
    
    patient_age = fields.Integer(
        string='Edad',
        compute='_compute_patient_age'
    )
    
    patient_phone = fields.Char(
        string='Teléfono de Contacto',
        help='Teléfono principal de contacto'
    )
    
    patient_email = fields.Char(
        string='Email de Contacto',
        help='Email principal de contacto'
    )
    
    patient_prestadora_id = fields.Many2one(
        comodel_name='medical.prestadora',
        string='Obra Social/Prepaga',
        help='Obra social o prepaga del paciente'
    )
    
    patient_prestadora_plan = fields.Char(
        string='Plan',
        help='Plan de la obra social'
    )
    
    patient_prestadora_number = fields.Char(
        string='Número de Afiliado',
        help='Número de afiliado en la obra social'
    )
    
    patient_emergency_contact = fields.Char(
        string='Contacto de Emergencia',
        help='Nombre del contacto de emergencia'
    )
    
    patient_emergency_phone = fields.Char(
        string='Teléfono de Emergencia',
        help='Teléfono del contacto de emergencia'
    )
    
    patient_blood_type = fields.Selection(
        selection=[
            ('a+', 'A+'),
            ('a-', 'A-'),
            ('b+', 'B+'),
            ('b-', 'B-'),
            ('ab+', 'AB+'),
            ('ab-', 'AB-'),
            ('o+', 'O+'),
            ('o-', 'O-')
        ],
        string='Grupo Sanguíneo'
    )
    
    patient_allergies = fields.Text(
        string='Alergias',
        help='Alergias conocidas del paciente'
    )
    
    patient_medical_notes = fields.Text(
        string='Observaciones Médicas',
        help='Notas médicas importantes'
    )
    
    # Campos computados
    patient_appointment_count = fields.Integer(
        string='Cantidad de Turnos',
        compute='_compute_patient_appointment_count'
    )
    
    @api.depends('patient_birth_date')
    def _compute_patient_age(self):
        from datetime import date
        for partner in self:
            if partner.patient_birth_date:
                today = date.today()
                partner.patient_age = today.year - partner.patient_birth_date.year - (
                    (today.month, today.day) < (partner.patient_birth_date.month, partner.patient_birth_date.day)
                )
            else:
                partner.patient_age = 0
    
    @api.depends('is_patient')
    def _compute_patient_appointment_count(self):
        for partner in self:
            if partner.is_patient:
                partner.patient_appointment_count = self.env['medical.appointment'].search_count([
                    ('patient_id', '=', partner.id)
                ])
            else:
                partner.patient_appointment_count = 0
    
    # ========== CONSTRAINTS ==========
    
    _sql_constraints = [
        ('patient_dni_unique', 'unique(patient_dni)', 
         'Ya existe un paciente con este DNI.')
    ]
    
    @api.constrains('patient_dni')
    def _check_patient_dni(self):
        for partner in self:
            if partner.is_patient and partner.patient_dni:
                # Validar formato DNI (solo números, 7-8 dígitos)
                if not partner.patient_dni.isdigit() or len(partner.patient_dni) not in [7, 8]:
                    raise ValidationError('El DNI debe contener solo números (7 u 8 dígitos).')
    
    @api.constrains('patient_email')
    def _check_patient_email(self):
        import re
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        for partner in self:
            if partner.is_patient and partner.patient_email:
                if not re.match(email_regex, partner.patient_email):
                    raise ValidationError('El formato del email no es válido.')
```

---

## 2. medical.prestadora

```python
# medical_prestadora/models/medical_prestadora.py

from odoo import models, fields, api
from odoo.exceptions import ValidationError

class MedicalPrestadora(models.Model):
    _name = 'medical.prestadora'
    _description = 'Obra Social / Prepaga'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'
    
    # ========== CAMPOS BÁSICOS ==========
    
    name = fields.Char(
        string='Nombre',
        required=True,
        tracking=True,
        index=True
    )
    
    code = fields.Char(
        string='Código',
        tracking=True,
        index=True,
        help='Código identificador de la prestadora'
    )
    
    active = fields.Boolean(
        string='Activo',
        default=True,
        tracking=True
    )
    
    # ========== INFORMACIÓN DE CONTACTO ==========
    
    phone = fields.Char(
        string='Teléfono'
    )
    
    email = fields.Char(
        string='Email'
    )
    
    website = fields.Char(
        string='Sitio Web'
    )
    
    # ========== DIRECCIÓN ==========
    
    street = fields.Char(
        string='Calle'
    )
    
    street2 = fields.Char(
        string='Calle 2'
    )
    
    city = fields.Char(
        string='Ciudad'
    )
    
    state_id = fields.Many2one(
        comodel_name='res.country.state',
        string='Provincia'
    )
    
    zip = fields.Char(
        string='Código Postal'
    )
    
    country_id = fields.Many2one(
        comodel_name='res.country',
        string='País',
        default=lambda self: self.env.ref('base.ar').id
    )
    
    # ========== RELACIONES ==========
    
    doctor_prestadora_rel_ids = fields.One2many(
        comodel_name='medical.doctor.prestadora',
        inverse_name='prestadora_id',
        string='Relaciones Médico–Prestadora'
    )
    
    patient_ids = fields.One2many(
        comodel_name='res.partner',
        inverse_name='patient_prestadora_id',
        string='Pacientes',
        domain=[('is_patient', '=', True)]
    )
    
    # ========== CAMPOS COMPUTADOS ==========
    
    doctor_count = fields.Integer(
        string='Cantidad de Médicos',
        compute='_compute_doctor_count',
        store=True
    )
    
    patient_count = fields.Integer(
        string='Cantidad de Pacientes',
        compute='_compute_counts',
        store=True
    )
    
    appointment_count = fields.Integer(
        string='Cantidad de Turnos',
        compute='_compute_appointment_count'
    )
    
    @api.depends('doctor_prestadora_rel_ids')
    def _compute_doctor_count(self):
        for record in self:
            record.doctor_count = len(record.doctor_prestadora_rel_ids)

    @api.depends('patient_ids')
    def _compute_counts(self):
        for record in self:
            record.patient_count = len(record.patient_ids)
    
    def _compute_appointment_count(self):
        for record in self:
            record.appointment_count = self.env['medical.appointment'].search_count([
                ('prestadora_id', '=', record.id)
            ])
    
    # ========== NOTAS ==========
    
    notes = fields.Text(
        string='Notas'
    )
    
    # ========== CONSTRAINTS ==========
    
    _sql_constraints = [
        ('code_unique', 'unique(code)', 
         'Ya existe una prestadora con este código.')
    ]
    
    # ========== ACCIONES ==========
    
    def action_view_doctors(self):
        """Ver médicos de la prestadora"""
        doctor_ids = self.doctor_prestadora_rel_ids.mapped('doctor_id').ids
        return {
            'name': 'Médicos',
            'type': 'ir.actions.act_window',
            'res_model': 'res.partner',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', doctor_ids)],
            'context': {'default_is_doctor': True}
        }
---

## 2.1 medical.doctor.prestadora

```python
# medical_doctor_prestadora/models/medical_doctor_prestadora.py

from odoo import models, fields

class MedicalDoctorPrestadora(models.Model):
    _name = 'medical.doctor.prestadora'
    _description = 'Relación Médico–Prestadora y Condiciones Económicas'
    _order = 'doctor_id, prestadora_id'

    doctor_id = fields.Many2one(
        comodel_name='res.partner',
        string='Médico',
        required=True,
        domain=[('is_doctor', '=', True)]
    )
    prestadora_id = fields.Many2one(
        comodel_name='medical.prestadora',
        string='Obra Social/Prepaga',
        required=True
    )
    plus_type = fields.Selection(
        selection=[('fixed', 'Monto Fijo'), ('percentage', 'Porcentaje')],
        string='Tipo de Plus',
        required=True
    )
    plus_amount = fields.Float(
        string='Monto/Porcentaje',
        required=True,
        help='Monto fijo o porcentaje de plus a cobrar'
    )
    currency_id = fields.Many2one(
        comodel_name='res.currency',
        string='Moneda',
        required=True
    )
    active = fields.Boolean(
        string='Activo',
        default=True
    )
    date_from = fields.Date(
        string='Vigencia Desde'
    )
    date_to = fields.Date(
        string='Vigencia Hasta'
    )
```

Este modelo representa la relación entre cada médico y cada prestadora (obra social/prepaga), incluyendo las condiciones económicas pactadas (plus). Es el único lugar donde se almacena la información de plus: tipo (monto fijo o porcentaje), monto, moneda, vigencia y estado. Toda lógica de plus debe consultar exclusivamente este modelo para obtener la información vigente.
    
    def action_view_patients(self):
        """Ver pacientes de la prestadora"""
        return {
            'name': 'Pacientes',
            'type': 'ir.actions.act_window',
            'res_model': 'res.partner',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', self.patient_ids.ids)],
            'context': {'default_is_patient': True}
        }
    
    def action_view_appointments(self):
        """Ver turnos de la prestadora"""
        return {
            'name': 'Turnos',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.appointment',
            'view_mode': 'tree,form,calendar',
            'domain': [('prestadora_id', '=', self.id)]
        }
```

---

## 3. medical.appointment

```python
# medical_appointment/models/medical_appointment.py

from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, time, timedelta

class MedicalAppointment(models.Model):
    _name = 'medical.appointment'
    _description = 'Turno Médico'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'appointment_date desc, appointment_time desc'
    _rec_name = 'name'
    
    # ========== IDENTIFICACIÓN ==========
    
    name = fields.Char(
        string='Número de Turno',
        required=True,
        copy=False,
        readonly=True,
        default='Nuevo',
        index=True
    )
    
    # ========== FECHA Y HORA ==========
    
    appointment_date = fields.Date(
        string='Fecha del Turno',
        required=True,
        tracking=True,
        index=True
    )
    
    appointment_time = fields.Float(
        string='Hora del Turno',
        required=True,
        tracking=True,
        help='Hora en formato 24hs (ej: 14.5 = 14:30)'
    )
    
    appointment_datetime = fields.Datetime(
        string='Fecha y Hora',
        compute='_compute_appointment_datetime',
        store=True,
        index=True
    )
    
    duration = fields.Float(
        string='Duración (minutos)',
        default=30.0,
        required=True
    )
    
    appointment_end_time = fields.Float(
        string='Hora de Fin',
        compute='_compute_appointment_end_time',
        store=True
    )
    
    # ========== PARTICIPANTES ==========
    
    doctor_id = fields.Many2one(
        comodel_name='res.partner',
        string='Médico',
        required=True,
        domain=[('is_doctor', '=', True)],
        tracking=True,
        index=True
    )
    
    doctor_specialty = fields.Char(
        string='Especialidad',
        related='doctor_id.doctor_specialty',
        readonly=True
    )
    
    patient_id = fields.Many2one(
        comodel_name='res.partner',
        string='Paciente',
        domain=[('is_patient', '=', True)],
        tracking=True,
        index=True
    )
    
    # ========== DATOS DEL PACIENTE (para reservas web) ==========
    
    patient_name = fields.Char(
        string='Nombre del Paciente',
        help='Usado cuando se reserva desde web público'
    )
    
    patient_dni = fields.Char(
        string='DNI',
        help='DNI del paciente'
    )
    
    patient_email = fields.Char(
        string='Email',
        help='Email del paciente'
    )
    
    patient_phone = fields.Char(
        string='Teléfono',
        help='Teléfono del paciente'
    )
    
    # ========== OBRA SOCIAL ==========
    
    prestadora_id = fields.Many2one(
        comodel_name='medical.prestadora',
        string='Obra Social/Prepaga',
        tracking=True
    )
    
    prestadora_plan = fields.Char(
        string='Plan'
    )
    
    prestadora_number = fields.Char(
        string='Número de Afiliado'
    )
    
    # ========== ESTADO DEL TURNO ==========
    
    state = fields.Selection(
        selection=[
            ('draft', 'Borrador'),
            ('reserved', 'Reservado'),
            ('confirmed', 'Confirmado'),
            ('done', 'Finalizado'),
            ('no_show', 'No Asistió'),
            ('canceled', 'Cancelado')
        ],
        string='Estado',
        default='draft',
        required=True,
        tracking=True,
        index=True
    )
    
    # ========== CONFIRMACIÓN ==========
    
    requires_confirmation = fields.Boolean(
        string='Requiere Confirmación',
        default=True,
        help='Si está marcado, el paciente debe confirmar el turno'
    )
    
    confirmation_date = fields.Datetime(
        string='Fecha de Confirmación',
        readonly=True,
        tracking=True
    )
    
    confirmed_by = fields.Many2one(
        comodel_name='res.users',
        string='Confirmado Por',
        readonly=True
    )
    
    confirmation_token = fields.Char(
        string='Token de Confirmación',
        copy=False,
        help='Token único para confirmación web'
    )
    
    # ========== RECORDATORIOS ==========
    
    reminder_sent = fields.Boolean(
        string='Recordatorio Enviado',
        default=False,
        readonly=True
    )
    
    reminder_sent_date = fields.Datetime(
        string='Fecha Envío Recordatorio',
        readonly=True
    )
    
    reminder_days_before = fields.Integer(
        string='Días de Anticipación',
        default=2,
        help='Días antes del turno para enviar recordatorio'
    )
    
    # ========== ORIGEN DE LA RESERVA ==========
    
    booking_source = fields.Selection(
        selection=[
            ('backend', 'Backend'),
            ('portal', 'Portal'),
            ('web', 'Web Pública'),
            ('api', 'API')
        ],
        string='Origen',
        default='backend',
        required=True,
        tracking=True
    )
    
    # ========== NOTAS ==========
    
    notes = fields.Text(
        string='Observaciones'
    )
    
    cancellation_reason = fields.Text(
        string='Motivo de Cancelación'
    )
    
    # ========== AUDITORÍA ==========
    
    created_by_user_id = fields.Many2one(
        comodel_name='res.users',
        string='Creado Por',
        default=lambda self: self.env.user,
        readonly=True
    )
    
    # ========== CONSTRAINTS ==========
    
    _sql_constraints = [
        ('unique_appointment',
         'unique(doctor_id, appointment_date, appointment_time)',
         'Ya existe un turno para este médico en esta fecha y hora.')
    ]
    
    # ========== COMPUTED FIELDS ==========
    
    @api.depends('appointment_date', 'appointment_time')
    def _compute_appointment_datetime(self):
        for record in self:
            if record.appointment_date and record.appointment_time is not False:
                hours = int(record.appointment_time)
                minutes = int((record.appointment_time % 1) * 60)
                record.appointment_datetime = datetime.combine(
                    record.appointment_date,
                    time(hour=hours, minute=minutes)
                )
            else:
                record.appointment_datetime = False
    
    @api.depends('appointment_time', 'duration')
    def _compute_appointment_end_time(self):
        for record in self:
            if record.appointment_time is not False and record.duration:
                end_time = record.appointment_time + (record.duration / 60.0)
                record.appointment_end_time = end_time
            else:
                record.appointment_end_time = False
    
    # ========== CRUD METHODS ==========
    
    @api.model
    def create(self, vals):
        if vals.get('name', 'Nuevo') == 'Nuevo':
            vals['name'] = self.env['ir.sequence'].next_by_code('medical.appointment') or 'Nuevo'
        
        # Generar token de confirmación
        if not vals.get('confirmation_token'):
            import uuid
            vals['confirmation_token'] = str(uuid.uuid4())
        
        return super().create(vals)
    
    # ========== VALIDACIONES ==========
    
    @api.constrains('appointment_date', 'appointment_time', 'doctor_id')
    def _check_availability(self):
        """Verificar que el médico tenga agenda disponible"""
        for record in self:
            if record.state not in ['canceled']:
                # Verificar que no haya bloques de agenda
                day_of_week = str(record.appointment_date.weekday())
                blocks = self.env['medical.agenda.block'].search([
                    ('doctor_id', '=', record.doctor_id.id),
                    ('state', '=', 'confirmed'),
                    ('date_from', '<=', record.appointment_date),
                    ('date_to', '>=', record.appointment_date)
                ])
                
                for block in blocks:
                    if block.all_day:
                        raise ValidationError(
                            f'El médico tiene un bloqueo de agenda el {record.appointment_date.strftime("%d/%m/%Y")}: {block.name}'
                        )
                    elif block.time_from <= record.appointment_time < block.time_to:
                        raise ValidationError(
                            f'El médico tiene un bloqueo de agenda en este horario: {block.name}'
                        )
    
    @api.constrains('appointment_date')
    def _check_past_date(self):
        """No permitir turnos en fechas pasadas"""
        for record in self:
            if record.appointment_date and record.appointment_date < fields.Date.today():
                if record.state == 'draft' or (record.state == 'reserved' and not record.id):
                    raise ValidationError('No se pueden crear turnos en fechas pasadas.')
    
    # ========== ACCIONES DE ESTADO ==========
    
    def action_reserve(self):
        """Reservar turno"""
        self.ensure_one()
        self.write({'state': 'reserved'})
        self._send_reservation_notification()
        return True
    
    def action_confirm(self):
        """Confirmar turno"""
        self.ensure_one()
        self.write({
            'state': 'confirmed',
            'confirmation_date': fields.Datetime.now(),
            'confirmed_by': self.env.user.id
        })
        self._send_confirmation_notification()
        return True
    
    def action_done(self):
        """Finalizar turno (llamado desde medical.reception.event)"""
        self.ensure_one()
        self.write({'state': 'done'})
        return True
    
    def action_no_show(self):
        """Marcar como no asistió"""
        self.ensure_one()
        if self.state not in ['confirmed', 'reserved']:
            raise UserError('Solo se puede marcar no asistió en turnos confirmados o reservados.')
        self.write({'state': 'no_show'})
        return True
    
    def action_cancel(self):
        """Cancelar turno"""
        self.ensure_one()
        if self.state == 'done':
            raise UserError('No se puede cancelar un turno finalizado.')
        
        return {
            'name': 'Cancelar Turno',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.appointment.cancel.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_appointment_id': self.id,
                'default_cancellation_reason': ''
            }
        }
    
    # ========== NOTIFICACIONES ==========
    
    def _send_reservation_notification(self):
        """Enviar notificación de reserva"""
        template = self.env.ref('medical_appointment.email_template_appointment_reserved', raise_if_not_found=False)
        if template:
            template.send_mail(self.id, force_send=True)
    
    def _send_confirmation_notification(self):
        """Enviar notificación de confirmación"""
        template = self.env.ref('medical_appointment.email_template_appointment_confirmed', raise_if_not_found=False)
        if template:
            template.send_mail(self.id, force_send=True)
    
    def _send_reminder_notification(self):
        """Enviar recordatorio"""
        template = self.env.ref('medical_appointment.email_template_appointment_reminder', raise_if_not_found=False)
        if template:
            template.send_mail(self.id, force_send=True)
            self.write({
                'reminder_sent': True,
                'reminder_sent_date': fields.Datetime.now()
            })
    
    # ========== CRON JOBS ==========
    
    @api.model
    def _cron_send_reminders(self):
        """Enviar recordatorios de turnos"""
        today = fields.Date.today()
        appointments = self.search([
            ('state', 'in', ['reserved', 'confirmed']),
            ('reminder_sent', '=', False),
            ('requires_confirmation', '=', True)
        ])
        
        for appointment in appointments:
            days_until = (appointment.appointment_date - today).days
            if days_until == appointment.reminder_days_before:
                appointment._send_reminder_notification()
    
    @api.model
    def _cron_cancel_unconfirmed(self):
        """Cancelar turnos no confirmados"""
        today = fields.Date.today()
        appointments = self.search([
            ('state', '=', 'reserved'),
            ('requires_confirmation', '=', True),
            ('reminder_sent', '=', True),
            ('appointment_date', '<', today)
        ])
        
        for appointment in appointments:
            appointment.write({
                'state': 'canceled',
                'cancellation_reason': 'Turno cancelado automáticamente por falta de confirmación.'
            })
```

---

## 4. medical.reception.event

El modelo `medical.reception.event` representa la gestión operacional de la llegada y atención de los pacientes en la recepción de la institución. Se encarga de registrar los eventos de llegada, inicio de atención, finalización y ausencias, y es el único responsable de controlar estos estados operativos.

**IMPORTANTE**: Los estados operativos (waiting, in_attention) viven EXCLUSIVAMENTE en este modelo, NO en medical.appointment.

```python
# medical_reception/models/medical_reception_event.py

from odoo import models, fields, api
from odoo.exceptions import UserError

class MedicalReceptionEvent(models.Model):
    _name = 'medical.reception.event'
    _description = 'Evento de Recepción'
    _order = 'arrival_time desc'

    appointment_id = fields.Many2one(
        'medical.appointment', 
        string='Turno', 
        required=True,
        ondelete='cascade'
    )
    
    # Campos relacionados para facilitar vistas
    doctor_id = fields.Many2one(related='appointment_id.doctor_id', store=True)
    patient_id = fields.Many2one(related='appointment_id.patient_id', store=True)
    appointment_date = fields.Date(related='appointment_id.appointment_date', store=True)
    
    # Estados operativos de recepción
    state = fields.Selection([
        ('waiting', 'En Espera'),
        ('in_attention', 'En Atención'),
        ('done', 'Finalizado'),
        ('no_show', 'No Asistió')
    ], string='Estado', default='waiting', required=True)
    
    # Tiempos para métricas
    arrival_time = fields.Datetime('Hora de Llegada', default=fields.Datetime.now)
    start_attention_time = fields.Datetime('Inicio Atención')
    end_time = fields.Datetime('Fin Atención')
    
    notes = fields.Text('Observaciones')

    def action_start_attention(self):
        """Iniciar atención del paciente"""
        self.ensure_one()
        if self.state != 'waiting':
            raise UserError('Solo se puede iniciar atención desde estado En Espera.')
        self.write({
            'state': 'in_attention',
            'start_attention_time': fields.Datetime.now()
        })

    def action_done(self):
        """Finalizar atención"""
        self.ensure_one()
        if self.state != 'in_attention':
            raise UserError('Solo se puede finalizar desde estado En Atención.')
        self.write({
            'state': 'done',
            'end_time': fields.Datetime.now()
        })
        # Actualizar el turno asociado
        self.appointment_id.action_done()

    def action_no_show(self):
        """Marcar como no asistió"""
        self.ensure_one()
        if self.state != 'waiting':
            raise UserError('Solo se puede marcar ausencia desde estado En Espera.')
        self.write({'state': 'no_show'})
        self.appointment_id.action_no_show()
```

---

## 5. medical.agenda

Modelo para definir la disponibilidad semanal de cada médico.

```python
# medical_core/models/medical_agenda.py

from odoo import models, fields, api
from odoo.exceptions import ValidationError

class MedicalAgenda(models.Model):
    _name = 'medical.agenda'
    _description = 'Agenda Médica'
    _order = 'doctor_id, day_of_week, time_from'

    doctor_id = fields.Many2one(
        'res.partner', 
        string='Médico', 
        required=True,
        domain=[('is_doctor', '=', True)]
    )
    day_of_week = fields.Selection([
        ('0', 'Lunes'),
        ('1', 'Martes'),
        ('2', 'Miércoles'),
        ('3', 'Jueves'),
        ('4', 'Viernes'),
        ('5', 'Sábado'),
        ('6', 'Domingo')
    ], string='Día', required=True)
    time_from = fields.Float('Hora Desde', required=True)
    time_to = fields.Float('Hora Hasta', required=True)
    slot_duration = fields.Integer('Duración Turno (min)', default=30)
    location_id = fields.Many2one('medical.location', string='Consultorio')
    active = fields.Boolean('Activo', default=True)
    date_from = fields.Date('Válido Desde')
    date_to = fields.Date('Válido Hasta')

    @api.constrains('time_from', 'time_to')
    def _check_times(self):
        for record in self:
            if record.time_to <= record.time_from:
                raise ValidationError('La hora de fin debe ser mayor a la hora de inicio.')
```

---

## 6. medical.agenda.block

Modelo para bloqueos de agenda (vacaciones, licencias, etc.).

```python
# medical_core/models/medical_agenda_block.py

from odoo import models, fields, api
from odoo.exceptions import ValidationError

class MedicalAgendaBlock(models.Model):
    _name = 'medical.agenda.block'
    _description = 'Bloqueo de Agenda'
    _order = 'date_from desc'

    name = fields.Char('Motivo', required=True)
    doctor_id = fields.Many2one(
        'res.partner', 
        string='Médico', 
        required=True,
        domain=[('is_doctor', '=', True)]
    )
    date_from = fields.Date('Fecha Desde', required=True)
    date_to = fields.Date('Fecha Hasta', required=True)
    all_day = fields.Boolean('Todo el Día', default=True)
    time_from = fields.Float('Hora Desde')
    time_to = fields.Float('Hora Hasta')
    block_type = fields.Selection([
        ('vacation', 'Vacaciones'),
        ('license', 'Licencia'),
        ('conference', 'Congreso'),
        ('personal', 'Personal'),
        ('other', 'Otro')
    ], string='Tipo', default='vacation')
    state = fields.Selection([
        ('draft', 'Borrador'),
        ('confirmed', 'Confirmado'),
        ('canceled', 'Cancelado')
    ], string='Estado', default='draft')
    notes = fields.Text('Observaciones')

    @api.constrains('date_from', 'date_to')
    def _check_dates(self):
        for record in self:
            if record.date_to < record.date_from:
                raise ValidationError('La fecha de fin debe ser mayor o igual a la de inicio.')
```

---

**Documento creado por:** Cascade AI  
**Última actualización:** Diciembre 2024
