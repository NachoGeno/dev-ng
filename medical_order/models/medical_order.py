# -*- coding: utf-8 -*-
from datetime import timedelta
from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError


class MedicalOrder(models.Model):
    _name = 'medical.order'
    _description = 'Orden Médica'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_issued desc, name desc'

    name = fields.Char(
        string='Número',
        required=True,
        copy=False,
        readonly=True,
        default='Nuevo',
        tracking=True
    )
    
    # Paciente y prestadora
    patient_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        required=True,
        domain=[('is_patient', '=', True)],
        tracking=True
    )
    prestadora_id = fields.Many2one(
        'medical.prestadora',
        string='Obra Social',
        required=True,
        tracking=True
    )
    
    # Médico prescriptor (quien emite la orden)
    prescriber_id = fields.Many2one(
        'res.partner',
        string='Médico Prescriptor',
        domain=[('is_doctor', '=', True)],
        help='Médico que emitió la orden médica'
    )
    
    # Diagnóstico y tratamiento
    diagnosis = fields.Text(
        string='Diagnóstico',
        help='Diagnóstico o motivo de la orden'
    )
    treatment = fields.Char(
        string='Tratamiento/Práctica',
        required=True,
        tracking=True,
        help='Tipo de tratamiento o práctica indicada'
    )
    
    # Tipo de orden (para filtrar por área)
    order_type = fields.Selection([
        ('rehabilitation', 'Rehabilitación/Kinesiología'),
        ('laboratory', 'Laboratorio'),
        ('imaging', 'Imágenes'),
        ('other', 'Otro'),
    ], string='Tipo de Orden', default='other', required=True, tracking=True)
    
    # Fechas
    date_issued = fields.Date(
        string='Fecha de Emisión',
        required=True,
        default=fields.Date.today,
        tracking=True
    )
    date_expiry = fields.Date(
        string='Fecha de Vencimiento',
        compute='_compute_date_expiry',
        store=True,
        tracking=True
    )
    expiry_days = fields.Integer(
        string='Días de Validez',
        default=30,
        help='Cantidad de días de validez desde la emisión'
    )
    
    # Sesiones
    sessions_authorized = fields.Integer(
        string='Sesiones Autorizadas',
        required=True,
        default=1,
        tracking=True
    )
    sessions_consumed = fields.Integer(
        string='Sesiones Consumidas',
        compute='_compute_sessions',
        store=True
    )
    sessions_pending = fields.Integer(
        string='Sesiones Pendientes',
        compute='_compute_sessions',
        store=True
    )
    sessions_lost = fields.Integer(
        string='Sesiones Perdidas',
        compute='_compute_sessions',
        store=True,
        help='Sesiones perdidas por ausencia sin aviso'
    )
    
    # Documento adjunto (escaneo de la orden)
    attachment_ids = fields.Many2many(
        'ir.attachment',
        string='Documentos Adjuntos',
        help='Escaneo de la orden médica y documentación relacionada'
    )
    
    # Estado
    state = fields.Selection([
        ('draft', 'Borrador'),
        ('active', 'Activa'),
        ('completed', 'Completada'),
        ('expired', 'Vencida'),
        ('canceled', 'Cancelada'),
    ], string='Estado', default='draft', required=True, tracking=True, index=True)
    
    # Notas
    notes = fields.Text(string='Observaciones')
    
    # Relación con turnos (se llenará desde el módulo de rehabilitación)
    # appointment_ids será agregado por el módulo que lo necesite
    appointment_count = fields.Integer(
        string='Cantidad de Turnos',
        compute='_compute_appointment_count'
    )

    @api.depends('date_issued', 'expiry_days')
    def _compute_date_expiry(self):
        for order in self:
            if order.date_issued and order.expiry_days:
                order.date_expiry = order.date_issued + timedelta(days=order.expiry_days)
            else:
                order.date_expiry = False

    def _compute_sessions(self):
        """Método base para computar sesiones - será extendido por módulos específicos"""
        for order in self:
            # Por defecto, sin turnos vinculados
            order.sessions_consumed = 0
            order.sessions_lost = 0
            order.sessions_pending = order.sessions_authorized

    def _compute_appointment_count(self):
        """Método base - será extendido por módulos específicos"""
        for order in self:
            order.appointment_count = 0

    def action_view_appointments(self):
        """Ver turnos asociados - será extendido por módulos específicos"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Turnos',
            'res_model': 'medical.appointment',
            'view_mode': 'tree,form',
            'domain': [('id', '=', 0)],  # Sin resultados por defecto
            'context': {'default_patient_id': self.patient_id.id},
        }

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code('medical.order') or 'Nuevo'
        return super().create(vals_list)

    @api.constrains('sessions_authorized')
    def _check_sessions_authorized(self):
        for order in self:
            if order.sessions_authorized <= 0:
                raise ValidationError('Las sesiones autorizadas deben ser mayor a 0.')

    @api.constrains('expiry_days')
    def _check_expiry_days(self):
        for order in self:
            if order.expiry_days <= 0:
                raise ValidationError('Los días de validez deben ser mayor a 0.')

    def action_activate(self):
        """Activar la orden"""
        for order in self:
            if order.state != 'draft':
                raise UserError('Solo se pueden activar órdenes en borrador.')
            order.write({'state': 'active'})
        return True

    def action_complete(self):
        """Marcar como completada"""
        for order in self:
            if order.state != 'active':
                raise UserError('Solo se pueden completar órdenes activas.')
            order.write({'state': 'completed'})
        return True

    def action_cancel(self):
        """Cancelar la orden"""
        for order in self:
            if order.state in ['completed', 'expired']:
                raise UserError('No se puede cancelar una orden completada o vencida.')
            order.write({'state': 'canceled'})
        return True

    def action_draft(self):
        """Volver a borrador"""
        for order in self:
            if order.state != 'canceled':
                raise UserError('Solo se pueden pasar a borrador órdenes canceladas.')
            order.write({'state': 'draft'})
        return True

    def action_check_expiry(self):
        """Verificar y marcar órdenes vencidas - para ejecutar con cron"""
        today = fields.Date.today()
        expired_orders = self.search([
            ('state', '=', 'active'),
            ('date_expiry', '<', today),
        ])
        expired_orders.write({'state': 'expired'})
        return True

    @api.model
    def _cron_check_expiry(self):
        """Método para cron job de verificación de vencimientos"""
        return self.action_check_expiry()
