# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
import logging

_logger = logging.getLogger(__name__)


class PortalStudies(http.Controller):
    """
    Controlador para acceso público a estudios médicos
    Replica la funcionalidad del portal Flask
    """
    
    @http.route(['/my/studies', '/estudios'], type='http', auth='public', website=True, sitemap=False)
    def public_studies_form(self, **kw):
        """
        Muestra el formulario público de consulta de estudios
        Similar a la ruta '/' en Flask (app.py línea 24)
        """
        values = {
            'error': kw.get('error'),
            'success': kw.get('success'),
            'dni': kw.get('dni', ''),
            'code': kw.get('code', ''),
        }
        
        return request.render('medical_portal.portal_studies_public', values)
    
    @http.route('/my/studies/view', type='http', auth='public', website=True, methods=['POST'], csrf=True)
    def public_studies_view(self, **post):
        """
        Procesa el formulario y redirige al PACS
        Similar al POST en Flask (app.py líneas 26-65)
        """
        dni = post.get('dni', '').strip()
        code = post.get('code', '').strip()
        
        # Validaciones básicas
        if not dni:
            return request.redirect('/my/studies?error=Por+favor+ingrese+su+DNI')
        
        if not code:
            return request.redirect('/my/studies?error=Por+favor+ingrese+el+código+de+estudio')
        
        # Validar formato DNI (7-8 dígitos)
        if not dni.isdigit() or not (7 <= len(dni) <= 8):
            return request.redirect('/my/studies?error=El+DNI+debe+tener+entre+7+y+8+dígitos')
        
        # Buscar y validar código de acceso
        AccessCode = request.env['medical.study.access.code'].sudo()
        access_code = AccessCode.search([('code', '=', code)], limit=1)
        
        if not access_code:
            _logger.warning(f"🚫 Código de estudio no encontrado | DNI: {dni} | Código: {code}")
            
            # Registrar intento fallido
            # Obtener IP real considerando proxies (X-Forwarded-For)
            ip = request.httprequest.headers.get('X-Forwarded-For', request.httprequest.remote_addr)
            if ip and ',' in ip:
                ip = ip.split(',')[0].strip()
                
            request.env['medical.study.access.log'].sudo().create({
                'dni': dni,
                'access_code': code,
                'success': False,
                'error_message': 'Código no encontrado',
                'log_type': 'public_access',
                'ip_address': ip,
                'user_agent': request.httprequest.user_agent.string,
            })
            
            return request.redirect('/my/studies?error=Código+de+estudio+inválido')
        
        # Validar que el código esté activo y vigente
        is_valid, error_msg = access_code.validate_code(code)
        
        if not is_valid:
            _logger.warning(f"🚫 Código de estudio inválido | DNI: {dni} | Código: {code} | Error: {error_msg}")
            
            # Registrar intento fallido
            access_code.register_usage(
                success=False,
                dni=dni,
                error_message=error_msg
            )
            
            return request.redirect(f'/my/studies?error={error_msg}')
        
        # Obtener IP real considerando proxies (X-Forwarded-For)
        ip = request.httprequest.headers.get('X-Forwarded-For', request.httprequest.remote_addr)
        if ip and ',' in ip:
            ip = ip.split(',')[0].strip()

        _logger.info(f"🧾 Intento de consulta | IP: {ip} | DNI: {dni} | Código: {code}")
        
        # Generar token PACS
        PacsConnector = request.env['pacs.connector'].sudo()
        result = PacsConnector.generate_study_token(dni, log_access=False)
        
        if result['success']:
            _logger.info(f"✅ Enlace generado correctamente | DNI: {dni} | Token parcial: {result['token'][:10]}...")
            
            # Registrar uso exitoso del código
            access_code.register_usage(
                success=True,
                dni=dni
            )
            
            # Crear log adicional con más detalles
            request.env['medical.study.access.log'].sudo().create({
                'dni': dni,
                'access_code': code,
                'success': True,
                'pacs_token': result['token'][:10] + '...' if len(result['token']) > 10 else result['token'],
                'pacs_url': result['url'],
                'response_time': result.get('response_time'),
                'log_type': 'public_access',
                'ip_address': ip,
                'user_agent': request.httprequest.user_agent.string,
            })
            
            # Redirigir al PACS
            return request.redirect(result['url'])
        else:
            _logger.warning(f"❌ No se pudo generar enlace | DNI: {dni} | Error: {result.get('error')}")
            
            # Registrar fallo
            access_code.register_usage(
                success=False,
                dni=dni,
                error_message=result.get('error')
            )
            
            error_msg = result.get('error', 'Error al contactar con el servidor de estudios')
            return request.redirect(f'/my/studies?error={error_msg}')
    
    @http.route('/my/studies/iframe/<string:dni>', type='http', auth='public', website=True)
    def public_studies_iframe(self, dni, **kw):
        """
        Versión experimental con iframe para visualizar estudios
        """
        # Verificar si el usuario tiene permisos (por sesión o cookie temporal)
        session_dni = request.session.get('authorized_dni')
        
        if not session_dni or session_dni != dni:
            return request.redirect('/my/studies?error=Sesión+expirada')
        
        # Generar token PACS
        PacsConnector = request.env['pacs.connector'].sudo()
        result = PacsConnector.generate_study_token(dni)
        
        if result['success']:
            values = {
                'dni': dni,
                'pacs_url': result['url'],
                'viewer_type': 'iframe'
            }
            return request.render('medical_portal.study_viewer_iframe', values)
        else:
            return request.redirect(f'/my/studies?error={result.get("error")}')
    
    @http.route('/my/studies/test', type='http', auth='public', website=True)
    def test_viewer(self, **kw):
        """
        Página de prueba para comparar iframe vs redirección
        """
        viewer_type = kw.get('type', 'redirect')
        dni = kw.get('dni', '12345678')  # DNI de prueba
        
        # Solo para desarrollo/testing
        if not request.env.user.has_group('base.group_system'):
            return request.redirect('/my/studies')
        
        values = {
            'viewer_type': viewer_type,
            'dni': dni,
            'test_mode': True
        }
        
        return request.render('medical_portal.test_viewer', values)
    
    @http.route('/my/studies/statistics', type='json', auth='user')
    def get_statistics(self, **kw):
        """
        API endpoint para obtener estadísticas de acceso (solo para admins)
        """
        if not request.env.user.has_group('base.group_system'):
            return {'error': 'Acceso denegado'}
        
        AccessLog = request.env['medical.study.access.log']
        
        # Obtener estadísticas del último mes
        from datetime import datetime, timedelta
        date_from = datetime.now() - timedelta(days=30)
        
        stats = AccessLog.get_statistics(
            date_from=date_from,
            group_by='day'
        )
        
        return {
            'success': True,
            'statistics': stats
        }
    
    @http.route('/my/studies/validate-code', type='json', auth='public')
    def validate_code(self, code, **kw):
        """
        API endpoint para validar un código en tiempo real (AJAX)
        """
        if not code:
            return {'valid': False, 'message': 'Código requerido'}
        
        AccessCode = request.env['medical.study.access.code'].sudo()
        access_code = AccessCode.search([('code', '=', code)], limit=1)
        
        if not access_code:
            return {'valid': False, 'message': 'Código no encontrado'}
        
        is_valid, error_msg = access_code.validate_code(code)
        
        return {
            'valid': is_valid,
            'message': error_msg or 'Código válido',
            'name': access_code.name if is_valid else None
        }
