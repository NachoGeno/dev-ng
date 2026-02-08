from odoo import http, fields
from odoo.http import request
from odoo.exceptions import UserError
import base64
import re
import logging

_logger = logging.getLogger(__name__)


class MaintenanceEquipmentQRController(http.Controller):

    @http.route('/maintenance/equipment/<int:equipment_id>/request', type='http', auth='public', website=True)
    def request_form(self, equipment_id, **kwargs):
        """Formulario para crear solicitud de mantenimiento (requiere login)"""
        equipment = request.env['maintenance.equipment'].sudo().browse(equipment_id)
        if not equipment.exists():
            return request.not_found()
        
        # Si no está logueado, redirigir a página de login/registro personalizada
        if request.env.user._is_public():
            return request.redirect(f'/maintenance/equipment/{equipment_id}/auth?redirect=/maintenance/equipment/{equipment_id}/request')
        
        user = request.env.user
        values = {
            'equipment': equipment,
            'user': user,
            'success': kwargs.get('success'),
            'error': kwargs.get('error'),
        }
        return request.render('maintenance_equipment_qr.request_form_template', values)

    @http.route('/maintenance/equipment/<int:equipment_id>/auth', type='http', auth='public', website=True)
    def auth_page(self, equipment_id, **kwargs):
        """Página de login/registro para mantenimiento"""
        equipment = request.env['maintenance.equipment'].sudo().browse(equipment_id)
        if not equipment.exists():
            return request.not_found()
        
        # Si ya está logueado, redirigir al formulario
        if not request.env.user._is_public():
            return request.redirect(f'/maintenance/equipment/{equipment_id}/request')
        
        values = {
            'equipment': equipment,
            'redirect_url': kwargs.get('redirect', f'/maintenance/equipment/{equipment_id}/request'),
            'error': kwargs.get('error'),
            'success': kwargs.get('success'),
        }
        return request.render('maintenance_equipment_qr.auth_page_template', values)

    @http.route('/maintenance/equipment/<int:equipment_id>/register', type='http', auth='public', website=True, methods=['POST'], csrf=True)
    def register_user(self, equipment_id, **kwargs):
        """Registrar nuevo usuario con validación de DNI"""
        equipment = request.env['maintenance.equipment'].sudo().browse(equipment_id)
        if not equipment.exists():
            return request.not_found()
        
        name = kwargs.get('name', '').strip()
        email = kwargs.get('email', '').strip()
        dni = kwargs.get('dni', '').strip()
        password = kwargs.get('password', '').strip()
        phone = kwargs.get('phone', '').strip()
        
        # Validaciones
        if not name or not email or not dni or not password:
            return request.redirect(f'/maintenance/equipment/{equipment_id}/auth?error=campos_requeridos')
        
        # Validar formato de email
        if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            return request.redirect(f'/maintenance/equipment/{equipment_id}/auth?error=email_invalido')
        
        # Validar que el DNI no exista
        existing_partner = request.env['res.partner'].sudo().search([('vat', '=', dni)], limit=1)
        if existing_partner:
            return request.redirect(f'/maintenance/equipment/{equipment_id}/auth?error=dni_existente')
        
        # Validar que el email no exista
        existing_user = request.env['res.users'].sudo().search([('login', '=', email)], limit=1)
        if existing_user:
            return request.redirect(f'/maintenance/equipment/{equipment_id}/auth?error=email_existente')
        
        try:
            # Obtener el grupo portal
            portal_group = request.env.ref('base.group_portal')
            
            # Crear partner primero
            partner_vals = {
                'name': name,
                'email': email,
                'phone': phone,
                'vat': dni,
            }
            new_partner = request.env['res.partner'].sudo().create(partner_vals)
            _logger.info(f"Partner creado: {new_partner.name} (ID: {new_partner.id})")
            
            # Crear usuario usando el template de portal (ref: base.template_portal_user_id)
            # Este template tiene solo el grupo portal, por lo que no consume licencia
            template_user = request.env.ref('base.template_portal_user_id', raise_if_not_found=False)
            
            if template_user:
                # Crear usuario basado en el template de portal
                new_user = template_user.sudo().with_context(no_reset_password=True).copy({
                    'name': name,
                    'login': email,
                    'email': email,
                    'password': password,
                    'partner_id': new_partner.id,
                    'active': True,
                })
            else:
                # Fallback: crear usuario y asignar grupo portal manualmente
                new_user = request.env['res.users'].sudo().with_context(no_reset_password=True).create({
                    'name': name,
                    'login': email,
                    'email': email,
                    'password': password,
                    'partner_id': new_partner.id,
                    'groups_id': [(6, 0, [portal_group.id])],
                })
            
            _logger.info(f"Usuario portal creado: {new_user.login} (ID: {new_user.id}, share: {new_user.share})")
            
            # Redirigir al login con mensaje de éxito
            redirect_url = f'/maintenance/equipment/{equipment_id}/request'
            return request.redirect(f'/maintenance/equipment/{equipment_id}/auth?success=cuenta_creada&redirect={redirect_url}')
            
        except Exception as e:
            _logger.error(f"Error al crear usuario: {str(e)}", exc_info=True)
            # Mostrar error específico para debugging
            error_msg = str(e).replace(' ', '_').replace("'", "")[:50]
            return request.redirect(f'/maintenance/equipment/{equipment_id}/auth?error=registro_fallido&detail={error_msg}')

    @http.route('/maintenance/equipment/<int:equipment_id>/request/submit', type='http', auth='user', website=True, methods=['POST'], csrf=True)
    def submit_request(self, equipment_id, **kwargs):
        """Procesa el formulario y crea la solicitud de mantenimiento"""
        equipment = request.env['maintenance.equipment'].sudo().browse(equipment_id)
        if not equipment.exists():
            return request.not_found()
        
        user = request.env.user
        
        description = kwargs.get('description', '').strip()
        priority = kwargs.get('priority', 'normal')
        phone = kwargs.get('phone', '').strip()
        email = kwargs.get('email', '').strip()
        
        if not description:
            return request.redirect(f'/maintenance/equipment/{equipment_id}/request?error=description')
        
        request_vals = {
            'name': f"Solicitud - {equipment.name}",
            'equipment_id': equipment.id,
            'description': description,
            'priority_level': priority,
            'reporter_user_id': user.id,
            'reporter_phone': phone,
            'reporter_email': email,
            'request_date': fields.Date.today(),
            'maintenance_team_id': equipment.maintenance_team_id.id if equipment.maintenance_team_id else False,
            'created_from_qr': True,
        }
        
        maintenance_request = request.env['maintenance.request'].sudo().create(request_vals)
        
        uploaded_files = request.httprequest.files.getlist('photos')
        if uploaded_files:
            attachments = []
            for file in uploaded_files:
                if file and file.filename:
                    file_content = file.read()
                    if file_content:
                        attachment = request.env['ir.attachment'].sudo().create({
                            'name': file.filename,
                            'type': 'binary',
                            'datas': base64.b64encode(file_content),
                            'res_model': 'maintenance.request',
                            'res_id': maintenance_request.id,
                        })
                        attachments.append(attachment.id)
            
            if attachments:
                maintenance_request.sudo().write({
                    'attachment_ids': [(6, 0, attachments)]
                })
        
        return request.redirect(f'/maintenance/equipment/{equipment_id}/request?success=1')

    @http.route('/maintenance/equipment/<int:equipment_id>/qr/print', type='http', auth='user', website=True)
    def print_qr(self, equipment_id, **kwargs):
        """Página para imprimir el QR del equipo"""
        equipment = request.env['maintenance.equipment'].browse(equipment_id)
        if not equipment.exists():
            return request.not_found()
        
        values = {
            'equipment': equipment,
        }
        return request.render('maintenance_equipment_qr.qr_print_template', values)

    @http.route('/my/maintenance/attachment/<int:attachment_id>', type='http', auth='user', website=True)
    def portal_maintenance_attachment(self, attachment_id, download=False, **kwargs):
        """Servir attachments de solicitudes de mantenimiento para usuarios portal"""
        user = request.env.user
        attachment = request.env['ir.attachment'].sudo().browse(attachment_id)
        
        if not attachment.exists():
            return request.not_found()
        
        # Verificar que el attachment pertenece a una solicitud del usuario
        if attachment.res_model != 'maintenance.request':
            return request.not_found()
        
        maintenance_request = request.env['maintenance.request'].sudo().browse(attachment.res_id)
        if not maintenance_request.exists() or maintenance_request.reporter_user_id.id != user.id:
            return request.not_found()
        
        # Servir el archivo
        if download:
            return request.make_response(
                base64.b64decode(attachment.datas),
                headers=[
                    ('Content-Type', attachment.mimetype or 'application/octet-stream'),
                    ('Content-Disposition', f'attachment; filename="{attachment.name}"'),
                ]
            )
        else:
            return request.make_response(
                base64.b64decode(attachment.datas),
                headers=[
                    ('Content-Type', attachment.mimetype or 'image/png'),
                ]
            )
