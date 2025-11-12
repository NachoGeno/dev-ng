# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.addons.auth_signup.controllers.main import AuthSignupHome
from odoo.exceptions import UserError
import logging
import werkzeug

_logger = logging.getLogger(__name__)


class MedicalPortalAuth(AuthSignupHome):
    """
    Extiende el controlador de signup para agregar flujos de registro
    específicos para pacientes y médicos
    """
    
    @http.route('/medical/register/patient', type='http', auth='public', website=True, sitemap=False)
    def register_patient_form(self, **kw):
        """
        Formulario de registro para pacientes
        Fase 1: DNI + DNI confirmación
        """
        values = {
            'error': kw.get('error'),
            'success': kw.get('success'),
        }
        
        return request.render('medical_portal.portal_patient_register', values)
    
    @http.route('/medical/register/patient/step2', type='http', auth='public', website=True, methods=['POST'], csrf=True)
    def register_patient_step2(self, **post):
        """
        Paso 2 del registro de paciente: Validar DNI y mostrar formulario de datos
        """
        dni = post.get('dni', '').strip()
        dni_confirm = post.get('dni_confirm', '').strip()
        
        # Validaciones
        if not dni or not dni_confirm:
            return request.redirect('/medical/register/patient?error=Por+favor+complete+ambos+campos+de+DNI')
        
        if dni != dni_confirm:
            return request.redirect('/medical/register/patient?error=Los+DNI+no+coinciden')
        
        # Validar formato DNI (7-8 dígitos)
        if not dni.isdigit() or not (7 <= len(dni) <= 8):
            return request.redirect('/medical/register/patient?error=El+DNI+debe+tener+entre+7+y+8+dígitos')
        
        # Verificar si el DNI ya existe
        existing_partner = request.env['res.partner'].sudo().search([('dni', '=', dni)], limit=1)
        
        if existing_partner:
            # Si ya existe pero no tiene usuario, permitir crear cuenta
            if not existing_partner.user_ids:
                values = {
                    'dni': dni,
                    'existing_partner': existing_partner,
                    'name': existing_partner.name,
                    'email': existing_partner.email,
                    'phone': existing_partner.phone,
                }
                return request.render('medical_portal.register_patient_step2', values)
            else:
                return request.redirect('/medical/register/patient?error=Ya+existe+una+cuenta+con+este+DNI')
        
        # DNI nuevo, mostrar formulario completo
        values = {
            'dni': dni,
            'existing_partner': False,
        }
        
        return request.render('medical_portal.register_patient_step2', values)
    
    @http.route('/medical/register/patient/create', type='http', auth='public', website=True, methods=['POST'], csrf=True)
    def register_patient_create(self, **post):
        """
        Crear cuenta de paciente
        """
        dni = post.get('dni', '').strip()
        name = post.get('name', '').strip()
        email = post.get('email', '').strip()
        phone = post.get('phone', '').strip()
        birthdate = post.get('birthdate', '')
        gender = post.get('gender', '')
        
        # Validaciones
        if not dni or not name:
            return request.redirect('/medical/register/patient?error=DNI+y+nombre+son+requeridos')
        
        if not email and not phone:
            return request.redirect('/medical/register/patient?error=Debe+proporcionar+email+o+teléfono')
        
        # Validar formato email si se proporciona
        if email:
            import re
            if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
                return request.redirect('/medical/register/patient?error=Email+no+válido')
        
        try:
            # Buscar o crear partner
            Partner = request.env['res.partner'].sudo()
            existing_partner = Partner.search([('dni', '=', dni)], limit=1)
            
            if existing_partner and existing_partner.user_ids:
                return request.redirect('/medical/register/patient?error=Ya+existe+una+cuenta+con+este+DNI')
            
            # Preparar valores del partner
            partner_values = {
                'name': name,
                'dni': dni,
                'email': email,
                'phone': phone,
                'is_patient': True,
            }
            
            if birthdate:
                partner_values['birthdate'] = birthdate
            
            if gender:
                partner_values['gender'] = gender
            
            # Crear o actualizar partner
            if existing_partner:
                existing_partner.write(partner_values)
                partner = existing_partner
                _logger.info(f"✅ Partner actualizado para paciente: {name} (DNI: {dni})")
            else:
                partner = Partner.create(partner_values)
                _logger.info(f"✅ Nuevo partner creado para paciente: {name} (DNI: {dni})")
            
            # Crear usuario portal
            login = email or f"patient_{dni}@portal.local"
            
            User = request.env['res.users'].sudo()
            portal_group = request.env.ref('base.group_portal')
            
            # Crear usuario
            user_values = {
                'partner_id': partner.id,
                'login': login,
                'name': name,
                'groups_id': [(6, 0, [portal_group.id])],
                'share': True,
            }
            
            user = User.create(user_values)
            
            # Preparar signup token
            partner.signup_prepare()
            
            # Obtener URL de activación
            db = request.env.cr.dbname
            signup_url = partner.with_context(signup_force_type_in_url='', lang=partner.lang)._get_signup_url_for_action()[partner.id]
            
            # Si hay email, enviar magic link
            if email:
                # Enviar email de bienvenida con magic link
                template = request.env.ref('medical_portal.mail_template_patient_welcome', raise_if_not_found=False)
                if template:
                    template.sudo().with_context(
                        dbname=db,
                        signup_url=signup_url,
                        lang=partner.lang
                    ).send_mail(partner.id, force_send=True)
                    
                    _logger.info(f"📧 Email de bienvenida enviado a: {email}")
                    
                    return request.render('medical_portal.register_success', {
                        'email': email,
                        'message': f'Se ha enviado un enlace de activación a {email}',
                        'patient': partner,
                    })
            
            # Si no hay email, mostrar información de acceso
            return request.render('medical_portal.register_success', {
                'login': login,
                'message': 'Su cuenta ha sido creada exitosamente',
                'patient': partner,
                'no_email': True,
            })
            
        except Exception as e:
            _logger.error(f"Error al crear cuenta de paciente: {e}")
            return request.redirect('/medical/register/patient?error=Error+al+crear+la+cuenta')
    
    @http.route('/medical/register/doctor', type='http', auth='public', website=True, sitemap=False)
    def register_doctor_form(self, **kw):
        """
        Formulario de registro para médicos
        """
        values = {
            'error': kw.get('error'),
            'success': kw.get('success'),
        }
        
        return request.render('medical_portal.portal_doctor_register', values)
    
    @http.route('/medical/register/doctor/create', type='http', auth='public', website=True, methods=['POST'], csrf=True)
    def register_doctor_create(self, **post):
        """
        Crear cuenta de médico
        """
        name = post.get('name', '').strip()
        dni = post.get('dni', '').strip()
        email = post.get('email', '').strip()
        phone = post.get('phone', '').strip()
        specialization = post.get('specialization', '').strip()
        license_number = post.get('license_number', '').strip()
        
        # Validaciones
        if not name or not dni or not email:
            return request.redirect('/medical/register/doctor?error=Nombre,+DNI+y+email+son+requeridos')
        
        # Validar formato DNI
        if not dni.isdigit() or not (7 <= len(dni) <= 8):
            return request.redirect('/medical/register/doctor?error=El+DNI+debe+tener+entre+7+y+8+dígitos')
        
        # Validar formato email
        import re
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            return request.redirect('/medical/register/doctor?error=Email+no+válido')
        
        try:
            # Verificar DNI único
            Partner = request.env['res.partner'].sudo()
            existing_partner = Partner.search([('dni', '=', dni)], limit=1)
            
            if existing_partner:
                return request.redirect('/medical/register/doctor?error=Ya+existe+un+registro+con+este+DNI')
            
            # Crear partner médico
            partner_values = {
                'name': f"Dr. {name}" if not name.startswith('Dr.') else name,
                'dni': dni,
                'email': email,
                'phone': phone,
                'is_doctor': True,
                'comment': f"Especialización: {specialization}\nMatrícula: {license_number}" if specialization or license_number else False,
            }
            
            partner = Partner.create(partner_values)
            _logger.info(f"✅ Nuevo médico registrado: {partner.name} (DNI: {dni})")
            
            # Crear usuario portal
            User = request.env['res.users'].sudo()
            portal_group = request.env.ref('base.group_portal')
            
            user_values = {
                'partner_id': partner.id,
                'login': email,
                'name': partner.name,
                'groups_id': [(6, 0, [portal_group.id])],
                'share': True,
            }
            
            user = User.create(user_values)
            
            # Preparar signup token
            partner.signup_prepare()
            
            # Obtener URL de activación
            db = request.env.cr.dbname
            signup_url = partner.with_context(signup_force_type_in_url='', lang=partner.lang)._get_signup_url_for_action()[partner.id]
            
            # Enviar email de bienvenida
            template = request.env.ref('medical_portal.mail_template_doctor_welcome', raise_if_not_found=False)
            if template:
                template.sudo().with_context(
                    dbname=db,
                    signup_url=signup_url,
                    lang=partner.lang
                ).send_mail(partner.id, force_send=True)
                
                _logger.info(f"📧 Email de bienvenida enviado al médico: {email}")
            
            # Notificar al administrador para aprobación
            admin_template = request.env.ref('medical_portal.mail_template_doctor_pending_approval', raise_if_not_found=False)
            if admin_template:
                admin_users = request.env['res.users'].sudo().search([
                    ('groups_id', 'in', request.env.ref('base.group_system').id)
                ], limit=1)
                
                if admin_users:
                    admin_template.sudo().send_mail(admin_users[0].partner_id.id, 
                                                   email_values={'email_to': admin_users[0].email})
            
            return request.render('medical_portal.register_doctor_success', {
                'doctor': partner,
                'email': email,
                'message': 'Su solicitud de registro ha sido recibida. Un administrador revisará y aprobará su cuenta.',
            })
            
        except Exception as e:
            _logger.error(f"Error al crear cuenta de médico: {e}")
            return request.redirect('/medical/register/doctor?error=Error+al+crear+la+cuenta')
    
    @http.route('/medical/magic-link/<string:token>', type='http', auth='public', website=True)
    def magic_link_login(self, token, **kw):
        """
        Procesar magic link de acceso
        """
        try:
            # Buscar partner con este token
            Partner = request.env['res.partner'].sudo()
            partner = Partner.search([('signup_token', '=', token)], limit=1)
            
            if not partner:
                return request.redirect('/web/login?error=Enlace+inválido+o+expirado')
            
            # Verificar que el token no haya expirado
            if partner.signup_expiration and partner.signup_expiration < request.env.cr.now():
                return request.redirect('/web/login?error=Enlace+expirado')
            
            # Obtener o crear usuario
            user = partner.user_ids[0] if partner.user_ids else None
            
            if not user:
                return request.redirect('/web/login?error=Usuario+no+encontrado')
            
            # Auto-login
            request.session.authenticate(request.db, user.login, token)
            
            # Limpiar token después de usar
            partner.signup_token = False
            partner.signup_expiration = False
            
            # Redirigir según tipo de usuario
            if partner.is_patient:
                return request.redirect('/my/patient/dashboard')
            elif partner.is_doctor:
                return request.redirect('/my/doctor/dashboard')
            else:
                return request.redirect('/my')
                
        except Exception as e:
            _logger.error(f"Error en magic link: {e}")
            return request.redirect('/web/login?error=Error+al+procesar+enlace')
    
    @http.route('/medical/request-magic-link', type='http', auth='public', website=True)
    def request_magic_link_form(self, **kw):
        """
        Formulario para solicitar magic link
        """
        values = {
            'error': kw.get('error'),
            'success': kw.get('success'),
        }
        
        return request.render('medical_portal.request_magic_link', values)
    
    @http.route('/medical/send-magic-link', type='http', auth='public', website=True, methods=['POST'], csrf=True)
    def send_magic_link(self, **post):
        """
        Enviar magic link por email
        """
        email = post.get('email', '').strip()
        
        if not email:
            return request.redirect('/medical/request-magic-link?error=Por+favor+ingrese+su+email')
        
        # Buscar partner con este email
        Partner = request.env['res.partner'].sudo()
        partner = Partner.search([
            ('email', '=', email),
            '|',
            ('is_patient', '=', True),
            ('is_doctor', '=', True)
        ], limit=1)
        
        if not partner:
            # Por seguridad, no revelar si el email existe o no
            return request.render('medical_portal.magic_link_sent', {
                'email': email,
                'message': 'Si su email está registrado, recibirá un enlace de acceso en breve.'
            })
        
        # Generar nuevo token
        partner.signup_prepare()
        
        # Enviar email con magic link
        template_ref = 'medical_portal.mail_template_patient_magic_link' if partner.is_patient else 'medical_portal.mail_template_doctor_magic_link'
        template = request.env.ref(template_ref, raise_if_not_found=False)
        
        if template:
            db = request.env.cr.dbname
            signup_url = partner.with_context(signup_force_type_in_url='', lang=partner.lang)._get_signup_url_for_action()[partner.id]
            
            template.sudo().with_context(
                dbname=db,
                signup_url=signup_url,
                lang=partner.lang
            ).send_mail(partner.id, force_send=True)
            
            _logger.info(f"📧 Magic link enviado a: {email}")
        
        return request.render('medical_portal.magic_link_sent', {
            'email': email,
            'message': 'Se ha enviado un enlace de acceso a su correo electrónico.'
        })
