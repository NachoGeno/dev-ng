from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MedicalAgenda(models.Model):
    _name = 'medical.agenda'
    _description = 'Agenda Médica'
    _order = 'doctor_id, time_from'

    doctor_id = fields.Many2one(
        'res.partner', 
        string='Médico', 
        required=True,
        domain=[('is_doctor', '=', True)]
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
    date_from = fields.Date('Válido Desde', help='Fecha desde la cual esta agenda es válida. Si no se especifica, es válida desde hoy.')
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
    
    def action_generate_appointments(self):
        """Abre wizard para generar turnos desde esta agenda"""
        self.ensure_one()
        return {
            'name': 'Generar Turnos',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.agenda.generate.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_agenda_id': self.id,
            }
        }
