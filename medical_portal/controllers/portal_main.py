# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
import logging
import requests
import json

_logger = logging.getLogger(__name__)

class MedicalPortalMain(http.Controller):
    
    @http.route('/my/studies/test', type='http', auth='public')
    def test_simple(self, **kw):
        """Test simple para verificar que el controlador funciona"""
        return "<h1>Controlador funcionando</h1>"
    
    def _get_pacs_token_from_philips(self, dni, access_code):
        """
        Obtiene el urlToken directamente del servicio de Philips
        Replica exactamente la lógica de app.py de Flask
        """
        try:
            # Verificar código de estudio (como en Flask)
            if access_code != "1234":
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
    
    @http.route('/my/studies', type='http', auth='public', methods=['GET', 'POST'], website=True, csrf=False)
    def portal_studies(self, **kw):
        """Portal principal para consulta de estudios médicos"""
        
        # Si es POST, procesar el formulario
        if request.httprequest.method == 'POST':
            dni = kw.get('dni', '').strip()
            access_code = kw.get('access_code', '').strip()
            
            _logger.info(f"Redirección a PACS - DNI: {dni}, Código: {access_code}")
            
            # Validar solo que los campos no estén vacíos
            if not dni or not access_code:
                return self._render_form_with_error("Por favor complete todos los campos")
            
            try:
                # Crear log de acceso (sin validar si existe el paciente)
                request.env['medical.study.access.log'].sudo().create({
                    'dni': dni,
                    'access_code': access_code,
                    'log_type': 'public_access',
                    'success': True,
                    'description': f'Redirección a PACS para DNI: {dni}'
                })
                
                # Obtener token directamente de Philips
                url_token = self._get_pacs_token_from_philips(dni, access_code)
                
                if url_token:
                    # Usar token encriptado obtenido de Philips
                    pacs_base_url = "https://pacsph.imacsalta.com:777"
                    pacs_redirect_url = f"{pacs_base_url}/portal/?urlToken={url_token}"
                elif access_code != "1234":
                    # Código inválido
                    return self._render_form_with_error("⚠️ Código de estudio inválido.")
                else:
                    # Error al obtener token de Philips
                    return self._render_form_with_error("❌ No se pudo generar el enlace al estudio.")
                
                _logger.info(f"Redirigiendo a PACS: {pacs_redirect_url}")
                
                # Redireccionar directamente al PACS
                from werkzeug.utils import redirect
                return redirect(pacs_redirect_url)
                
            except Exception as e:
                _logger.error(f"Error en redirección: {str(e)}")
                return self._render_form_with_error("Error interno del sistema")
        
        # Si es GET, mostrar formulario usando template limpio
        return request.render('medical_portal.portal_studies_clean', {
            'error': None,
            'success': None
        })
    
    def _render_form_with_error(self, error_message):
        """Renderizar formulario con mensaje de error usando template limpio"""
        return request.render('medical_portal.portal_studies_clean', {
            'error': error_message,
            'success': None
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
