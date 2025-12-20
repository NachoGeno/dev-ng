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
