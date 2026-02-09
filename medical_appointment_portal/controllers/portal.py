# -*- coding: utf-8 -*-
import re
from datetime import datetime, timedelta, date as date_type
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import AccessError, UserError
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


class AppointmentPortal(CustomerPortal):

    # ─── Portal Paciente (auth=user) ───────────────────────────────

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

    @http.route(['/my/turnos/cancel/<int:appointment_id>'], type='http', auth="user", website=True, methods=['POST'])
    def cancel_appointment(self, appointment_id, **kw):
        """Cancelar un turno (usuario logueado)"""
        try:
            appointment_sudo = self._document_check_access('medical.appointment', appointment_id)
        except (AccessError, UserError):
            return request.redirect('/my')

        if appointment_sudo.state in ['reserved', 'confirmed']:
            appointment_sudo.action_cancel()

        return request.redirect('/my/turnos')

    # ─── Booking Web Público (auth=public) ─────────────────────────

    @http.route(['/turnos/reservar'], type='http', auth="public", website=True)
    def appointment_booking_page(self, **kw):
        """Página principal de reserva de turnos"""
        Specialty = request.env['medical.specialty'].sudo()

        values = {
            'specialties': Specialty.search([('active', '=', True)]),
            'page_name': 'appointment_booking',
        }
        return request.render("medical_appointment_portal.appointment_booking_page", values)

    @http.route(['/appointment/doctors'], type='json', auth="public", website=True)
    def get_doctors_by_specialty(self, specialty_id, **kw):
        """Obtener médicos que tienen agenda activa para una especialidad"""
        Agenda = request.env['medical.agenda'].sudo()
        today = fields.Date.today()

        agendas = Agenda.search([
            ('specialty_id', '=', int(specialty_id)),
            ('active', '=', True),
            ('date_from', '<=', today),
            '|', ('date_to', '=', False), ('date_to', '>=', today),
        ])

        doctors = agendas.mapped('doctor_id')
        return [{'id': d.id, 'name': d.name} for d in doctors]

    @http.route(['/appointment/slots'], type='json', auth="public", website=True)
    def get_available_slots(self, doctor_id, date_str, **kw):
        """Calcular slots disponibles para un médico en una fecha dada.
        
        Lógica:
        1. Buscar agendas activas del médico para ese día de la semana
        2. Generar slots según time_from/time_to/slot_duration
        3. Restar bloqueos de agenda confirmados
        4. Restar turnos ya existentes (no cancelados)
        """
        doctor_id = int(doctor_id)
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()

        if target_date < fields.Date.today():
            return []

        Agenda = request.env['medical.agenda'].sudo()
        AgendaBlock = request.env['medical.agenda.block'].sudo()
        Appointment = request.env['medical.appointment'].sudo()

        # Mapeo día de semana Python (0=Mon) a campos boolean de agenda
        day_fields = {
            0: 'monday', 1: 'tuesday', 2: 'wednesday',
            3: 'thursday', 4: 'friday', 5: 'saturday', 6: 'sunday'
        }
        day_field = day_fields[target_date.weekday()]

        # 1. Buscar agendas activas para este médico y día
        agendas = Agenda.search([
            ('doctor_id', '=', doctor_id),
            ('active', '=', True),
            (day_field, '=', True),
            ('date_from', '<=', target_date),
            '|', ('date_to', '=', False), ('date_to', '>=', target_date),
        ])

        if not agendas:
            return []

        # 2. Buscar bloqueos confirmados para esta fecha
        blocks = AgendaBlock.search([
            ('doctor_id', '=', doctor_id),
            ('state', '=', 'confirmed'),
            ('date_from', '<=', target_date),
            ('date_to', '>=', target_date),
        ])

        # 3. Buscar turnos existentes (no cancelados, no no_show)
        existing_appointments = Appointment.search([
            ('doctor_id', '=', doctor_id),
            ('appointment_date', '=', target_date),
            ('state', 'not in', ['canceled', 'no_show']),
        ])
        booked_times = set(existing_appointments.mapped('appointment_time'))

        # 4. Generar slots disponibles
        available_slots = []
        for agenda in agendas:
            current_time = agenda.time_from
            while current_time < agenda.time_to:
                # Verificar si está bloqueado
                is_blocked = False
                for block in blocks:
                    if block.all_day:
                        is_blocked = True
                        break
                    if block.time_from and block.time_to:
                        if current_time >= block.time_from and current_time < block.time_to:
                            is_blocked = True
                            break

                # Verificar si ya está reservado
                is_booked = current_time in booked_times

                if not is_blocked and not is_booked:
                    hours = int(current_time)
                    minutes = int((current_time % 1) * 60)
                    available_slots.append({
                        'time': current_time,
                        'time_display': '%02d:%02d' % (hours, minutes),
                        'duration': agenda.slot_duration,
                        'location': agenda.location_id.name if agenda.location_id else '',
                        'location_id': agenda.location_id.id if agenda.location_id else False,
                        'specialty_id': agenda.specialty_id.id if agenda.specialty_id else False,
                    })

                current_time += agenda.slot_duration / 60.0

        # Ordenar por hora
        available_slots.sort(key=lambda x: x['time'])
        return available_slots

    @http.route(['/appointment/dates'], type='json', auth="public", website=True)
    def get_available_dates(self, doctor_id, month=None, year=None, **kw):
        """Obtener fechas con disponibilidad para un médico en un mes dado"""
        doctor_id = int(doctor_id)
        today = fields.Date.today()

        if not month or not year:
            month = today.month
            year = today.year

        month = int(month)
        year = int(year)

        # Calcular rango del mes
        first_day = date_type(year, month, 1)
        if month == 12:
            last_day = date_type(year + 1, 1, 1) - timedelta(days=1)
        else:
            last_day = date_type(year, month + 1, 1) - timedelta(days=1)

        # No mostrar fechas pasadas
        if first_day < today:
            first_day = today

        Agenda = request.env['medical.agenda'].sudo()
        AgendaBlock = request.env['medical.agenda.block'].sudo()

        day_fields = {
            0: 'monday', 1: 'tuesday', 2: 'wednesday',
            3: 'thursday', 4: 'friday', 5: 'saturday', 6: 'sunday'
        }

        # Buscar agendas activas
        agendas = Agenda.search([
            ('doctor_id', '=', doctor_id),
            ('active', '=', True),
            ('date_from', '<=', last_day),
            '|', ('date_to', '=', False), ('date_to', '>=', first_day),
        ])

        # Buscar bloqueos de día completo
        full_day_blocks = AgendaBlock.search([
            ('doctor_id', '=', doctor_id),
            ('state', '=', 'confirmed'),
            ('all_day', '=', True),
            ('date_from', '<=', last_day),
            ('date_to', '>=', first_day),
        ])

        blocked_dates = set()
        for block in full_day_blocks:
            d = max(block.date_from, first_day)
            while d <= min(block.date_to, last_day):
                blocked_dates.add(d)
                d += timedelta(days=1)

        # Determinar qué días de la semana tienen agenda
        agenda_days = set()
        for agenda in agendas:
            for day_num, field_name in day_fields.items():
                if getattr(agenda, field_name):
                    agenda_days.add(day_num)

        available_dates = []
        current = first_day
        while current <= last_day:
            if current.weekday() in agenda_days and current not in blocked_dates:
                available_dates.append(current.strftime('%Y-%m-%d'))
            current += timedelta(days=1)

        return available_dates

    @http.route(['/appointment/reserve'], type='json', auth="public", website=True)
    def reserve_appointment(self, doctor_id, date_str, time_float, patient_name,
                            patient_dni, patient_email, patient_phone,
                            prestadora_id=None, notes=None, **kw):
        """Reservar un turno (público, sin login requerido).
        
        1. Validar datos del paciente
        2. Buscar o crear res.partner (is_patient)
        3. Verificar disponibilidad del slot
        4. Crear turno en estado 'reserved'
        5. Enviar email de confirmación
        """
        # Validaciones
        errors = self._validate_patient_data(patient_name, patient_dni, patient_email, patient_phone)
        if errors:
            return {'error': errors}

        doctor_id = int(doctor_id)
        time_float = float(time_float)
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()

        if target_date < fields.Date.today():
            return {'error': 'No se pueden reservar turnos en fechas pasadas.'}

        Appointment = request.env['medical.appointment'].sudo()
        Partner = request.env['res.partner'].sudo()

        # Verificar que el slot sigue disponible
        existing = Appointment.search([
            ('doctor_id', '=', doctor_id),
            ('appointment_date', '=', target_date),
            ('appointment_time', '=', time_float),
            ('state', 'not in', ['canceled', 'no_show']),
        ], limit=1)

        if existing:
            return {'error': 'Este horario ya no está disponible. Por favor seleccione otro.'}

        # Buscar o crear paciente por DNI
        patient = Partner.search([
            ('is_patient', '=', True),
            ('vat', '=', patient_dni.strip()),
        ], limit=1)

        if not patient:
            patient = Partner.create({
                'name': patient_name.strip(),
                'vat': patient_dni.strip(),
                'email': patient_email.strip(),
                'phone': patient_phone.strip(),
                'is_patient': True,
            })
        else:
            # Actualizar datos si cambiaron
            update_vals = {}
            if patient_email.strip() and patient.email != patient_email.strip():
                update_vals['email'] = patient_email.strip()
            if patient_phone.strip() and patient.phone != patient_phone.strip():
                update_vals['phone'] = patient_phone.strip()
            if update_vals:
                patient.write(update_vals)

        # Obtener datos de la agenda para duration y location
        Agenda = request.env['medical.agenda'].sudo()
        day_fields = {
            0: 'monday', 1: 'tuesday', 2: 'wednesday',
            3: 'thursday', 4: 'friday', 5: 'saturday', 6: 'sunday'
        }
        day_field = day_fields[target_date.weekday()]

        agenda = Agenda.search([
            ('doctor_id', '=', doctor_id),
            ('active', '=', True),
            (day_field, '=', True),
            ('date_from', '<=', target_date),
            '|', ('date_to', '=', False), ('date_to', '>=', target_date),
        ], limit=1)

        try:
            appointment = Appointment.create({
                'doctor_id': doctor_id,
                'patient_id': patient.id,
                'appointment_date': target_date,
                'appointment_time': time_float,
                'duration': agenda.slot_duration if agenda else 30,
                'location_id': agenda.location_id.id if agenda and agenda.location_id else False,
                'specialty_id': agenda.specialty_id.id if agenda and agenda.specialty_id else False,
                'prestadora_id': int(prestadora_id) if prestadora_id else False,
                'state': 'reserved',
                'booking_source': 'web',
                'notes': notes or '',
            })

            # Enviar email de confirmación
            template = request.env.ref(
                'medical_appointment_portal.mail_template_appointment_confirmation',
                raise_if_not_found=False
            )
            if template and patient.email:
                try:
                    template.sudo().send_mail(appointment.id, force_send=True)
                except Exception:
                    pass  # No fallar si el email no se envía

            return {
                'success': True,
                'appointment_id': appointment.id,
                'appointment_name': appointment.name,
                'confirmation_token': appointment.confirmation_token,
                'message': 'Turno reservado exitosamente.',
            }
        except Exception as e:
            return {'error': str(e)}

    def _validate_patient_data(self, name, dni, email, phone):
        """Validar datos del paciente"""
        if not name or not name.strip():
            return 'El nombre es obligatorio.'
        if not dni or not dni.strip():
            return 'El DNI es obligatorio.'
        if not re.match(r'^\d{7,8}$', dni.strip()):
            return 'El DNI debe contener 7 u 8 dígitos numéricos.'
        if not email or not email.strip():
            return 'El email es obligatorio.'
        if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email.strip()):
            return 'El formato del email no es válido.'
        if not phone or not phone.strip():
            return 'El teléfono es obligatorio.'
        if len(re.sub(r'\D', '', phone.strip())) < 10:
            return 'El teléfono debe tener al menos 10 dígitos.'
        return None

    # ─── Confirmación / Cancelación por Token (público) ────────────

    @http.route(['/turnos/confirmar/<string:token>'], type='http', auth="public", website=True)
    def confirm_by_token(self, token, **kw):
        """Confirmar turno vía token (público, sin login)"""
        Appointment = request.env['medical.appointment'].sudo()
        appointment = Appointment.search([
            ('confirmation_token', '=', token),
        ], limit=1)

        if not appointment:
            return request.render("medical_appointment_portal.token_error", {
                'message': 'El enlace de confirmación no es válido o ha expirado.',
            })

        if appointment.state == 'confirmed':
            return request.render("medical_appointment_portal.token_already_confirmed", {
                'appointment': appointment,
            })

        if appointment.state == 'canceled':
            return request.render("medical_appointment_portal.token_error", {
                'message': 'Este turno ya fue cancelado.',
            })

        if appointment.state != 'reserved':
            return request.render("medical_appointment_portal.token_error", {
                'message': 'Este turno no puede ser confirmado en su estado actual.',
            })

        appointment.action_confirm()

        return request.render("medical_appointment_portal.token_confirmed", {
            'appointment': appointment,
        })

    @http.route(['/turnos/cancelar/<string:token>'], type='http', auth="public", website=True, methods=['GET'])
    def cancel_by_token_page(self, token, **kw):
        """Página de cancelación por token (muestra formulario con motivo)"""
        Appointment = request.env['medical.appointment'].sudo()
        appointment = Appointment.search([
            ('confirmation_token', '=', token),
        ], limit=1)

        if not appointment:
            return request.render("medical_appointment_portal.token_error", {
                'message': 'El enlace de cancelación no es válido o ha expirado.',
            })

        if appointment.state == 'canceled':
            return request.render("medical_appointment_portal.token_error", {
                'message': 'Este turno ya fue cancelado.',
            })

        if appointment.state == 'done':
            return request.render("medical_appointment_portal.token_error", {
                'message': 'Este turno ya fue finalizado y no puede cancelarse.',
            })

        return request.render("medical_appointment_portal.token_cancel_form", {
            'appointment': appointment,
            'token': token,
        })

    @http.route(['/turnos/cancelar/<string:token>'], type='http', auth="public", website=True, methods=['POST'])
    def cancel_by_token_submit(self, token, **kw):
        """Procesar cancelación por token"""
        Appointment = request.env['medical.appointment'].sudo()
        appointment = Appointment.search([
            ('confirmation_token', '=', token),
        ], limit=1)

        if not appointment or appointment.state in ('done', 'canceled'):
            return request.render("medical_appointment_portal.token_error", {
                'message': 'No se puede cancelar este turno.',
            })

        reason = kw.get('cancellation_reason', 'Cancelado por el paciente vía web')
        appointment.write({
            'state': 'canceled',
            'cancellation_reason': reason,
        })

        return request.render("medical_appointment_portal.token_canceled", {
            'appointment': appointment,
        })
