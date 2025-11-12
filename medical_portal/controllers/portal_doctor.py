# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
import logging
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)


class PortalDoctor(http.Controller):
    """
    Controlador para el portal de médicos
    """
    
    @http.route(['/my/doctor', '/my/doctor/dashboard'], type='http', auth='user', website=True)
    def doctor_dashboard(self, **kw):
        """
        Dashboard principal del médico
        """
        partner = request.env.user.partner_id
        
        # Verificar que sea un médico
        if not partner.is_doctor:
            return request.redirect('/my')
        
        # Estadísticas del médico
        stats = self._get_doctor_statistics(partner)
        
        values = self._prepare_doctor_values(partner)
        values.update({
            'page_name': 'doctor_dashboard',
            'statistics': stats,
            'recent_patients': partner.authorized_patient_ids[:5],
        })
        
        return request.render('medical_portal.doctor_dashboard', values)
    
    @http.route('/my/doctor/patients', type='http', auth='user', website=True)
    def doctor_patients(self, search='', **kw):
        """
        Lista de pacientes autorizados
        """
        partner = request.env.user.partner_id
        
        if not partner.is_doctor:
            return request.redirect('/my')
        
        # Filtrar pacientes si hay búsqueda
        patients = partner.authorized_patient_ids
        if search:
            patients = patients.filtered(
                lambda p: search.lower() in p.name.lower() or 
                         (p.dni and search in p.dni)
            )
        
        values = self._prepare_doctor_values(partner)
        values.update({
            'page_name': 'doctor_patients',
            'patients': patients,
            'search': search,
            'total_patients': len(partner.authorized_patient_ids),
        })
        
        return request.render('medical_portal.doctor_patients', values)
    
    @http.route('/my/doctor/patient/<int:patient_id>', type='http', auth='user', website=True)
    def doctor_patient_detail(self, patient_id, **kw):
        """
        Detalle de un paciente específico
        """
        partner = request.env.user.partner_id
        
        if not partner.is_doctor:
            return request.redirect('/my')
        
        # Verificar que el paciente esté autorizado
        patient = request.env['res.partner'].sudo().browse(patient_id)
        
        if not patient.exists() or patient not in partner.authorized_patient_ids:
            return request.redirect('/my/doctor/patients?error=Paciente+no+autorizado')
        
        # Obtener logs de acceso del médico a este paciente
        access_logs = request.env['medical.study.access.log'].sudo().search([
            ('partner_id', '=', partner.id),
            ('dni', '=', patient.dni),
            ('log_type', '=', 'doctor_access')
        ], order='create_date desc', limit=10)
        
        values = self._prepare_doctor_values(partner)
        values.update({
            'page_name': 'doctor_patient_detail',
            'patient': patient,
            'access_logs': access_logs,
            'can_view_studies': bool(patient.dni),
        })
        
        return request.render('medical_portal.doctor_patient_detail', values)
    
    @http.route('/my/doctor/patient/<int:patient_id>/studies', type='http', auth='user', website=True)
    def doctor_view_patient_studies(self, patient_id, **kw):
        """
        Ver estudios de un paciente autorizado
        """
        partner = request.env.user.partner_id
        
        if not partner.is_doctor:
            return request.redirect('/my')
        
        # Verificar autorización
        patient = request.env['res.partner'].sudo().browse(patient_id)
        
        if not patient.exists() or patient not in partner.authorized_patient_ids:
            return request.redirect('/my/doctor/patients?error=No+autorizado+para+ver+estos+estudios')
        
        if not patient.dni:
            return request.redirect(f'/my/doctor/patient/{patient_id}?error=El+paciente+no+tiene+DNI+configurado')
        
        # Generar token PACS
        PacsConnector = request.env['pacs.connector']
        result = PacsConnector.generate_study_token(
            dni=patient.dni,
            partner_id=partner.id
        )
        
        if result['success']:
            _logger.info(f"✅ Dr. {partner.name} accedió a estudios de {patient.name} (DNI: {patient.dni})")
            
            # Crear log específico de acceso médico
            request.env['medical.study.access.log'].sudo().create({
                'partner_id': partner.id,
                'dni': patient.dni,
                'success': True,
                'log_type': 'doctor_access',
                'description': f'Dr. {partner.name} accedió a estudios de {patient.name}',
                'pacs_token': result['token'][:10] + '...' if len(result['token']) > 10 else result['token'],
                'pacs_url': result['url'],
                'response_time': result.get('response_time'),
            })
            
            return request.redirect(result['url'])
        else:
            error_msg = result.get('error', 'Error al acceder a los estudios')
            return request.redirect(f'/my/doctor/patient/{patient_id}?error={error_msg}')
    
    @http.route('/my/doctor/profile', type='http', auth='user', website=True)
    def doctor_profile(self, **kw):
        """
        Perfil del médico
        """
        partner = request.env.user.partner_id
        
        if not partner.is_doctor:
            return request.redirect('/my')
        
        values = self._prepare_doctor_values(partner)
        values.update({
            'page_name': 'doctor_profile',
            'countries': request.env['res.country'].sudo().search([]),
            'states': request.env['res.country.state'].sudo().search([]),
        })
        
        return request.render('medical_portal.doctor_profile', values)
    
    @http.route('/my/doctor/profile/save', type='http', auth='user', website=True, methods=['POST'], csrf=True)
    def save_doctor_profile(self, **post):
        """
        Guardar cambios en el perfil del médico
        """
        partner = request.env.user.partner_id
        
        if not partner.is_doctor:
            return request.redirect('/my')
        
        # Campos permitidos para actualización
        allowed_fields = ['name', 'email', 'phone', 'mobile', 'street', 'city', 'zip']
        
        values = {}
        for field in allowed_fields:
            if field in post and post[field]:
                values[field] = post[field]
        
        try:
            partner.write(values)
            return request.redirect('/my/doctor/profile?success=Perfil+actualizado+correctamente')
        except Exception as e:
            _logger.error(f"Error al actualizar perfil del médico: {e}")
            return request.redirect('/my/doctor/profile?error=Error+al+actualizar+perfil')
    
    @http.route('/my/doctor/access-logs', type='http', auth='user', website=True)
    def doctor_access_logs(self, **kw):
        """
        Ver historial de accesos del médico
        """
        partner = request.env.user.partner_id
        
        if not partner.is_doctor:
            return request.redirect('/my')
        
        # Obtener logs del médico
        logs = request.env['medical.study.access.log'].sudo().search([
            ('partner_id', '=', partner.id),
            ('log_type', 'in', ['doctor_access', 'authorization', 'revocation'])
        ], order='create_date desc', limit=100)
        
        values = self._prepare_doctor_values(partner)
        values.update({
            'page_name': 'doctor_logs',
            'access_logs': logs,
        })
        
        return request.render('medical_portal.doctor_access_logs', values)
    
    def _prepare_doctor_values(self, partner):
        """
        Preparar valores comunes para las vistas del médico
        """
        return {
            'partner': partner,
            'user': request.env.user,
            'is_doctor': True,
            'patient_count': len(partner.authorized_patient_ids),
            'error': request.params.get('error'),
            'success': request.params.get('success'),
        }
    
    def _get_doctor_statistics(self, doctor):
        """
        Obtener estadísticas del médico
        """
        AccessLog = request.env['medical.study.access.log'].sudo()
        
        # Accesos del último mes
        date_from = datetime.now() - timedelta(days=30)
        
        recent_logs = AccessLog.search([
            ('partner_id', '=', doctor.id),
            ('log_type', '=', 'doctor_access'),
            ('create_date', '>=', date_from)
        ])
        
        # Pacientes únicos accedidos
        unique_patients = set(recent_logs.mapped('dni'))
        
        # Accesos por semana
        weekly_access = {}
        for log in recent_logs:
            week = log.create_date.strftime('%Y-W%V')
            weekly_access[week] = weekly_access.get(week, 0) + 1
        
        return {
            'total_patients': len(doctor.authorized_patient_ids),
            'recent_accesses': len(recent_logs),
            'unique_patients_accessed': len(unique_patients),
            'weekly_access': weekly_access,
            'last_access': recent_logs[0].create_date if recent_logs else None,
        }
    
    @http.route('/my/doctor/patient-quick-search', type='json', auth='user')
    def patient_quick_search(self, query='', **kw):
        """
        Búsqueda rápida de pacientes autorizados (AJAX)
        """
        partner = request.env.user.partner_id
        
        if not partner.is_doctor:
            return {'error': 'No autorizado'}
        
        patients = partner.authorized_patient_ids
        
        if query:
            patients = patients.filtered(
                lambda p: query.lower() in p.name.lower() or 
                         (p.dni and query in p.dni) or
                         (p.email and query.lower() in p.email.lower())
            )[:10]  # Limitar a 10 resultados
        
        return {
            'success': True,
            'patients': [{
                'id': p.id,
                'name': p.name,
                'dni': p.dni or 'Sin DNI',
                'email': p.email,
                'phone': p.phone,
                'last_access': p.last_study_access.strftime('%d/%m/%Y') if p.last_study_access else 'Nunca',
            } for p in patients]
        }
    
    @http.route('/my/doctor/statistics', type='json', auth='user')
    def get_statistics_json(self, period='month', **kw):
        """
        Obtener estadísticas del médico en formato JSON (para gráficos)
        """
        partner = request.env.user.partner_id
        
        if not partner.is_doctor:
            return {'error': 'No autorizado'}
        
        AccessLog = request.env['medical.study.access.log'].sudo()
        
        # Determinar rango de fechas según período
        if period == 'week':
            date_from = datetime.now() - timedelta(days=7)
            group_by = 'day'
        elif period == 'month':
            date_from = datetime.now() - timedelta(days=30)
            group_by = 'day'
        elif period == 'year':
            date_from = datetime.now() - timedelta(days=365)
            group_by = 'month'
        else:
            date_from = datetime.now() - timedelta(days=30)
            group_by = 'day'
        
        # Obtener logs
        logs = AccessLog.search([
            ('partner_id', '=', partner.id),
            ('log_type', '=', 'doctor_access'),
            ('create_date', '>=', date_from)
        ])
        
        # Agrupar por período
        stats = {}
        for log in logs:
            if group_by == 'day':
                key = log.create_date.strftime('%Y-%m-%d')
            elif group_by == 'month':
                key = log.create_date.strftime('%Y-%m')
            else:
                key = log.create_date.strftime('%Y')
            
            if key not in stats:
                stats[key] = {
                    'accesses': 0,
                    'patients': set()
                }
            
            stats[key]['accesses'] += 1
            if log.dni:
                stats[key]['patients'].add(log.dni)
        
        # Convertir sets a conteos
        for key in stats:
            stats[key]['unique_patients'] = len(stats[key]['patients'])
            del stats[key]['patients']
        
        return {
            'success': True,
            'period': period,
            'group_by': group_by,
            'statistics': stats
        }
