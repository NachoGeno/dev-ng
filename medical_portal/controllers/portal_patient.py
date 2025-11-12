# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.exceptions import AccessError
import logging

_logger = logging.getLogger(__name__)


class PortalPatient(http.Controller):
    """
    Controlador para el portal de pacientes
    """
    
    @http.route(['/my/patient', '/my/patient/dashboard'], type='http', auth='user', website=True)
    def patient_dashboard(self, **kw):
        """
        Dashboard principal del paciente
        """
        partner = request.env.user.partner_id
        
        # Verificar que sea un paciente
        if not partner.is_patient:
            return request.redirect('/my')
        
        values = self._prepare_patient_values(partner)
        values.update({
            'page_name': 'patient_dashboard',
            'default_url': '/my/patient',
        })
        
        return request.render('medical_portal.patient_dashboard', values)
    
    @http.route('/my/patient/studies', type='http', auth='user', website=True)
    def patient_studies(self, action=None, **kw):
        """
        Vista de estudios del paciente
        """
        partner = request.env.user.partner_id
        
        # Verificar que sea un paciente
        if not partner.is_patient:
            return request.redirect('/my')
        
        # Procesar acciones
        if action == 'view':
            return self._view_patient_studies(partner)
        
        values = self._prepare_patient_values(partner)
        values.update({
            'page_name': 'patient_studies',
            'authorized_doctors': partner.authorized_doctor_ids,
            'can_view_studies': bool(partner.dni),
        })
        
        return request.render('medical_portal.patient_studies', values)
    
    @http.route('/my/patient/doctors', type='http', auth='user', website=True)
    def patient_doctors(self, **kw):
        """
        Gestión de médicos autorizados
        """
        partner = request.env.user.partner_id
        
        if not partner.is_patient:
            return request.redirect('/my')
        
        # Obtener médicos disponibles
        available_doctors = request.env['res.partner'].sudo().search([
            ('is_doctor', '=', True),
            ('id', 'not in', partner.authorized_doctor_ids.ids)
        ])
        
        values = self._prepare_patient_values(partner)
        values.update({
            'page_name': 'patient_doctors',
            'authorized_doctors': partner.authorized_doctor_ids,
            'available_doctors': available_doctors,
        })
        
        return request.render('medical_portal.patient_doctors', values)
    
    @http.route('/my/patient/authorize-doctor', type='http', auth='user', website=True, methods=['POST'], csrf=True)
    def authorize_doctor(self, doctor_id, **kw):
        """
        Autorizar a un médico para ver los estudios
        """
        partner = request.env.user.partner_id
        
        if not partner.is_patient:
            return request.redirect('/my')
        
        try:
            doctor_id = int(doctor_id)
            doctor = request.env['res.partner'].sudo().browse(doctor_id)
            
            if not doctor.exists() or not doctor.is_doctor:
                return request.redirect('/my/patient/doctors?error=Médico+no+válido')
            
            # Autorizar al médico
            partner.action_authorize_doctor(doctor_id)
            
            _logger.info(f"✅ Paciente {partner.name} autorizó al Dr. {doctor.name}")
            
            return request.redirect('/my/patient/doctors?success=Médico+autorizado+correctamente')
            
        except Exception as e:
            _logger.error(f"Error al autorizar médico: {e}")
            return request.redirect('/my/patient/doctors?error=Error+al+autorizar+médico')
    
    @http.route('/my/patient/revoke-doctor', type='http', auth='user', website=True, methods=['POST'], csrf=True)
    def revoke_doctor(self, doctor_id, **kw):
        """
        Revocar autorización de un médico
        """
        partner = request.env.user.partner_id
        
        if not partner.is_patient:
            return request.redirect('/my')
        
        try:
            doctor_id = int(doctor_id)
            doctor = request.env['res.partner'].sudo().browse(doctor_id)
            
            if not doctor.exists() or not doctor.is_doctor:
                return request.redirect('/my/patient/doctors?error=Médico+no+válido')
            
            # Revocar autorización
            partner.action_revoke_doctor(doctor_id)
            
            _logger.info(f"🚫 Paciente {partner.name} revocó acceso al Dr. {doctor.name}")
            
            return request.redirect('/my/patient/doctors?success=Autorización+revocada')
            
        except Exception as e:
            _logger.error(f"Error al revocar médico: {e}")
            return request.redirect('/my/patient/doctors?error=Error+al+revocar+autorización')
    
    @http.route('/my/patient/profile', type='http', auth='user', website=True)
    def patient_profile(self, **kw):
        """
        Perfil del paciente
        """
        partner = request.env.user.partner_id
        
        if not partner.is_patient:
            return request.redirect('/my')
        
        values = self._prepare_patient_values(partner)
        values.update({
            'page_name': 'patient_profile',
            'countries': request.env['res.country'].sudo().search([]),
            'states': request.env['res.country.state'].sudo().search([]),
        })
        
        return request.render('medical_portal.patient_profile', values)
    
    @http.route('/my/patient/profile/save', type='http', auth='user', website=True, methods=['POST'], csrf=True)
    def save_patient_profile(self, **post):
        """
        Guardar cambios en el perfil del paciente
        """
        partner = request.env.user.partner_id
        
        if not partner.is_patient:
            return request.redirect('/my')
        
        # Campos permitidos para actualización
        allowed_fields = ['name', 'email', 'phone', 'mobile', 'street', 'city', 
                         'zip', 'birthdate', 'gender']
        
        values = {}
        for field in allowed_fields:
            if field in post and post[field]:
                values[field] = post[field]
        
        # Validar DNI si se proporciona
        if 'dni' in post and post['dni']:
            dni = post['dni'].strip()
            if not partner.dni:  # Solo permitir establecer DNI si no lo tiene
                # Verificar que no exista otro partner con ese DNI
                existing = request.env['res.partner'].sudo().search([
                    ('dni', '=', dni),
                    ('id', '!=', partner.id)
                ])
                if existing:
                    return request.redirect('/my/patient/profile?error=DNI+ya+registrado')
                values['dni'] = dni
        
        try:
            partner.write(values)
            return request.redirect('/my/patient/profile?success=Perfil+actualizado+correctamente')
        except Exception as e:
            _logger.error(f"Error al actualizar perfil: {e}")
            return request.redirect('/my/patient/profile?error=Error+al+actualizar+perfil')
    
    @http.route('/my/patient/access-logs', type='http', auth='user', website=True)
    def patient_access_logs(self, **kw):
        """
        Ver historial de accesos a estudios
        """
        partner = request.env.user.partner_id
        
        if not partner.is_patient:
            return request.redirect('/my')
        
        # Obtener logs del paciente
        logs = request.env['medical.study.access.log'].sudo().search([
            ('partner_id', '=', partner.id)
        ], order='create_date desc', limit=100)
        
        values = self._prepare_patient_values(partner)
        values.update({
            'page_name': 'patient_logs',
            'access_logs': logs,
        })
        
        return request.render('medical_portal.patient_access_logs', values)
    
    def _view_patient_studies(self, partner):
        """
        Generar token y redirigir al PACS para ver estudios
        """
        if not partner.dni:
            return request.redirect('/my/patient/studies?error=DNI+no+configurado')
        
        # Generar token PACS
        PacsConnector = request.env['pacs.connector']
        result = PacsConnector.generate_study_token(
            dni=partner.dni,
            partner_id=partner.id
        )
        
        if result['success']:
            _logger.info(f"✅ Paciente {partner.name} accedió a sus estudios")
            
            # Actualizar última fecha de acceso
            partner.sudo().write({
                'last_study_access': request.env.cr.now()
            })
            
            return request.redirect(result['url'])
        else:
            error_msg = result.get('error', 'Error al acceder a los estudios')
            return request.redirect(f'/my/patient/studies?error={error_msg}')
    
    def _prepare_patient_values(self, partner):
        """
        Preparar valores comunes para las vistas del paciente
        """
        return {
            'partner': partner,
            'user': request.env.user,
            'is_patient': True,
            'access_count': partner.patient_access_count,
            'last_access': partner.last_study_access,
            'has_dni': bool(partner.dni),
            'error': request.params.get('error'),
            'success': request.params.get('success'),
        }
    
    @http.route('/my/patient/quick-access', type='json', auth='user')
    def quick_access_studies(self, **kw):
        """
        Acceso rápido a estudios vía AJAX
        """
        partner = request.env.user.partner_id
        
        if not partner.is_patient:
            return {'error': 'No autorizado'}
        
        if not partner.dni:
            return {'error': 'DNI no configurado'}
        
        # Generar token PACS
        PacsConnector = request.env['pacs.connector']
        result = PacsConnector.generate_study_token(
            dni=partner.dni,
            partner_id=partner.id
        )
        
        if result['success']:
            return {
                'success': True,
                'url': result['url'],
                'token': result['token'][:10] + '...',
                'response_time': result.get('response_time')
            }
        else:
            return {
                'success': False,
                'error': result.get('error', 'Error desconocido')
            }
    
    @http.route('/my/patient/doctor-search', type='json', auth='user')
    def search_doctors(self, query='', **kw):
        """
        Búsqueda de médicos para autorizar (AJAX)
        """
        partner = request.env.user.partner_id
        
        if not partner.is_patient:
            return {'error': 'No autorizado'}
        
        # Buscar médicos
        domain = [
            ('is_doctor', '=', True),
            ('id', 'not in', partner.authorized_doctor_ids.ids),
        ]
        
        if query:
            domain.append(('name', 'ilike', query))
        
        doctors = request.env['res.partner'].sudo().search(domain, limit=10)
        
        return {
            'success': True,
            'doctors': [{
                'id': d.id,
                'name': d.name,
                'email': d.email,
                'phone': d.phone,
            } for d in doctors]
        }
