# -*- coding: utf-8 -*-
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import AccessError, UserError
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


class AppointmentPortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'appointment_count' in counters:
            partner = request.env.user.partner_id
            values['appointment_count'] = request.env['medical.appointment'].search_count([
                ('patient_id', '=', partner.id)
            ]) if partner else 0
        return values

    @http.route(['/my/turnos', '/my/turnos/page/<int:page>'], type='http', auth="user", website=True)
    def portal_my_appointments(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        """Lista de turnos del paciente"""
        values = self._prepare_portal_layout_values()
        Appointment = request.env['medical.appointment']
        partner = request.env.user.partner_id

        domain = [('patient_id', '=', partner.id)]

        searchbar_sortings = {
            'date': {'label': _('Fecha'), 'order': 'appointment_date desc, appointment_time desc'},
            'doctor': {'label': _('Médico'), 'order': 'doctor_id'},
            'state': {'label': _('Estado'), 'order': 'state'},
        }

        if not sortby:
            sortby = 'date'
        order = searchbar_sortings[sortby]['order']

        if date_begin and date_end:
            domain += [('appointment_date', '>', date_begin), ('appointment_date', '<=', date_end)]

        appointment_count = Appointment.search_count(domain)
        pager = portal_pager(
            url="/my/turnos",
            url_args={'date_begin': date_begin, 'date_end': date_end, 'sortby': sortby},
            total=appointment_count,
            page=page,
            step=self._items_per_page
        )

        appointments = Appointment.search(domain, order=order, limit=self._items_per_page, offset=pager['offset'])

        values.update({
            'date': date_begin,
            'appointments': appointments,
            'page_name': 'appointment',
            'pager': pager,
            'default_url': '/my/turnos',
            'searchbar_sortings': searchbar_sortings,
            'sortby': sortby,
        })
        return request.render("medical_appointment_portal.portal_my_appointments", values)

    @http.route(['/my/turnos/<int:appointment_id>'], type='http', auth="user", website=True)
    def portal_appointment_detail(self, appointment_id, access_token=None, **kw):
        """Detalle de un turno"""
        try:
            appointment_sudo = self._document_check_access('medical.appointment', appointment_id, access_token)
        except (AccessError, UserError):
            return request.redirect('/my')

        values = {
            'appointment': appointment_sudo,
            'page_name': 'appointment',
        }
        return request.render("medical_appointment_portal.portal_appointment_detail", values)

    @http.route(['/turnos/agendas'], type='http', auth="public", website=True)
    def appointment_booking_page(self, **kw):
        """Página principal de reserva de turnos"""
        Specialty = request.env['medical.specialty'].sudo()
        
        values = {
            'specialties': Specialty.search([]),
            'page_name': 'appointment_booking',
        }
        return request.render("medical_appointment_portal.appointment_booking_page", values)

    @http.route(['/appointment/search'], type='json', auth="public", website=True)
    def search_available_appointments(self, specialty_id=None, doctor_id=None, date_from=None, date_to=None, **kw):
        """Buscar turnos disponibles (JSON)"""
        Appointment = request.env['medical.appointment'].sudo()
        
        domain = [('state', '=', 'available')]
        
        if specialty_id:
            domain.append(('doctor_id.specialty_ids', 'in', [int(specialty_id)]))
        
        if doctor_id:
            domain.append(('doctor_id', '=', int(doctor_id)))
        
        if date_from:
            domain.append(('appointment_date', '>=', date_from))
        
        if date_to:
            domain.append(('appointment_date', '<=', date_to))
        
        appointments = Appointment.search(domain, order='appointment_date, appointment_time', limit=100)
        
        result = []
        for apt in appointments:
            result.append({
                'id': apt.id,
                'date': apt.appointment_date.strftime('%Y-%m-%d'),
                'time': apt.appointment_time,
                'time_display': '%02d:%02d' % (int(apt.appointment_time), int((apt.appointment_time % 1) * 60)),
                'doctor_id': apt.doctor_id.id,
                'doctor_name': apt.doctor_id.name,
                'specialty': apt.doctor_id.specialty_ids[0].name if apt.doctor_id.specialty_ids else '',
                'location': apt.location_id.name if apt.location_id else '',
            })
        
        return result

    @http.route(['/appointment/doctors'], type='json', auth="public", website=True)
    def get_doctors_by_specialty(self, specialty_id, **kw):
        """Obtener médicos por especialidad (JSON)"""
        Partner = request.env['res.partner'].sudo()
        
        doctors = Partner.search([
            ('is_doctor', '=', True),
            ('specialty_ids', 'in', [int(specialty_id)])
        ])
        
        result = []
        for doctor in doctors:
            result.append({
                'id': doctor.id,
                'name': doctor.name,
            })
        
        return result

    @http.route(['/appointment/reserve'], type='json', auth="user", website=True)
    def reserve_appointment(self, appointment_id, **kw):
        """Reservar un turno (JSON)"""
        Appointment = request.env['medical.appointment'].sudo()
        partner = request.env.user.partner_id
        
        appointment = Appointment.browse(int(appointment_id))
        
        if not appointment.exists():
            return {'error': 'Turno no encontrado'}
        
        if appointment.state != 'available':
            return {'error': 'El turno ya no está disponible'}
        
        try:
            appointment.write({
                'patient_id': partner.id,
                'state': 'reserved',
            })
            
            # Enviar email de confirmación
            template = request.env.ref('medical_appointment_portal.mail_template_appointment_confirmation', raise_if_not_found=False)
            if template:
                template.sudo().send_mail(appointment.id, force_send=True)
            
            return {
                'success': True,
                'appointment_id': appointment.id,
                'message': 'Turno reservado exitosamente. Recibirás un email de confirmación.'
            }
        except Exception as e:
            return {'error': str(e)}

    @http.route(['/my/turnos/cancel/<int:appointment_id>'], type='http', auth="user", website=True, methods=['POST'])
    def cancel_appointment(self, appointment_id, **kw):
        """Cancelar un turno"""
        try:
            appointment_sudo = self._document_check_access('medical.appointment', appointment_id)
        except (AccessError, UserError):
            return request.redirect('/my')
        
        if appointment_sudo.state in ['reserved', 'confirmed']:
            appointment_sudo.action_cancel()
        
        return request.redirect('/my/turnos')
