# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime


class MedicalStudyAccessCode(models.Model):
    _name = 'medical.study.access.code'
    _description = 'Código de Acceso a Estudios Médicos'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'sequence, id desc'
    _rec_name = 'name'
    
    name = fields.Char(
        string='Nombre',
        required=True,
        help='Nombre descriptivo del código'
    )
    
    code = fields.Char(
        string='Código',
        required=True,
        copy=False,
        index=True,
        help='Código que deben ingresar los pacientes'
    )
    
    active = fields.Boolean(
        string='Activo',
        default=True,
        tracking=True,
        help='Si está desactivado, el código no se puede usar'
    )
    
    sequence = fields.Integer(
        string='Secuencia',
        default=10,
        help='Orden de prioridad del código'
    )
    
    valid_from = fields.Date(
        string='Válido Desde',
        help='Fecha desde la cual el código es válido'
    )
    
    valid_to = fields.Date(
        string='Válido Hasta',
        help='Fecha hasta la cual el código es válido'
    )
    
    usage_count = fields.Integer(
        string='Veces Usado',
        readonly=True,
        default=0,
        help='Cantidad de veces que se ha usado este código'
    )
    
    max_usage = fields.Integer(
        string='Uso Máximo',
        default=0,
        help='Límite de usos del código (0 = ilimitado)'
    )
    
    description = fields.Text(
        string='Descripción',
        help='Descripción detallada del propósito del código'
    )
    
    # Campos computados
    is_valid = fields.Boolean(
        string='Es Válido',
        compute='_compute_is_valid',
        store=False,
        help='Indica si el código está actualmente válido para su uso'
    )
    
    validity_status = fields.Char(
        string='Estado de Validez',
        compute='_compute_validity_status',
        store=False
    )
    
    last_used = fields.Datetime(
        string='Último Uso',
        readonly=True,
        help='Fecha y hora del último uso del código'
    )
    
    # Estadísticas
    success_count = fields.Integer(
        string='Accesos Exitosos',
        compute='_compute_statistics',
        store=False
    )
    
    error_count = fields.Integer(
        string='Accesos Fallidos',
        compute='_compute_statistics',
        store=False
    )
    
    _sql_constraints = [
        ('code_unique', 'unique(code)', 'El código debe ser único en el sistema.'),
        ('max_usage_positive', 'CHECK(max_usage >= 0)', 'El uso máximo debe ser positivo.'),
    ]
    
    @api.depends('active', 'valid_from', 'valid_to', 'max_usage', 'usage_count')
    def _compute_is_valid(self):
        today = fields.Date.today()
        for record in self:
            is_valid = True
            
            # Verificar si está activo
            if not record.active:
                is_valid = False
            # Verificar fecha de validez
            elif record.valid_from and today < record.valid_from:
                is_valid = False
            elif record.valid_to and today > record.valid_to:
                is_valid = False
            # Verificar límite de uso
            elif record.max_usage > 0 and record.usage_count >= record.max_usage:
                is_valid = False
            
            record.is_valid = is_valid
    
    @api.depends('active', 'valid_from', 'valid_to', 'max_usage', 'usage_count')
    def _compute_validity_status(self):
        today = fields.Date.today()
        for record in self:
            if not record.active:
                record.validity_status = '❌ Inactivo'
            elif record.valid_from and today < record.valid_from:
                record.validity_status = f'⏳ Válido desde {record.valid_from}'
            elif record.valid_to and today > record.valid_to:
                record.validity_status = '⏰ Expirado'
            elif record.max_usage > 0 and record.usage_count >= record.max_usage:
                record.validity_status = f'🚫 Límite alcanzado ({record.usage_count}/{record.max_usage})'
            else:
                status = '✅ Válido'
                if record.valid_to:
                    days_left = (record.valid_to - today).days
                    if days_left <= 7:
                        status += f' (expira en {days_left} días)'
                if record.max_usage > 0:
                    uses_left = record.max_usage - record.usage_count
                    status += f' ({uses_left} usos restantes)'
                record.validity_status = status
    
    def _compute_statistics(self):
        AccessLog = self.env['medical.study.access.log']
        for record in self:
            logs = AccessLog.search([('access_code', '=', record.code)])
            record.success_count = len(logs.filtered('success'))
            record.error_count = len(logs.filtered(lambda l: not l.success))
    
    @api.constrains('valid_from', 'valid_to')
    def _check_dates(self):
        for record in self:
            if record.valid_from and record.valid_to:
                if record.valid_from > record.valid_to:
                    raise ValidationError('La fecha de inicio no puede ser posterior a la fecha de fin.')
    
    @api.constrains('code')
    def _check_code(self):
        for record in self:
            if record.code:
                # Validar longitud mínima
                if len(record.code) < 4:
                    raise ValidationError('El código debe tener al menos 4 caracteres.')
                # Validar caracteres válidos (alfanuméricos)
                if not record.code.replace('-', '').replace('_', '').isalnum():
                    raise ValidationError('El código solo puede contener letras, números, guiones y guiones bajos.')
    
    def validate_code(self, code):
        """
        Valida si un código es válido para su uso
        Retorna tupla (is_valid, error_message)
        """
        self.ensure_one()
        
        if not self.active:
            return False, "Código inactivo"
        
        today = fields.Date.today()
        if self.valid_from and today < self.valid_from:
            return False, f"Código no válido hasta {self.valid_from}"
        
        if self.valid_to and today > self.valid_to:
            return False, "Código expirado"
        
        if self.max_usage > 0 and self.usage_count >= self.max_usage:
            return False, "Código ha alcanzado su límite de uso"
        
        return True, None
    
    def register_usage(self, success=True, partner_id=None, dni=None, error_message=None):
        """
        Registra el uso del código
        """
        self.ensure_one()
        
        # Incrementar contador
        self.sudo().write({
            'usage_count': self.usage_count + 1,
            'last_used': fields.Datetime.now()
        })
        
        # Crear log
        log_values = {
            'access_code': self.code,
            'success': success,
            'dni': dni,
            'error_message': error_message,
            'log_type': 'public_access'
        }
        
        if partner_id:
            log_values['partner_id'] = partner_id
        
        self.env['medical.study.access.log'].sudo().create(log_values)
        
        return True
    
    def action_view_logs(self):
        """
        Ver logs de uso del código
        """
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Logs del código: {self.name}',
            'view_mode': 'tree,form',
            'res_model': 'medical.study.access.log',
            'domain': [('access_code', '=', self.code)],
            'context': {
                'default_access_code': self.code,
                'search_default_group_by_date': 1
            }
        }
    
    def action_reset_usage(self):
        """
        Reinicia el contador de uso
        """
        self.ensure_one()
        self.usage_count = 0
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Contador reiniciado',
                'message': f'El contador de uso del código {self.name} ha sido reiniciado.',
                'type': 'success',
                'sticky': False,
            }
        }
    
    @api.model
    def get_valid_code(self, code):
        """
        Busca y valida un código
        """
        access_code = self.search([('code', '=', code), ('active', '=', True)], limit=1)
        
        if not access_code:
            return None, "Código no encontrado"
        
        is_valid, error = access_code.validate_code(code)
        
        if not is_valid:
            return None, error
        
        return access_code, None
