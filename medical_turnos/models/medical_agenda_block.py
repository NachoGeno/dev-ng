from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MedicalAgendaBlock(models.Model):
    _name = 'medical.agenda.block'
    _description = 'Bloqueo de Agenda'
    _order = 'date_from desc'

    name = fields.Char('Motivo', required=True)
    block_target = fields.Selection([
        ('doctor', 'Médico / Responsable'),
        ('modality', 'Modalidad / Equipo'),
    ], string='Bloquear', default='doctor', required=True)
    doctor_id = fields.Many2one(
        'res.partner', 
        string='Médico', 
        domain=[('is_doctor', '=', True)]
    )
    modality_id = fields.Many2one(
        'medical.modality',
        string='Modalidad / Equipo',
        help='Equipo o modalidad a bloquear (ej: mantenimiento de tomógrafo)'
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

    @api.constrains('block_target', 'doctor_id', 'modality_id')
    def _check_block_target_fields(self):
        for record in self:
            if record.block_target == 'doctor' and not record.doctor_id:
                raise ValidationError('Los bloqueos de médico requieren seleccionar un médico.')
            if record.block_target == 'modality' and not record.modality_id:
                raise ValidationError('Los bloqueos de modalidad requieren seleccionar un equipo.')
