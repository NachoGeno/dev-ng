from odoo import models, fields, api
from odoo.exceptions import UserError


class MedicalReceptionEvent(models.Model):
    _name = 'medical.reception.event'
    _description = 'Evento de Recepción'
    _order = 'arrival_time desc'

    # Campos principales (primero paciente y médico para filtrar turno)
    patient_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        required=True,
        domain=[('is_patient', '=', True)],
        index=True
    )
    doctor_id = fields.Many2one(
        'res.partner',
        string='Médico',
        required=True,
        domain=[('is_doctor', '=', True)],
        index=True
    )
    appointment_id = fields.Many2one(
        'medical.appointment', 
        string='Turno', 
        required=True,
        ondelete='cascade',
        domain="[('patient_id', '=', patient_id), ('doctor_id', '=', doctor_id), ('state', 'in', ['confirmed', 'reserved'])]"
    )
    appointment_date = fields.Date(
        related='appointment_id.appointment_date', 
        store=True,
        string='Fecha'
    )
    appointment_time = fields.Float(
        related='appointment_id.appointment_time',
        string='Hora Turno'
    )
    
    state = fields.Selection([
        ('waiting', 'En Espera'),
        ('in_attention', 'En Atención'),
        ('done', 'Finalizado'),
        ('no_show', 'No Asistió')
    ], string='Estado', default='waiting', required=True, index=True)
    
    arrival_time = fields.Datetime(
        'Hora de Llegada', 
        default=fields.Datetime.now
    )
    start_attention_time = fields.Datetime('Inicio Atención')
    end_time = fields.Datetime('Fin Atención')
    
    wait_time = fields.Float(
        'Tiempo Espera (min)',
        compute='_compute_wait_time',
        store=True
    )
    attention_time = fields.Float(
        'Tiempo Atención (min)',
        compute='_compute_attention_time',
        store=True
    )
    
    notes = fields.Text('Observaciones')

    @api.depends('arrival_time', 'start_attention_time')
    def _compute_wait_time(self):
        for rec in self:
            if rec.arrival_time and rec.start_attention_time:
                delta = rec.start_attention_time - rec.arrival_time
                rec.wait_time = delta.total_seconds() / 60.0
            else:
                rec.wait_time = 0

    @api.depends('start_attention_time', 'end_time')
    def _compute_attention_time(self):
        for rec in self:
            if rec.start_attention_time and rec.end_time:
                delta = rec.end_time - rec.start_attention_time
                rec.attention_time = delta.total_seconds() / 60.0
            else:
                rec.attention_time = 0

    def action_start_attention(self):
        """Iniciar atención del paciente"""
        self.ensure_one()
        if self.state != 'waiting':
            raise UserError('Solo se puede iniciar atención desde estado En Espera.')
        self.write({
            'state': 'in_attention',
            'start_attention_time': fields.Datetime.now()
        })
        return True

    @api.onchange('patient_id', 'doctor_id')
    def _onchange_patient_doctor(self):
        """Limpiar turno cuando cambian paciente o médico"""
        if self.appointment_id:
            if (self.appointment_id.patient_id != self.patient_id or 
                self.appointment_id.doctor_id != self.doctor_id):
                self.appointment_id = False
    
    @api.onchange('appointment_id')
    def _onchange_appointment(self):
        """Sincronizar paciente y médico cuando se selecciona un turno"""
        if self.appointment_id:
            if not self.patient_id:
                self.patient_id = self.appointment_id.patient_id
            if not self.doctor_id:
                self.doctor_id = self.appointment_id.doctor_id
    
    def action_done(self):
        """Finalizar atención"""
        self.ensure_one()
        if self.state != 'in_attention':
            raise UserError('Solo se puede finalizar desde estado En Atención.')
        self.write({
            'state': 'done',
            'end_time': fields.Datetime.now()
        })
        if self.appointment_id:
            self.appointment_id.action_done()
        return True

    def action_no_show(self):
        """Marcar como no asistió"""
        self.ensure_one()
        if self.state != 'waiting':
            raise UserError('Solo se puede marcar ausencia desde estado En Espera.')
        self.write({'state': 'no_show'})
        if self.appointment_id:
            self.appointment_id.action_no_show()
        return True
