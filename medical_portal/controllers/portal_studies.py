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
    
    @http.route(
        [
            '/my/studies/qr',
            '/my/studies/qr/<string:access_code>',
            '/qr',
            '/qr/<string:access_code>',
        ],
        type='http',
        auth='public',
        website=True,
        sitemap=False,
        methods=['GET'],
        csrf=False
    )
    def public_studies_qr(self, access_code=None, **kw):
        """
        Acceso desde QR: GET muestra formulario simple.
        """
        access_code = (access_code or kw.get('access_code') or '').strip()

        values = {
            'dni': '',
            'code': access_code,
            'access_code': access_code,
            'qr_mode': True,
            'error': None,
            'success': None,
        }

        return request.render('medical_portal.portal_studies_qr_simple', values)
    
    @http.route(
        [
            '/my/studies/qr',
            '/qr',
        ],
        type='http',
        auth='public',
        website=True,
        sitemap=False,
        methods=['POST'],
        csrf=False
    )
    def public_studies_qr_post(self, **kw):
        """
        Acceso desde QR: POST procesa DNI.
        """
        dni = kw.get('dni', '').strip()
        code = (
            kw.get('access_code')
            or kw.get('code')
            or kw.get('study_code')
            or ''
        ).strip()
        source = kw.get('source', 'qr_generic')

        _logger.info(f"[QR_POST] DNI: {dni}, Code: {code}, Source: {source}")

        if not dni:
            return request.render('medical_portal.portal_studies_qr_simple', {
                'error': 'Ingrese su DNI',
                'dni': '',
                'code': code,
                'qr_mode': True
            })

        redirect_url = f'/my/studies?dni={dni}&access_code={code}&source={source}'
        _logger.info(f"[QR_POST] Redirecting to: {redirect_url}")
        return request.redirect(redirect_url)
    
    
    @http.route(
        ['/my/studies/direct/<string:dni>/<string:access_code>'],
        type='http',
        auth='public',
        website=True,
        sitemap=False,
        methods=['GET'],
        csrf=False
    )
    def public_studies_direct(self, dni=None, access_code=None, **kw):
        """
        Acceso directo por QR personalizado:
        /my/studies/direct/<dni>/<access_code>
        Redirige directamente al PACS usando public_studies_view.
        """
        params = {
            'dni': dni or '',
            'access_code': access_code or ''
        }
        redirect_url = f"/my/studies?dni={params['dni']}&access_code={params['access_code']}&source=qr_personalized"
        _logger.info(f"[QR_PERSONALIZED] Redirecting to: {redirect_url}")
        return request.redirect(redirect_url)
    
    @http.route(['/my/studies', '/estudios'], type='http', auth='public', website=True, sitemap=False, methods=['GET', 'POST'], csrf=False)
    def public_studies_form(self, **kw):
        """
        Muestra el formulario público de consulta de estudios
        Similar a la ruta '/' en Flask (app.py línea 24)
        """
        _logger.info(f"[FORM] Called - Method: {request.httprequest.method}, Params: {kw}")
        
        # Si recibimos un POST aquí (formulario antiguo o acceso directo), lo procesamos
        if request.httprequest.method == 'POST':
            _logger.info(f"[FORM] POST detected, calling public_studies_view")
            return self.public_studies_view(**kw)

        dni_kw = kw.get('dni')
        code_kw = kw.get('access_code') or kw.get('code')
        source_kw = kw.get('source')
        _logger.info(f"[FORM] GET - DNI: {dni_kw}, Code: {code_kw}, Source: {source_kw}")
        
        if dni_kw and code_kw:
            _logger.info(f"[FORM] DNI and Code present, calling public_studies_view")
            return self.public_studies_view(**kw)

        values = {
            'error': kw.get('error'),
            'success': kw.get('success'),
            'dni': kw.get('dni', ''),
            'code': kw.get('code', ''),
            'source': kw.get('source', 'manual'),
        }
        
        return request.render('medical_portal.portal_studies_clean', values)
    
    @http.route('/my/studies/view',
                type='http',
                auth='public',
                website=True,
                methods=['GET', 'POST'],
                csrf=False)
    def public_studies_view(self, **post):
        """
        GET o POST → procesa DNI + code y redirige al PACS
        """
        is_ajax = post.get('ajax') or request.params.get('ajax')
        
        dni = (post.get('dni')
               or request.params.get('dni')
               or '').strip()

        code = (post.get('access_code')
                or request.params.get('access_code')
                or '').strip()

        # Determinar origen del acceso
        access_source = (post.get('source') or request.params.get('source'))

        _logger.info(f"[VIEW] Method: {request.httprequest.method}, DNI: {dni}, Code: {code}, Source: {access_source}")
        _logger.info(f"[VIEW] POST params: {post}")
        _logger.info(f"[VIEW] REQUEST params: {dict(request.params)}")

        if not access_source:
            # Si no viene explícito el origen:
            # 1. Si es GET y tiene datos completos -> Es un link directo (QR Personalizado antiguo o bookmark)
            # 2. Si es POST -> Es manual (el form trae el hidden, pero por seguridad fallback a manual)
            if request.httprequest.method == 'GET' and dni and code:
                access_source = 'qr_personalized'
            else:
                access_source = 'manual'
        
        _logger.info(f"[VIEW] FINAL access_source: {access_source}")

        def return_json(data):
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )

        # Detectar usuario logueado para logs
        partner_id = None
        if not request.env.user._is_public():
            partner_id = request.env.user.partner_id.id
        
        AccessLog = request.env['medical.study.access.log'].sudo()
        
        if not dni:
            error_msg = 'Por favor ingrese su DNI'
            _logger.info(f"[ERROR_LOG] access_source: {access_source}, error: {error_msg}")
            AccessLog.create({
                'log_type': 'public_access',
                'dni': dni,
                'access_code': code,
                'access_source': access_source,
                'partner_id': partner_id,
                'success': False,
                'error_message': error_msg,
            })
            if is_ajax: return return_json({'success': False, 'error': error_msg})
            return request.redirect('/my/studies?error=Por+favor+ingrese+su+DNI')

        if not code:
            error_msg = 'Por favor ingrese el código de estudio'
            AccessLog.create({
                'log_type': 'public_access',
                'dni': dni,
                'access_code': code,
                'access_source': access_source,
                'partner_id': partner_id,
                'success': False,
                'error_message': error_msg,
            })
            if is_ajax: return return_json({'success': False, 'error': error_msg})
            return request.redirect('/my/studies?error=Por+favor+ingrese+el+código+de+estudio')

        if not dni.isdigit() or not (7 <= len(dni) <= 8):
            error_msg = 'El DNI debe tener entre 7 y 8 dígitos'
            AccessLog.create({
                'log_type': 'public_access',
                'dni': dni,
                'access_code': code,
                'access_source': access_source,
                'partner_id': partner_id,
                'success': False,
                'error_message': error_msg,
            })
            if is_ajax: return return_json({'success': False, 'error': error_msg})
            return request.redirect('/my/studies?error=El+DNI+debe+tener+entre+7+y+8+dígitos')

        global_code = request.env['ir.config_parameter'].sudo().get_param('medical_portal.access_code')
        if global_code:
            global_code = global_code.strip()

        if not global_code or (code.lower() != global_code.lower()):
            error_msg = 'Código de estudio inválido'
            AccessLog.create({
                'log_type': 'public_access',
                'dni': dni,
                'access_code': code,
                'access_source': access_source,
                'partner_id': partner_id,
                'success': False,
                'error_message': error_msg,
            })
            if is_ajax: return return_json({'success': False, 'error': error_msg})
            return request.redirect('/my/studies?error=Código+de+estudio+inválido')

        PacsConnector = request.env['pacs.connector'].sudo()
        _logger.info(f"[SUCCESS] Calling generate_study_token with access_source: {access_source}")
        result = PacsConnector.generate_study_token(dni, log_access=True, access_source=access_source, partner_id=partner_id)

        if result['success']:
            # FORCE: Construir siempre la URL externa manualmente para evitar errores de ruta relativa
            token = result.get('token')
            if not token and 'urlToken=' in result.get('url', ''):
                token = result['url'].split('urlToken=')[-1]
            
            pacs_url = f"https://pacs.hospitalprivadosalta.ar/portal/?urlToken={token}"
            
            _logger.info(f"🚀 Redireccionando a: {pacs_url}")
            
            if is_ajax:
                return return_json({'success': True, 'url': pacs_url})
            
            # Si es GET (QR Personalizado o Redirección interna), usar la lógica original que funcionaba
            if request.httprequest.method == 'GET':
                 response = request.make_response('', status=303)
                 response.headers['Location'] = pacs_url
                 return response

            # POST (Formulario con target="_blank")
            # Retornamos HTML que:
            # 1. Actualiza la ventana padre (opener) con success=1
            # 2. Redirige la ventana actual al PACS
            return request.make_response(f"""
                <html>
                <head><title>Redirigiendo...</title></head>
                <body>
                    <p>Redirigiendo al sistema de imágenes...</p>
                    <script>
                        try {{
                            if (window.opener && !window.opener.closed) {{
                                window.opener.location.href = "/my/studies?success=1&dni={dni}";
                            }}
                        }} catch(e) {{ console.error(e); }}
                        
                        window.location.href = "{pacs_url}";
                    </script>
                </body>
                </html>
            """)

        if is_ajax:
            return return_json({'success': False, 'error': result.get('error', 'Error desconocido')})

        # Error handling for POST target="_blank"
        # Actualizar padre con error y cerrar ventana actual
        error_msg = result.get('error', 'Error')
        import urllib.parse
        error_encoded = urllib.parse.quote_plus(error_msg)
        
        return request.make_response(f"""
            <html>
            <head><title>Error</title></head>
            <body>
                <script>
                    try {{
                        if (window.opener && !window.opener.closed) {{
                            window.opener.location.href = "/my/studies?error={error_encoded}";
                        }}
                    }} catch(e) {{ console.error(e); }}
                    window.close();
                </script>
                <div style="padding: 20px; font-family: sans-serif; text-align: center;">
                    <p style="color: red;">{error_msg}</p>
                    <button onclick="window.close()">Cerrar</button>
                </div>
            </body>
            </html>
        """)
    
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
