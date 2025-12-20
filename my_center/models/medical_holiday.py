# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MedicalHoliday(models.Model):
    _name = 'medical.holiday'
    _description = 'Feriados y Días No Laborables'
    _order = 'date desc'

    name = fields.Char('Nombre', required=True, help='Nombre del feriado (ej: Año Nuevo)')
    date = fields.Date('Fecha', required=True, index=True)
    country_id = fields.Many2one(
        'res.country',
        string='País',
        required=True,
        default=lambda self: self.env.ref('base.ar', raise_if_not_found=False),
        help='País al que aplica este feriado'
    )
    state_id = fields.Many2one(
        'res.country.state',
        string='Provincia/Estado',
        domain="[('country_id', '=', country_id)]",
        help='Opcional: Si el feriado es provincial/estatal'
    )
    holiday_type = fields.Selection([
        ('national', 'Nacional'),
        ('provincial', 'Provincial'),
        ('local', 'Local'),
        ('institutional', 'Institucional')
    ], string='Tipo', required=True, default='national')
    recurring = fields.Boolean(
        'Recurrente',
        default=False,
        help='Si está marcado, este feriado se repite cada año en la misma fecha'
    )
    active = fields.Boolean('Activo', default=True)
    notes = fields.Text('Observaciones')

    _sql_constraints = [
        ('unique_holiday_date_country', 
         'UNIQUE(date, country_id, state_id)', 
         'Ya existe un feriado para esta fecha, país y provincia.')
    ]

    @api.constrains('state_id', 'country_id')
    def _check_state_country(self):
        for record in self:
            if record.state_id and record.state_id.country_id != record.country_id:
                raise ValidationError('La provincia/estado debe pertenecer al país seleccionado.')

    def name_get(self):
        result = []
        for record in self:
            name = f"{record.name} ({record.date.strftime('%d/%m/%Y')})"
            result.append((record.id, name))
        return result

    @api.model
    def is_holiday(self, date, country_id=None, state_id=None):
        """
        Verifica si una fecha es feriado
        
        Args:
            date: Fecha a verificar
            country_id: ID del país (opcional, usa Argentina por defecto)
            state_id: ID de provincia/estado (opcional)
        
        Returns:
            Boolean: True si es feriado, False si no
        """
        if not country_id:
            country_id = self.env.ref('base.ar', raise_if_not_found=False).id
        
        domain = [
            ('date', '=', date),
            ('active', '=', True),
            '|',
            ('country_id', '=', country_id),
            ('country_id', '=', False)
        ]
        
        if state_id:
            domain.extend([
                '|',
                ('state_id', '=', state_id),
                ('state_id', '=', False)
            ])
        
        return bool(self.search(domain, limit=1))
