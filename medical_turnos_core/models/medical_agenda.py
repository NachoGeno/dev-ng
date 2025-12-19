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
    location_id = fields.Many2one('medical.office', string='Consultorio')
    active = fields.Boolean('Activo', default=True)
    date_from = fields.Date('Válido Desde')
    date_to = fields.Date('Válido Hasta')

    @api.constrains('time_from', 'time_to')
    def _check_times(self):
        for record in self:
            if record.time_to <= record.time_from:
                raise ValidationError('La hora de fin debe ser mayor a la hora de inicio.')
