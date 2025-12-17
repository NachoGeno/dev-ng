# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError
import requests
import json
import logging
from datetime import datetime

_logger = logging.getLogger(__name__)


class PacsConnector(models.TransientModel):
    _name = 'pacs.connector'
    _description = 'Conector PACS Philips Vue Motion'
    
    @api.model
    def get_pacs_config(self):
        """
        Obtiene la configuración del PACS desde los parámetros del sistema
        """
        ICP = self.env['ir.config_parameter'].sudo()
        
        base_url = ICP.get_param('medical_portal.pacs_base_url', 'https://pacs.hospitalprivadosalta.ar/portal')
        
        # Validación de seguridad: Si la URL apunta al propio Odoo o es relativa, forzar default
        # Esto evita que por error de configuración se redirija internamente
        # if not base_url or base_url.startswith('/') or 'dev-mtg' in base_url or 'localhost' in base_url:
        #    _logger.warning(f"⚠️ Configuración PACS sospechosa: '{base_url}'. Forzando URL por defecto.")
        #    base_url = 'https://pacs.hospitalprivadosalta.ar/portal'
            
        
        config = {
            'base_url': base_url,
            'username': ICP.get_param('medical_portal.pacs_username', 'pegasus'),
            'password': ICP.get_param('medical_portal.pacs_password', 'pegasus1'),
            'timeout': int(ICP.get_param('medical_portal.pacs_timeout', '10')),
            'service_path': ICP.get_param('medical_portal.pacs_service_path',
                                         '/CSPublicQueryService/CSPublicQueryService.svc/json/EncryptQSSecure'),
            'enable_logging': ICP.get_param('medical_portal.pacs_enable_logging', 'True') == 'True'
        }
        
        return config
    
    @api.model
    def generate_study_token(self, dni, log_access=True, partner_id=None, access_source='manual'):
        """
        Genera un token de acceso al PACS para un DNI específico
        Replica la funcionalidad del portal Flask (app.py líneas 36-57)
        
        :param dni: DNI del paciente
        :param log_access: Si debe crear un log del acceso
        :param partner_id: ID del partner que solicita el acceso
        :param access_source: Origen del acceso (manual, qr_generic, qr_personalized)
        :return: dict con success, token, url y posible error
        """
        if not dni:
            return {
                'success': False,
                'error': 'DNI requerido'
            }
        
        config = self.get_pacs_config()
        start_time = datetime.now()
        
        # Construir URL completa del servicio
        service_url = f"{config['base_url']}{config['service_path']}?embed_cred=1"
        
        # Construir query string para el PACS
        query_string = f"user_name={config['username']}&password={config['password']}&patient_id={dni}"
        
        # Payload según la aplicación Flask
        payload = {
            "AddTS": True,
            "UseUTC": True,
            "UserName": config['username'],
            "Password": config['password'],
            "QueryString": query_string,
            "TimeStampFormat": None,
            "IsSSO": False
        }
        
        if config['enable_logging']:
            _logger.info(f"🔐 PACS Request - DNI: {dni} | Source: {access_source} | URL: {service_url}")
        
        try:
            # Realizar petición al PACS
            response = requests.post(
                service_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=config['timeout'],
                verify=True  # Verificar certificado SSL
            )
            
            # Calcular tiempo de respuesta
            response_time = (datetime.now() - start_time).total_seconds() * 1000
            
            if response.status_code == 200 and response.text:
                # Extraer token de la respuesta
                token = response.text.strip('"')
                
                # Construir URL de visualización
                viewer_url = f"https://pacs.hospitalprivadosalta.ar/portal/?urlToken={token}"
                
                if config['enable_logging']:
                    _logger.info(f"✅ PACS Token generado - DNI: {dni} | Token: {token[:10]}... | Tiempo: {response_time:.2f}ms")
                
                # Registrar acceso exitoso
                if log_access:
                    self._log_pacs_access(
                        dni=dni,
                        success=True,
                        token=token,
                        url=viewer_url,
                        response_time=response_time,
                        partner_id=partner_id,
                        access_source=access_source
                    )
                
                return {
                    'success': True,
                    'token': token,
                    'url': viewer_url,
                    'response_time': response_time
                }
            else:
                error_msg = f"PACS Error - Status: {response.status_code} | Response: {response.text[:200]}"
                
                if config['enable_logging']:
                    _logger.warning(f"❌ {error_msg}")
                
                # Registrar acceso fallido
                if log_access:
                    self._log_pacs_access(
                        dni=dni,
                        success=False,
                        error=error_msg,
                        response_time=response_time,
                        partner_id=partner_id,
                        access_source=access_source
                    )
                
                return {
                    'success': False,
                    'error': f"Error del servidor PACS: {response.status_code}"
                }
                
        except requests.exceptions.Timeout:
            error_msg = f"Timeout al conectar con PACS ({config['timeout']}s)"
            _logger.error(f"⏱️ {error_msg} - DNI: {dni}")
            
            if log_access:
                self._log_pacs_access(
                    dni=dni,
                    success=False,
                    error=error_msg,
                    partner_id=partner_id,
                    access_source=access_source
                )
            
            return {
                'success': False,
                'error': error_msg
            }
            
        except requests.exceptions.SSLError as e:
            error_msg = f"Error SSL al conectar con PACS: {str(e)}"
            _logger.error(f"🔒 {error_msg} - DNI: {dni}")
            
            if log_access:
                self._log_pacs_access(
                    dni=dni,
                    success=False,
                    error=error_msg,
                    partner_id=partner_id,
                    access_source=access_source
                )
            
            return {
                'success': False,
                'error': 'Error de certificado SSL al conectar con el servidor PACS'
            }
            
        except requests.exceptions.ConnectionError as e:
            error_msg = f"No se pudo conectar con PACS: {str(e)}"
            _logger.error(f"🔌 {error_msg} - DNI: {dni}")
            
            if log_access:
                self._log_pacs_access(
                    dni=dni,
                    success=False,
                    error=error_msg,
                    partner_id=partner_id,
                    access_source=access_source
                )
            
            return {
                'success': False,
                'error': 'No se pudo establecer conexión con el servidor PACS'
            }
            
        except Exception as e:
            error_msg = f"Error inesperado: {str(e)}"
            _logger.exception(f"💥 {error_msg} - DNI: {dni}")
            
            if log_access:
                self._log_pacs_access(
                    dni=dni,
                    success=False,
                    error=error_msg,
                    partner_id=partner_id,
                    access_source=access_source
                )
            
            return {
                'success': False,
                'error': f"Error inesperado: {str(e)}"
            }
    
    def _log_pacs_access(self, dni, success, token=None, url=None, error=None, 
                        response_time=None, partner_id=None, access_source='manual'):
        """
        Registra el acceso al PACS en el log
        """
        AccessLog = self.env['medical.study.access.log'].sudo()
        
        log_values = {
            'dni': dni,
            'success': success,
            'log_type': 'patient_access' if partner_id else 'public_access',
            'access_source': access_source
        }
        
        if partner_id:
            log_values['partner_id'] = partner_id
        
        if token:
            log_values['pacs_token'] = token[:10] + '...' if len(token) > 10 else token
        
        if url:
            log_values['pacs_url'] = url
        
        if error:
            log_values['error_message'] = error
        
        if response_time:
            log_values['response_time'] = response_time
        
        try:
            AccessLog.create(log_values)
        except Exception as e:
            _logger.error(f"Error al crear log de acceso: {e}")
    
    @api.model
    def test_pacs_connection(self):
        """
        Prueba la conexión con el PACS
        Útil para verificar configuración
        """
        config = self.get_pacs_config()
        
        try:
            # Intentar conectar con el PACS
            response = requests.get(
                config['base_url'],
                timeout=5,
                verify=True
            )
            
            if response.status_code in [200, 301, 302]:
                return {
                    'success': True,
                    'message': f"✅ Conexión exitosa con PACS en {config['base_url']}",
                    'status_code': response.status_code
                }
            else:
                return {
                    'success': False,
                    'message': f"❌ PACS responde pero con código: {response.status_code}",
                    'status_code': response.status_code
                }
                
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'message': "⏱️ Timeout al conectar con PACS",
                'error': 'timeout'
            }
        except requests.exceptions.SSLError as e:
            return {
                'success': False,
                'message': "🔒 Error SSL al conectar con PACS",
                'error': str(e)
            }
        except requests.exceptions.ConnectionError as e:
            return {
                'success': False,
                'message': "🔌 No se pudo conectar con PACS",
                'error': str(e)
            }
        except Exception as e:
            return {
                'success': False,
                'message': f"💥 Error inesperado: {str(e)}",
                'error': str(e)
            }
    
    @api.model
    def action_test_connection(self):
        """
        Acción para probar la conexión desde la interfaz
        """
        result = self.test_pacs_connection()
        
        notification_type = 'success' if result['success'] else 'danger'
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Prueba de Conexión PACS',
                'message': result['message'],
                'type': notification_type,
                'sticky': False,
            }
        }
    
    @api.model
    def configure_pacs(self, base_url=None, username=None, password=None):
        """
        Configura los parámetros del PACS
        """
        ICP = self.env['ir.config_parameter'].sudo()
        
        if base_url:
            ICP.set_param('medical_portal.pacs_base_url', base_url)
        
        if username:
            ICP.set_param('medical_portal.pacs_username', username)
        
        if password:
            ICP.set_param('medical_portal.pacs_password', password)
        
        return True
    
    @api.model
    def get_statistics(self):
        """
        Obtiene estadísticas de uso del PACS
        """
        AccessLog = self.env['medical.study.access.log']
        
        # Estadísticas generales
        total_accesses = AccessLog.search_count([])
        successful_accesses = AccessLog.search_count([('success', '=', True)])
        failed_accesses = AccessLog.search_count([('success', '=', False)])
        
        # Promedios de tiempo de respuesta
        logs_with_time = AccessLog.search([('response_time', '>', 0)])
        avg_response_time = sum(logs_with_time.mapped('response_time')) / len(logs_with_time) if logs_with_time else 0
        
        return {
            'total_accesses': total_accesses,
            'successful_accesses': successful_accesses,
            'failed_accesses': failed_accesses,
            'success_rate': (successful_accesses / total_accesses * 100) if total_accesses else 0,
            'avg_response_time': avg_response_time,
        }
