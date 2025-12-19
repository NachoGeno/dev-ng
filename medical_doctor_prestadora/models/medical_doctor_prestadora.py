from odoo import models, fields


class MedicalDoctorPrestadora(models.Model):
    _name = 'medical.doctor.prestadora'
    _description = 'Relación Médico-Prestadora'
    _order = 'doctor_id, prestadora_id'

    doctor_id = fields.Many2one(
        'res.partner', 
        string='Médico', 
        required=True,
        domain=[('is_doctor', '=', True)],
        ondelete='cascade'
    )
    prestadora_id = fields.Many2one(
        'medical.prestadora', 
        string='Obra Social', 
        required=True,
        ondelete='cascade'
    )
    plus_type = fields.Selection([
        ('fixed', 'Monto Fijo'),
        ('percentage', 'Porcentaje')
    ], string='Tipo de Plus', default='fixed')
    plus_amount = fields.Float('Monto/Porcentaje')
    currency_id = fields.Many2one(
        'res.currency', 
        string='Moneda',
        default=lambda self: self.env.company.currency_id
    )
    active = fields.Boolean('Activo', default=True)
    date_from = fields.Date('Vigencia Desde')
    date_to = fields.Date('Vigencia Hasta')

    _sql_constraints = [
        ('unique_doctor_prestadora', 
         'unique(doctor_id, prestadora_id)', 
         'Ya existe una relación para este médico y prestadora.')
    ]
