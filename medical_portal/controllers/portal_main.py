# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
import logging
import requests
import json

_logger = logging.getLogger(__name__)

class MedicalPortalMain(http.Controller):
    def _get_pacs_token_from_philips(self, dni, access_code):
        """
        Obtiene el urlToken directamente del servicio de Philips
        Replica exactamente la lógica de app.py de Flask
        """
        try:
            # Verificar código de estudio (configurable)
            system_code = request.env['ir.config_parameter'].sudo().get_param('medical_portal.access_code', '1234')
            if access_code != system_code:
                _logger.warning(f"🚫 Código de estudio incorrecto | DNI: {dni} | Código ingresado: {access_code}")
                return None
            
            _logger.info(f"🧾 Consultando PACS Philips | DNI: {dni}")
            
            # Payload exacto como en Flask
            payload = {
                "AddTS": True,
                "UseUTC": True,
                "UserName": "pegasus",
                "Password": "pegasus1",
                "QueryString": f"user_name=pegasus&password=pegasus1&patient_id={dni}",
                "TimeStampFormat": None,
                "IsSSO": False
            }
            
            # URL exacta como en Flask
            philips_url = "https://pacsph.imacsalta.com:777/portal/CSPublicQueryService/CSPublicQueryService.svc/json/EncryptQSSecure?embed_cred=1"
            
            # Hacer la consulta HTTP al servicio de Philips
            response = requests.post(
                philips_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200 and response.text:
                token = response.text.strip('"')
                _logger.info(f"✅ Token obtenido de Philips | DNI: {dni} | Token parcial: {token[:10]}...")
                return token
            else:
                _logger.warning(f"❌ No se pudo obtener token de Philips | DNI: {dni} | Código: {response.status_code} | Respuesta: {response.text}")
                return None
                
        except Exception as e:
            _logger.error(f"💥 Error consultando Philips | DNI: {dni} | Error: {str(e)}")
            return None
    
    def _get_real_ip(self):
        """Obtener la IP real del visitante (considerando proxies)"""
        # Intentar obtener la IP real desde los headers del proxy
        x_forwarded_for = request.httprequest.environ.get('HTTP_X_FORWARDED_FOR')
        x_real_ip = request.httprequest.environ.get('HTTP_X_REAL_IP')
        remote_addr = request.httprequest.remote_addr
        
        if x_forwarded_for:
            # X-Forwarded-For puede contener múltiples IPs, tomar la primera (cliente real)
            ip = x_forwarded_for.split(',')[0].strip()
        elif x_real_ip:
            ip = x_real_ip
        else:
            ip = remote_addr
        
        return ip
    
    def _parse_user_agent(self, user_agent_string):
        """Parsear el user agent para obtener navegador y sistema operativo de forma legible"""
        if not user_agent_string:
            return "Desconocido"
        
        # Detectar navegador
        browser = "Desconocido"
        if 'Edg/' in user_agent_string or 'Edge/' in user_agent_string:
            browser = "Edge"
        elif 'Chrome/' in user_agent_string and 'Safari/' in user_agent_string:
            browser = "Chrome"
        elif 'Firefox/' in user_agent_string:
            browser = "Firefox"
        elif 'Safari/' in user_agent_string and 'Chrome/' not in user_agent_string:
            browser = "Safari"
        elif 'Opera/' in user_agent_string or 'OPR/' in user_agent_string:
            browser = "Opera"
        
        # Detectar sistema operativo
        os = "Desconocido"
        if 'Windows' in user_agent_string:
            os = "Windows"
        elif 'Macintosh' in user_agent_string or 'Mac OS X' in user_agent_string:
            os = "Mac"
        elif 'Linux' in user_agent_string:
            os = "Linux"
        elif 'Android' in user_agent_string:
            os = "Android"
        elif 'iPhone' in user_agent_string or 'iPad' in user_agent_string:
            os = "iOS"
        
        return f"{browser} en {os}"
    
    def _create_simple_log(self, dni, access_code, success):
        """Crear log simple con información básica"""
        try:
            # Determinar si es usuario registrado o anónimo
            user_type = 'Anónimo'
            partner_id = None
            
            if request.env.user and request.env.user.id != request.env.ref('base.public_user').id:
                user_type = 'Usuario Registrado'
                partner_id = request.env.user.partner_id.id
            
            # Obtener IP real (no la del proxy)
            ip_address = self._get_real_ip()
            
            # Obtener información de geolocalización básica (país/provincia) si es posible
            location_info = self._get_location_info(ip_address)
            
            # Parsear user agent para hacerlo más legible
            user_agent_raw = request.httprequest.user_agent.string
            user_agent_parsed = self._parse_user_agent(user_agent_raw)
            
            # Crear descripción completa
            description_parts = [user_type]
            if location_info:
                description_parts.append(location_info)
            description_parts.append(user_agent_parsed)
            description = ' | '.join(description_parts)
            
            # Crear log simple usando el modelo existente
            request.env['medical.study.access.log'].sudo().create({
                'dni': dni,
                'access_code': access_code,
                'success': success,
                'log_type': 'public_access',
                'partner_id': partner_id,
                'ip_address': ip_address,
                'user_agent': user_agent_raw,
                'description': description
            })
            
            _logger.info(f"{'✅' if success else '❌'} Acceso registrado - DNI: {dni} | IP: {ip_address} | {user_type}")
            
        except Exception as e:
            _logger.error(f"Error creando log de acceso: {str(e)}")
    
    def _get_location_info(self, ip_address):
        """Obtener información básica de ubicación por IP (opcional)"""
        try:
            # Servicio gratuito para obtener país/región
            response = requests.get(f'http://ip-api.com/json/{ip_address}', timeout=2)
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    country = data.get('country', '')
                    region = data.get('regionName', '')
                    return f"{country}, {region}" if country and region else country
        except:
            pass
        return None
    
    @http.route('/my/studies', type='http', auth='public', methods=['GET', 'POST'], website=True, csrf=False)
    def portal_studies(self, **kw):
        """Portal principal para consulta de estudios médicos"""
        
        # Obtener parámetros de la URL (para QR)
        dni_from_url = kw.get('dni', '').strip()
        access_code_from_url = kw.get('access_code', '').strip()
        
        _logger.info(f"🔍 Parámetros URL - DNI: '{dni_from_url}', Código: '{access_code_from_url}'")
        
        # Si viene DNI y código por URL (QR personalizado), procesar automáticamente
        if dni_from_url and access_code_from_url:
            _logger.info(f"🔗 Acceso directo por QR - DNI: {dni_from_url}, Código: {access_code_from_url}")
            return self._process_study_access(dni_from_url, access_code_from_url)
        
        # Si es POST, procesar el formulario
        if request.httprequest.method == 'POST':
            dni = kw.get('dni', '').strip()
            access_code = kw.get('access_code', '').strip()
            
            _logger.info(f"📝 Formulario enviado - DNI: {dni}, Código: {access_code}")
            return self._process_study_access(dni, access_code)
        
        # Si es GET, mostrar formulario usando template limpio
        # Pre-llenar campos si vienen por URL (QR genérico)
        context = {
            'error': None,
            'success': None,
            'default_access_code': access_code_from_url,  # Pre-llenar código si viene por QR
            'default_dni': dni_from_url  # Pre-llenar DNI si viene por QR
        }
        
        # Log para debug
        if access_code_from_url:
            _logger.info(f"🔗 QR Genérico detectado - Pre-llenando código: {access_code_from_url}")
        
        _logger.info(f"📋 Contexto enviado al template: {context}")
        
        return request.render('medical_portal.portal_studies_clean', context)
    
    @http.route('/my/studies/qr', type='http', auth='public', methods=['GET', 'POST'], website=True, csrf=False)
    def portal_studies_qr(self, **kw):
        """Página específica para acceso por QR genérico"""
        
        # Obtener código de acceso de la URL
        access_code_from_url = kw.get('access_code', '').strip()
        
        _logger.info(f"🔗 Acceso QR genérico - Código: '{access_code_from_url}'")
        
        # Si es POST, procesar con el código pre-llenado
        if request.httprequest.method == 'POST':
            dni = kw.get('dni', '').strip()
            access_code = access_code_from_url  # Usar código de la URL
            
            _logger.info(f"📝 QR Genérico - DNI: {dni}, Código: {access_code}")
            return self._process_study_access(dni, access_code)
        
        # Si es GET, mostrar formulario simplificado
        return request.render('medical_portal.portal_studies_qr_simple', {
            'access_code': access_code_from_url,
            'error': None
        })
    
    def _process_study_access(self, dni, access_code):
        """Procesar acceso a estudios (desde formulario o QR)"""
        # Validar solo que los campos no estén vacíos
        if not dni or not access_code:
            return self._render_form_with_error("Por favor complete todos los campos", dni, access_code)
        
        try:
            # Validar código primero
            system_code = request.env['ir.config_parameter'].sudo().get_param('medical_portal.access_code', '1234')
            if access_code != system_code:
                # Código inválido - registrar fallo
                self._create_simple_log(dni, access_code, False)
                return self._render_form_with_error("⚠️ Código de estudio inválido.", dni, access_code)
            
            # Obtener token directamente de Philips
            url_token = self._get_pacs_token_from_philips(dni, access_code)
            
            if url_token:
                # Éxito - registrar acceso exitoso
                self._create_simple_log(dni, access_code, True)
                
                # Usar token encriptado obtenido de Philips
                pacs_base_url = "https://pacsph.imacsalta.com:777"
                pacs_redirect_url = f"{pacs_base_url}/portal/?urlToken={url_token}"
                
                _logger.info(f"🚀 Redirigiendo a PACS: {pacs_redirect_url}")
                
                # Redireccionar directamente al PACS
                from werkzeug.utils import redirect
                return redirect(pacs_redirect_url)
            else:
                # Error al obtener token de Philips - registrar fallo
                self._create_simple_log(dni, access_code, False)
                return self._render_form_with_error("❌ No se pudo generar el enlace al estudio.", dni, access_code)
            
        except Exception as e:
            _logger.error(f"Error en redirección: {str(e)}")
            # Registrar fallo por excepción
            self._create_simple_log(dni, access_code, False)
            return self._render_form_with_error("Error interno del sistema", dni, access_code)
    
    def _render_form_with_error(self, error_message, dni='', access_code=''):
        """Renderizar formulario con mensaje de error usando template limpio"""
        return request.render('medical_portal.portal_studies_clean', {
            'error': error_message,
            'success': None,
            'default_access_code': access_code,
            'default_dni': dni
        })
    
    @http.route('/medical/register/patient', type='http', auth='public', website=True)
    def patient_register(self, **kw):
        """Registro de pacientes"""
        return request.render('medical_portal.portal_patient_register', {
            'error': kw.get('error'),
            'success': kw.get('success')
        })
    
    @http.route('/medical/register/doctor', type='http', auth='public', website=True)
    def doctor_register(self, **kw):
        """Registro de médicos"""
        return request.render('medical_portal.portal_doctor_register', {
            'error': kw.get('error'),
            'success': kw.get('success')
        })
