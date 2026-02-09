from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MedicalAgenda(models.Model):
    _name = 'medical.agenda'
    _description = 'Agenda Médica'
    _order = 'doctor_id, time_from'

    agenda_type = fields.Selection([
        ('consultation', 'Consulta Médica'),
        ('imaging', 'Diagnóstico por Imágenes'),
        ('other', 'Otro Servicio'),
    ], string='Tipo de Agenda', default='consultation', required=True,
       help='Tipo de servicio que se agenda')

    doctor_id = fields.Many2one(
        'res.partner', 
        string='Médico / Responsable', 
        domain=[('is_doctor', '=', True)],
        help='Médico o profesional responsable de la agenda'
    )
    specialty_id = fields.Many2one(
        'medical.specialty',
        string='Especialidad',
        help='Especialidad atendida en esta agenda'
    )
    modality_id = fields.Many2one(
        'medical.modality',
        string='Modalidad / Equipo',
        domain=[('available_for_appointments', '=', True)],
        help='Equipo o modalidad médica (para agendas de imágenes)'
    )
    
    # Días de la semana (checkboxes)
    monday = fields.Boolean('Lunes', default=False)
    tuesday = fields.Boolean('Martes', default=False)
    wednesday = fields.Boolean('Miércoles', default=False)
    thursday = fields.Boolean('Jueves', default=False)
    friday = fields.Boolean('Viernes', default=False)
    saturday = fields.Boolean('Sábado', default=False)
    sunday = fields.Boolean('Domingo', default=False)
    
    time_from = fields.Float('Hora Desde', required=True)
    time_to = fields.Float('Hora Hasta', required=True)
    slot_duration = fields.Integer('Duración Turno (min)', default=30, required=True)
    location_id = fields.Many2one('medical.office', string='Consultorio')
    active = fields.Boolean('Activo', default=True)
    date_from = fields.Date('Válido Desde', required=True, default=fields.Date.today, help='Fecha desde la cual esta agenda es válida.')
    date_to = fields.Date('Válido Hasta', help='Fecha hasta la cual esta agenda es válida. Dejar vacío para agenda sin fecha de fin.')
    
    # Campo computado para mostrar días seleccionados
    days_display = fields.Char('Días', compute='_compute_days_display', store=False)

    @api.depends('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
    def _compute_days_display(self):
        for record in self:
            days = []
            if record.monday: days.append('Lun')
            if record.tuesday: days.append('Mar')
            if record.wednesday: days.append('Mié')
            if record.thursday: days.append('Jue')
            if record.friday: days.append('Vie')
            if record.saturday: days.append('Sáb')
            if record.sunday: days.append('Dom')
            record.days_display = ', '.join(days) if days else 'Sin días'

    @api.onchange('doctor_id')
    def _onchange_doctor_id(self):
        """Auto-fill specialty from doctor's specialties"""
        if self.doctor_id and self.doctor_id.specialty_ids:
            if not self.specialty_id or self.specialty_id not in self.doctor_id.specialty_ids:
                self.specialty_id = self.doctor_id.specialty_ids[0]
        elif not self.doctor_id:
            self.specialty_id = False

    @api.onchange('agenda_type')
    def _onchange_agenda_type(self):
        """Clear irrelevant fields when switching agenda type"""
        if self.agenda_type == 'consultation':
            self.modality_id = False
        elif self.agenda_type == 'imaging':
            self.specialty_id = False

    @api.onchange('modality_id')
    def _onchange_modality_id(self):
        """Auto-fill location from modality's location"""
        if self.modality_id and self.modality_id.location_id:
            self.location_id = self.modality_id.location_id

    @api.constrains('agenda_type', 'doctor_id', 'modality_id')
    def _check_agenda_type_fields(self):
        for record in self:
            if record.agenda_type == 'consultation' and not record.doctor_id:
                raise ValidationError('Las agendas de consulta médica requieren un médico.')
            if record.agenda_type == 'imaging' and not record.modality_id:
                raise ValidationError('Las agendas de imágenes requieren una modalidad/equipo.')

    @api.constrains('time_from', 'time_to')
    def _check_times(self):
        for record in self:
            if record.time_to <= record.time_from:
                raise ValidationError('La hora de fin debe ser mayor a la hora de inicio.')
    
    @api.constrains('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
    def _check_at_least_one_day(self):
        for record in self:
            if not any([record.monday, record.tuesday, record.wednesday, record.thursday, 
                       record.friday, record.saturday, record.sunday]):
                raise ValidationError('Debe seleccionar al menos un día de la semana.')
    
    @api.constrains('slot_duration')
    def _check_slot_duration(self):
        for record in self:
            if record.slot_duration <= 0:
                raise ValidationError('La duración del turno debe ser mayor a 0.')
    
    def get_selected_days(self):
        """Retorna lista de días seleccionados en formato (número, nombre)"""
        self.ensure_one()
        days = []
        if self.monday: days.append(('0', 'Lunes'))
        if self.tuesday: days.append(('1', 'Martes'))
        if self.wednesday: days.append(('2', 'Miércoles'))
        if self.thursday: days.append(('3', 'Jueves'))
        if self.friday: days.append(('4', 'Viernes'))
        if self.saturday: days.append(('5', 'Sábado'))
        if self.sunday: days.append(('6', 'Domingo'))
        return days
