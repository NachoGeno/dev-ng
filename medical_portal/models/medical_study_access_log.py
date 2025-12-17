# -*- coding: utf-8 -*-
from odoo import models, fields, api
import json


class MedicalStudyAccessLog(models.Model):
    _name = 'medical.study.access.log'
    _description = 'Log de Acceso a Estudios Médicos'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'
    _rec_name = 'display_name'
    
    # Campos básicos
    partner_id = fields.Many2one(
        'res.partner',
        string='Usuario',
        ondelete='set null',
        index=True,
        help='Usuario que realizó el acceso'
    )
    
    dni = fields.Char(
        string='DNI Consultado',
        required=True,
        index=True,
        help='DNI utilizado en la consulta'
    )
    
    access_code = fields.Char(
        string='Código Usado',
        index=True,
        help='Código de acceso utilizado'
    )
    
    log_type = fields.Selection([
        ('public_access', 'Acceso Público'),
        ('patient_access', 'Acceso Paciente'),
        ('doctor_access', 'Acceso Médico'),
        ('authorization', 'Autorización'),
        ('revocation', 'Revocación'),
        ('error', 'Error')
    ], string='Tipo de Log', default='public_access', required=True)

    access_source = fields.Selection([
        ('manual', 'Portal Web (Manual)'),
        ('qr_generic', 'QR Genérico'),
        ('qr_personalized', 'QR Personalizado'),
        ('api', 'API / Externo')
    ], string='Origen', default='manual', help='Origen del acceso')
    
    # Información de acceso
    ip_address = fields.Char(
        string='Dirección IP',
        help='Dirección IP desde donde se realizó el acceso'
    )
    
    user_agent = fields.Text(
        string='User Agent',
        help='Información del navegador/cliente'
    )
    
    referrer = fields.Char(
        string='Referrer',
        help='Página desde donde se originó la solicitud'
    )
    
    # Estado y resultados
    success = fields.Boolean(
        string='Exitoso',
        default=True,
        help='Indica si el acceso fue exitoso'
    )
    
    success_display = fields.Selection([
        ('correcto', 'Correcto'),
        ('erroneo', 'Erróneo')
    ], string='Estado', compute='_compute_success_display', store=True)
    
    error_message = fields.Text(
        string='Mensaje de Error',
        help='Detalle del error si el acceso falló'
    )
    
    pacs_token = fields.Char(
        string='Token PACS',
        help='Token generado por el PACS (solo primeros caracteres por seguridad)'
    )
    
    pacs_url = fields.Char(
        string='URL PACS',
        help='URL de redirección al PACS'
    )
    
    # Información adicional
    description = fields.Text(
        string='Descripción',
        help='Descripción adicional del evento'
    )
    
    response_time = fields.Float(
        string='Tiempo de Respuesta (ms)',
        help='Tiempo de respuesta del PACS en milisegundos'
    )
    
    # Campos computados
    display_name = fields.Char(
        string='Nombre',
        compute='_compute_display_name',
        store=True
    )
    
    user_type = fields.Char(
        string='Tipo de Usuario',
        compute='_compute_user_type',
        store=True
    )
    
    success_icon = fields.Html(
        string='Estado',
        compute='_compute_success_icon'
    )
    
    # Metadata adicional (JSON)
    metadata = fields.Text(
        string='Metadata',
        help='Información adicional en formato JSON'
    )
    
    @api.depends('partner_id', 'dni', 'create_date')
    def _compute_display_name(self):
        for record in self:
            parts = []
            if record.partner_id:
                parts.append(record.partner_id.name)
            else:
                parts.append(f"DNI: {record.dni}")
            
            if record.create_date:
                parts.append(record.create_date.strftime('%d/%m/%Y %H:%M'))
            
            record.display_name = ' - '.join(parts)
    
    @api.depends('partner_id')
    def _compute_user_type(self):
        for record in self:
            if not record.partner_id:
                record.user_type = 'Anónimo'
            else:
                record.user_type = 'Usuario Registrado'
    
    @api.depends('success')
    def _compute_success_display(self):
        for record in self:
            record.success_display = 'correcto' if record.success else 'erroneo'
    
    @api.depends('success')
    def _compute_success_icon(self):
        for record in self:
            if record.success:
                record.success_icon = '<span style="color: green;">✅</span>'
            else:
                record.success_icon = '<span style="color: red;">❌</span>'
    
    @api.model
    def create(self, vals_list):
        """
        Override create para auto-completar campos y procesar metadata
        """
        if not isinstance(vals_list, list):
            vals_list = [vals_list]
        
        for vals in vals_list:
            # Auto-generar display_name
            if not vals.get('display_name'):
                partner_name = 'Anónimo'
                if vals.get('partner_id'):
                    partner = self.env['res.partner'].browse(vals['partner_id'])
                    partner_name = partner.name
                elif vals.get('dni'):
                    partner_name = f"DNI {vals['dni']}"
                
                vals['display_name'] = f"{partner_name} - {vals.get('log_type', 'acceso')}"
            
            # Procesar metadata si existe
            if vals.get('pacs_token'):
                metadata = vals.get('metadata', {})
                if isinstance(metadata, str):
                    try:
                        metadata = json.loads(metadata)
                    except:
                        metadata = {}
                
                metadata['pacs_token'] = vals['pacs_token']
                vals['metadata'] = json.dumps(metadata)
            
            # Intentar obtener información del request HTTP si estamos en contexto web
            try:
                from odoo.http import request
                if request and hasattr(request, 'httprequest'):
                    http_request = request.httprequest
                    
                    # Capturar IP si no está definida
                    if not vals.get('ip_address'):
                        # Prioridad: X-Forwarded-For > X-Real-IP > Remote-Addr
                        x_forwarded = http_request.environ.get('HTTP_X_FORWARDED_FOR', '')
                        if x_forwarded:
                            # Puede contener múltiples IPs "client, proxy1, proxy2", tomamos la primera
                            vals['ip_address'] = x_forwarded.split(',')[0].strip()
                        else:
                            vals['ip_address'] = http_request.environ.get('HTTP_X_REAL_IP', 
                                               http_request.environ.get('REMOTE_ADDR', ''))
                    
                    # Capturar User Agent si no está definido
                    if not vals.get('user_agent'):
                        vals['user_agent'] = http_request.environ.get('HTTP_USER_AGENT', '')
                    
                    # Capturar Referrer si no está definido
                    if not vals.get('referrer'):
                        vals['referrer'] = http_request.environ.get('HTTP_REFERER', '')
            except:
                pass
            
            # Si hay token PACS, solo guardar los primeros caracteres por seguridad
            if vals.get('pacs_token'):
                token = vals['pacs_token']
                if len(token) > 10:
                    vals['pacs_token'] = f"{token[:10]}..."
        
        return super(MedicalStudyAccessLog, self).create(vals_list)
    
    def set_metadata(self, key, value):
        """
        Agrega o actualiza un valor en metadata
        """
        self.ensure_one()
        
        try:
            metadata = json.loads(self.metadata or '{}')
        except:
            metadata = {}
        
        metadata[key] = value
        self.metadata = json.dumps(metadata)
    
    def get_metadata(self, key, default=None):
        """
        Obtiene un valor de metadata
        """
        self.ensure_one()
        
        try:
            metadata = json.loads(self.metadata or '{}')
            return metadata.get(key, default)
        except:
            return default
    
    @api.model
    def log_access(self, log_type, dni, success=True, **kwargs):
        """
        Método helper para crear logs fácilmente
        
        Uso:
        self.env['medical.study.access.log'].log_access(
            'patient_access',
            '12345678',
            success=True,
            partner_id=partner.id,
            pacs_token='abc123...'
        )
        """
        values = {
            'log_type': log_type,
            'dni': dni,
            'success': success,
        }
        
        # Agregar campos adicionales
        for key, value in kwargs.items():
            if hasattr(self, key):
                values[key] = value
        
        return self.create(values)
    
    @api.model
    def get_statistics(self, date_from=None, date_to=None, group_by='day'):
        """
        Obtiene estadísticas de acceso agrupadas por período
        """
        domain = []
        if date_from:
            domain.append(('create_date', '>=', date_from))
        if date_to:
            domain.append(('create_date', '<=', date_to))
        
        # Agrupar por período
        if group_by == 'day':
            date_format = '%Y-%m-%d'
        elif group_by == 'week':
            date_format = '%Y-%W'
        elif group_by == 'month':
            date_format = '%Y-%m'
        else:
            date_format = '%Y'
        
        logs = self.search(domain)
        
        statistics = {}
        for log in logs:
            period = log.create_date.strftime(date_format)
            if period not in statistics:
                statistics[period] = {
                    'total': 0,
                    'success': 0,
                    'errors': 0,
                    'public': 0,
                    'patient': 0,
                    'doctor': 0,
                }
            
            statistics[period]['total'] += 1
            if log.success:
                statistics[period]['success'] += 1
            else:
                statistics[period]['errors'] += 1
            
            if log.log_type == 'public_access':
                statistics[period]['public'] += 1
            elif log.log_type == 'patient_access':
                statistics[period]['patient'] += 1
            elif log.log_type == 'doctor_access':
                statistics[period]['doctor'] += 1
        
        return statistics
    
    def action_view_partner(self):
        """
        Ver el partner asociado al log
        """
        self.ensure_one()
        if not self.partner_id:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Sin usuario',
                    'message': 'Este log no tiene un usuario asociado',
                    'type': 'warning',
                }
            }
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'res.partner',
            'view_mode': 'form',
            'res_id': self.partner_id.id,
            'target': 'current',
        }
    
    @api.model
    def cleanup_old_logs(self, days=90):
        """
        Limpia logs antiguos (por defecto mayores a 90 días)
        Se puede llamar desde un cron job
        """
        from datetime import datetime, timedelta
        
        cutoff_date = datetime.now() - timedelta(days=days)
        old_logs = self.search([('create_date', '<', cutoff_date)])
        
        count = len(old_logs)
        old_logs.unlink()
        
        return {
            'deleted': count,
            'message': f'Se eliminaron {count} logs antiguos'
        }
