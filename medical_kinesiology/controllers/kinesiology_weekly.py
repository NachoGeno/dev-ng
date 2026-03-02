import json
import logging
from datetime import date, timedelta

from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)


class KinesiologyWeeklyController(http.Controller):

    @http.route('/kinesiology/weekly/therapists', type='json', auth='user')
    def get_therapists(self):
        """Retorna kinesiólogos que tienen agenda de kinesiología activa."""
        agendas = request.env['medical.agenda'].search([
            ('agenda_type', '=', 'kinesiology'),
            ('active', '=', True),
        ])
        therapist_ids = agendas.mapped('doctor_id')
        return [{
            'id': t.id,
            'name': t.name,
        } for t in therapist_ids]

    @http.route('/kinesiology/weekly/data', type='json', auth='user')
    def get_weekly_data(self, therapist_id, week_start):
        """Retorna datos de la grilla semanal para un kinesiólogo."""
        therapist_id = int(therapist_id)
        week_start = date.fromisoformat(week_start)
        week_end = week_start + timedelta(days=6)

        # Obtener agendas del kinesiólogo
        agendas = request.env['medical.agenda'].search([
            ('doctor_id', '=', therapist_id),
            ('agenda_type', '=', 'kinesiology'),
            ('active', '=', True),
        ])

        if not agendas:
            return {
                'therapist': {'id': therapist_id, 'name': ''},
                'week_start': str(week_start),
                'week_end': str(week_end),
                'days': [],
                'time_slots': [],
                'grid': {},
                'slot_duration': 30,
                'concurrent_capacity': 1,
            }

        therapist = request.env['res.partner'].browse(therapist_id)

        # Determinar rango horario (unión de todas las agendas)
        time_from = min(a.time_from for a in agendas)
        time_to = max(a.time_to for a in agendas)
        slot_duration = agendas[0].slot_duration
        concurrent_capacity = max(a.concurrent_capacity for a in agendas)

        # Generar slots de tiempo
        time_slots = []
        t = time_from
        while t < time_to:
            h = int(t)
            m = int((t % 1) * 60)
            time_slots.append({
                'value': t,
                'label': f'{h:02d}:{m:02d}',
            })
            t += slot_duration / 60.0

        # Generar días de la semana
        days = []
        day_names = ['lun', 'mar', 'mié', 'jue', 'vie', 'sáb', 'dom']
        for i in range(7):
            d = week_start + timedelta(days=i)
            days.append({
                'date': str(d),
                'label': f'{day_names[i]} {d.day:02d}/{d.month:02d}',
                'weekday': i,
                'is_today': d == date.today(),
            })

        # Obtener turnos de la semana
        appointments = request.env['kinesiology.appointment'].search([
            ('therapist_id', '=', therapist_id),
            ('appointment_date', '>=', str(week_start)),
            ('appointment_date', '<=', str(week_end)),
            ('state', '!=', 'canceled'),
        ])

        # Construir grid: key = "date|time" -> lista de turnos
        # Nota: usamos json-compatible key para que coincida con JS
        # En JS, Number(14.0).toString() = "14", así que normalizamos
        def _time_key(t):
            return str(int(t)) if t == int(t) else str(t)

        grid = {}
        for apt in appointments:
            key = f'{apt.appointment_date}|{_time_key(apt.appointment_time)}'
            if key not in grid:
                grid[key] = []
            grid[key].append({
                'id': apt.id,
                'patient_name': apt.patient_id.name or '',
                'patient_id': apt.patient_id.id,
                'prestadora': apt.prestadora_id.name or '',
                'service': apt.service_id.name or '',
                'diagnosis': apt.order_id.diagnosis or '',
                'state': apt.state,
                'state_label': dict(apt._fields['state'].selection).get(apt.state, ''),
                'session_number': apt.session_number,
                'order_id': apt.order_id.id,
                'order_name': apt.order_id.name,
                'has_plus': apt.has_plus,
            })

        # Determinar qué días tiene agenda (para marcar celdas activas)
        agenda_days = set()
        day_field_map = {
            0: 'monday', 1: 'tuesday', 2: 'wednesday',
            3: 'thursday', 4: 'friday', 5: 'saturday', 6: 'sunday',
        }
        for agenda in agendas:
            for weekday, field in day_field_map.items():
                if getattr(agenda, field):
                    agenda_days.add(weekday)

        return {
            'therapist': {'id': therapist_id, 'name': therapist.name},
            'week_start': str(week_start),
            'week_end': str(week_end),
            'days': days,
            'time_slots': time_slots,
            'grid': grid,
            'slot_duration': slot_duration,
            'concurrent_capacity': concurrent_capacity,
            'agenda_days': list(agenda_days),
        }

    @http.route('/kinesiology/weekly/create_appointment', type='json', auth='user')
    def create_appointment(self, therapist_id, appointment_date, appointment_time,
                           patient_id, order_id, **kwargs):
        """Crea un turno individual."""
        _logger.info('create_appointment called: therapist=%s date=%s time=%s patient=%s order=%s',
                     therapist_id, appointment_date, appointment_time, patient_id, order_id)
        try:
            order = request.env['kinesiology.order'].browse(int(order_id))
            if not order.exists():
                return {'error': 'La orden médica no existe.'}

            # Auto-confirm draft orders
            if order.state == 'draft':
                order.action_confirm()

            active_apts = order.appointment_ids.filtered(lambda a: a.state != 'canceled')
            session_number = len(active_apts) + 1

            # Buscar agenda para obtener duración y consultorio
            Agenda = request.env['medical.agenda']
            apt_date = date.fromisoformat(appointment_date)
            day_field_map = {
                0: 'monday', 1: 'tuesday', 2: 'wednesday',
                3: 'thursday', 4: 'friday', 5: 'saturday', 6: 'sunday',
            }
            day_field = day_field_map.get(apt_date.weekday(), 'monday')
            agenda = Agenda.search([
                ('doctor_id', '=', int(therapist_id)),
                ('agenda_type', '=', 'kinesiology'),
                ('active', '=', True),
                (day_field, '=', True),
                ('time_from', '<=', float(appointment_time)),
                ('time_to', '>', float(appointment_time)),
            ], limit=1)

            vals = {
                'order_id': int(order_id),
                'therapist_id': int(therapist_id),
                'appointment_date': appointment_date,
                'appointment_time': float(appointment_time),
                'duration': agenda.slot_duration if agenda else 30,
                'location_id': agenda.location_id.id if agenda and agenda.location_id else False,
                'session_number': session_number,
                'state': 'reserved',
            }
            _logger.info('Creating appointment with vals: %s', vals)
            appointment = request.env['kinesiology.appointment'].create(vals)
            _logger.info('Appointment created: %s', appointment.id)
            return {'id': appointment.id, 'name': appointment.name}
        except Exception as e:
            _logger.error('Error creating appointment: %s', e, exc_info=True)
            return {'error': str(e)}

    @http.route('/kinesiology/weekly/create_recurring', type='json', auth='user')
    def create_recurring(self, therapist_id, appointment_time, patient_id,
                         order_id, sessions, selected_days, start_date):
        """Crea turnos recurrentes."""
        order = request.env['kinesiology.order'].browse(int(order_id))
        # Auto-confirm draft orders
        if order.state == 'draft':
            order.action_confirm()
        order._check_can_generate_appointments()

        therapist_id = int(therapist_id)
        appointment_time = float(appointment_time)
        sessions = int(sessions)
        selected_days = [int(d) for d in selected_days]  # weekday numbers
        start = date.fromisoformat(start_date)

        agendas = request.env['medical.agenda'].search([
            ('doctor_id', '=', therapist_id),
            ('agenda_type', '=', 'kinesiology'),
            ('active', '=', True),
        ])

        active_apts = order.appointment_ids.filtered(lambda a: a.state != 'canceled')
        max_to_generate = order.total_sessions - len(active_apts)
        to_generate = min(sessions, max_to_generate)

        if to_generate <= 0:
            return {'created': 0, 'error': 'No se pueden generar más turnos para esta orden.'}

        created = []
        current_date = start
        days_searched = 0
        session_number = len(active_apts) + 1
        Appointment = request.env['kinesiology.appointment']

        _logger.info(
            'Recurring: order=%s, to_generate=%s, start=%s, expiry=%s, days=%s, time=%s, agendas=%s',
            order.id, to_generate, start, order.date_expiry, selected_days, appointment_time, len(agendas)
        )

        skipped_reasons = []
        while len(created) < to_generate and days_searched < 365:
            if order.date_expiry and current_date > order.date_expiry:
                skipped_reasons.append(f'{current_date}: orden vencida (expiry={order.date_expiry})')
                _logger.info('Recurring stopped: order expired at %s (expiry=%s)', current_date, order.date_expiry)
                break

            if current_date.weekday() in selected_days:
                matched_agenda = False
                for agenda in agendas:
                    day_field_map = {
                        0: 'monday', 1: 'tuesday', 2: 'wednesday',
                        3: 'thursday', 4: 'friday', 5: 'saturday', 6: 'sunday',
                    }
                    day_field = day_field_map.get(current_date.weekday())
                    if not getattr(agenda, day_field, False):
                        continue
                    if agenda.time_from <= appointment_time < agenda.time_to:
                        matched_agenda = True
                        count = Appointment.search_count([
                            ('therapist_id', '=', therapist_id),
                            ('appointment_date', '=', str(current_date)),
                            ('appointment_time', '=', appointment_time),
                            ('state', '!=', 'canceled'),
                        ])
                        if count < agenda.concurrent_capacity:
                            vals = {
                                'order_id': order.id,
                                'therapist_id': therapist_id,
                                'appointment_date': str(current_date),
                                'appointment_time': appointment_time,
                                'duration': agenda.slot_duration,
                                'location_id': agenda.location_id.id if agenda.location_id else False,
                                'session_number': session_number,
                                'state': 'reserved',
                            }
                            try:
                                apt = Appointment.create(vals)
                                created.append({
                                    'id': apt.id,
                                    'date': str(current_date),
                                    'time': appointment_time,
                                    'session_number': session_number,
                                })
                                session_number += 1
                            except Exception as e:
                                _logger.warning('Error creating recurring kine apt: %s', e)
                                skipped_reasons.append(f'{current_date}: error={e}')
                        else:
                            skipped_reasons.append(f'{current_date}: slot lleno ({count}/{agenda.concurrent_capacity})')
                        break
                if not matched_agenda and current_date.weekday() in selected_days:
                    skipped_reasons.append(f'{current_date}: sin agenda para ese día/hora')

            current_date += timedelta(days=1)
            days_searched += 1

        _logger.info('Recurring result: created=%s, remaining=%s, skipped=%s',
                     len(created), to_generate - len(created), skipped_reasons[:10])

        remaining = to_generate - len(created)
        reason = ''
        if remaining > 0 and skipped_reasons:
            # Determine the main reason
            expired = [r for r in skipped_reasons if 'vencida' in r]
            full = [r for r in skipped_reasons if 'lleno' in r]
            no_agenda = [r for r in skipped_reasons if 'sin agenda' in r]
            if expired:
                reason = f'La orden vence el {order.date_expiry}. No se pueden generar turnos después de esa fecha.'
            elif full:
                reason = f'{len(full)} horario(s) ya estaban ocupados.'
            elif no_agenda:
                reason = f'No hay agenda configurada para {len(no_agenda)} día(s) en ese horario.'

        return {
            'created': len(created),
            'appointments': created,
            'remaining': remaining,
            'reason': reason,
        }

    @http.route('/kinesiology/weekly/change_state', type='json', auth='user')
    def change_appointment_state(self, appointment_id, new_state):
        """Cambia el estado de un turno."""
        apt = request.env['kinesiology.appointment'].browse(int(appointment_id))
        if not apt.exists():
            return {'error': 'El turno no existe.'}
        try:
            if new_state == 'done':
                apt.action_done()
            elif new_state == 'absent':
                apt.action_absent()
            elif new_state == 'canceled':
                apt.action_cancel()
            elif new_state == 'reserved':
                apt.state = 'reserved'
            return {
                'id': apt.id,
                'state': apt.state,
                'state_label': dict(apt._fields['state'].selection).get(apt.state, ''),
            }
        except Exception as e:
            _logger.error('Error changing appointment state: %s', e)
            return {'error': str(e)}

    @http.route('/kinesiology/weekly/services', type='json', auth='user')
    def get_services(self):
        """Retorna prestaciones de kinesiología disponibles."""
        services = request.env['kinesiology.service'].search([])
        return [{
            'id': s.id,
            'name': s.name,
            'default_sessions': s.default_sessions or 10,
        } for s in services]

    @http.route('/kinesiology/weekly/prestadoras', type='json', auth='user')
    def get_prestadoras(self, query=''):
        """Busca prestadoras para el autocomplete."""
        domain = [('active', '=', True)]
        if query:
            domain.append(('name', 'ilike', query))
        prestadoras = request.env['medical.prestadora'].search(domain, limit=20)
        return [{'id': p.id, 'name': p.name} for p in prestadoras]

    @http.route('/kinesiology/weekly/create_order', type='json', auth='user')
    def create_order(self, patient_id, therapist_id, service_id,
                     total_sessions=10, diagnosis='', prestadora_id=False, **kw):
        """Crea una orden médica rápida y la confirma."""
        vals = {
            'patient_id': int(patient_id),
            'therapist_id': int(therapist_id),
            'service_id': int(service_id),
            'total_sessions': int(total_sessions),
            'diagnosis': diagnosis or False,
            'prestadora_id': int(prestadora_id) if prestadora_id else False,
            'state': 'confirmed',
        }
        order = request.env['kinesiology.order'].create(vals)
        # Confirm order
        if order.state == 'draft':
            order.action_confirm()
        active_apts = order.appointment_ids.filtered(lambda a: a.state != 'canceled')
        remaining = order.total_sessions - len(active_apts)
        return {
            'id': order.id,
            'name': order.name,
            'service': order.service_id.name,
            'total_sessions': order.total_sessions,
            'remaining_sessions': remaining,
            'prestadora': order.prestadora_id.name or '',
            'diagnosis': order.diagnosis or '',
        }

    @http.route('/kinesiology/weekly/search_patients', type='json', auth='user')
    def search_patients(self, query=''):
        """Busca pacientes para el autocomplete."""
        domain = [('is_patient', '=', True)]
        if query:
            domain.append(('name', 'ilike', query))
        patients = request.env['res.partner'].search(domain, limit=20)
        return [{
            'id': p.id,
            'name': p.name,
            'dni': p.patient_document_number or '',
            'prestadora': p.patient_prestadora_id.name if p.patient_prestadora_id else '',
            'prestadora_plan': p.patient_prestadora_plan or '',
            'prestadora_number': p.patient_prestadora_number or '',
            'phone': p.phone or '',
        } for p in patients]

    @http.route('/kinesiology/weekly/patient_insurance', type='json', auth='user')
    def get_patient_insurance(self, patient_id):
        """Retorna datos de cobertura del paciente para prellenar la orden."""
        patient = request.env['res.partner'].browse(int(patient_id))
        if not patient.exists():
            return {}
        return {
            'prestadora_id': patient.patient_prestadora_id.id if patient.patient_prestadora_id else False,
            'prestadora_plan': patient.patient_prestadora_plan or '',
            'prestadora_number': patient.patient_prestadora_number or '',
        }

    @http.route('/kinesiology/weekly/patient_orders', type='json', auth='user')
    def get_patient_orders(self, patient_id, therapist_id):
        """Retorna órdenes activas de un paciente para un kinesiólogo."""
        orders = request.env['kinesiology.order'].search([
            ('patient_id', '=', int(patient_id)),
            ('state', 'in', ['draft', 'confirmed', 'in_progress']),
            '|',
            ('therapist_id', '=', int(therapist_id)),
            ('therapist_id', '=', False),
        ])
        result = []
        for o in orders:
            active_apts = o.appointment_ids.filtered(lambda a: a.state != 'canceled')
            remaining = o.total_sessions - len(active_apts)
            result.append({
                'id': o.id,
                'name': o.name,
                'service': o.service_id.name,
                'total_sessions': o.total_sessions,
                'remaining_sessions': remaining,
                'date_expiry': str(o.date_expiry) if o.date_expiry else '',
                'prestadora': o.prestadora_id.name or '',
                'diagnosis': o.diagnosis or '',
            })
        return result
