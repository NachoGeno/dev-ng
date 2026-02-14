import logging
from datetime import timedelta

from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)


class KinesiologyGenerateWizard(models.TransientModel):
    _name = 'kinesiology.generate.wizard'
    _description = 'Wizard para Generar Turnos de Kinesiología'

    order_id = fields.Many2one(
        'kinesiology.order', string='Orden Médica', required=True,
        readonly=True,
    )
    therapist_id = fields.Many2one(
        'res.partner', string='Kinesiólogo', required=True,
        domain=[('is_doctor', '=', True)],
    )
    sessions_to_generate = fields.Integer(
        'Sesiones a Generar', required=True,
        help='Cantidad de turnos a generar',
    )

    date_start = fields.Date(
        'Fecha Inicio', required=True, default=fields.Date.today,
    )
    appointment_time = fields.Float(
        'Horario del Turno', required=True, default=9.0,
    )

    # ─── Días de la semana (se habilitan según agenda) ─────────────
    monday = fields.Boolean('Lunes', default=False)
    tuesday = fields.Boolean('Martes', default=False)
    wednesday = fields.Boolean('Miércoles', default=False)
    thursday = fields.Boolean('Jueves', default=False)
    friday = fields.Boolean('Viernes', default=False)
    saturday = fields.Boolean('Sábado', default=False)
    sunday = fields.Boolean('Domingo', default=False)

    # ─── Info de la agenda (readonly, se calculan al elegir kine) ──
    agenda_info = fields.Text(
        'Agenda del Kinesiólogo', compute='_compute_agenda_info',
    )
    available_slots_info = fields.Text(
        'Horarios Disponibles', compute='_compute_agenda_info',
    )
    has_agenda = fields.Boolean(
        compute='_compute_agenda_info',
    )
    # Días que tiene agenda (para deshabilitar checkboxes en vista)
    agenda_monday = fields.Boolean(compute='_compute_agenda_info')
    agenda_tuesday = fields.Boolean(compute='_compute_agenda_info')
    agenda_wednesday = fields.Boolean(compute='_compute_agenda_info')
    agenda_thursday = fields.Boolean(compute='_compute_agenda_info')
    agenda_friday = fields.Boolean(compute='_compute_agenda_info')
    agenda_saturday = fields.Boolean(compute='_compute_agenda_info')
    agenda_sunday = fields.Boolean(compute='_compute_agenda_info')

    # Vista previa de generación
    preview_info = fields.Text(
        'Vista Previa', compute='_compute_preview_info',
    )

    # ─── Computed: info de agenda ──────────────────────────────────

    @api.depends('therapist_id')
    def _compute_agenda_info(self):
        for wizard in self:
            agendas = self.env['medical.agenda'].browse()
            if wizard.therapist_id:
                agendas = self.env['medical.agenda'].search([
                    ('doctor_id', '=', wizard.therapist_id.id),
                    ('agenda_type', '=', 'kinesiology'),
                    ('active', '=', True),
                ])

            wizard.has_agenda = bool(agendas)

            # Detectar qué días tiene agenda
            day_fields = ['monday', 'tuesday', 'wednesday', 'thursday',
                          'friday', 'saturday', 'sunday']
            for day in day_fields:
                has_day = any(getattr(a, day) for a in agendas)
                setattr(wizard, f'agenda_{day}', has_day)

            if not agendas:
                wizard.agenda_info = 'Sin agenda de kinesiología configurada.' if wizard.therapist_id else ''
                wizard.available_slots_info = ''
                continue

            # Construir info de agenda
            lines = []
            for agenda in agendas:
                days = agenda.days_display
                h_from = int(agenda.time_from)
                m_from = int((agenda.time_from % 1) * 60)
                h_to = int(agenda.time_to)
                m_to = int((agenda.time_to % 1) * 60)
                loc = f' ({agenda.location_id.name})' if agenda.location_id else ''
                lines.append(
                    f'{days}: {h_from:02d}:{m_from:02d} a {h_to:02d}:{m_to:02d} '
                    f'- Slots de {agenda.slot_duration} min '
                    f'- Cupo: {agenda.concurrent_capacity}{loc}'
                )
            wizard.agenda_info = '\n'.join(lines)

            # Construir lista de horarios posibles (unión de todas las agendas)
            all_times = set()
            for agenda in agendas:
                t = agenda.time_from
                while t < agenda.time_to:
                    all_times.add(t)
                    t += agenda.slot_duration / 60.0
            sorted_times = sorted(all_times)
            slot_strs = []
            for t in sorted_times:
                h = int(t)
                m = int((t % 1) * 60)
                slot_strs.append(f'{h:02d}:{m:02d}')
            wizard.available_slots_info = 'Horarios posibles: ' + ', '.join(slot_strs) if slot_strs else ''

    # ─── Onchange: al cambiar kinesiólogo, preseleccionar días ─────

    @api.onchange('therapist_id')
    def _onchange_therapist_id(self):
        if not self.therapist_id:
            return
        agendas = self.env['medical.agenda'].search([
            ('doctor_id', '=', self.therapist_id.id),
            ('agenda_type', '=', 'kinesiology'),
            ('active', '=', True),
        ])
        if not agendas:
            self.monday = self.tuesday = self.wednesday = False
            self.thursday = self.friday = self.saturday = self.sunday = False
            return

        # Preseleccionar los días que tiene agenda
        day_fields = ['monday', 'tuesday', 'wednesday', 'thursday',
                      'friday', 'saturday', 'sunday']
        for day in day_fields:
            setattr(self, day, any(getattr(a, day) for a in agendas))

        # Preseleccionar primer horario disponible
        first_agenda = agendas[0]
        self.appointment_time = first_agenda.time_from

    # ─── Computed: preview ─────────────────────────────────────────

    @api.depends('therapist_id', 'sessions_to_generate', 'date_start',
                 'appointment_time', 'monday', 'tuesday', 'wednesday',
                 'thursday', 'friday', 'saturday', 'sunday')
    def _compute_preview_info(self):
        for wizard in self:
            if not wizard.therapist_id or not wizard.date_start or not wizard.sessions_to_generate:
                wizard.preview_info = ''
                continue

            day_names = {
                'monday': 'Lun', 'tuesday': 'Mar', 'wednesday': 'Mié',
                'thursday': 'Jue', 'friday': 'Vie', 'saturday': 'Sáb',
                'sunday': 'Dom',
            }
            selected = [name for field, name in day_names.items()
                        if getattr(wizard, field)]

            if not selected:
                wizard.preview_info = 'Seleccione al menos un día.'
                continue

            h = int(wizard.appointment_time)
            m = int((wizard.appointment_time % 1) * 60)
            time_str = f'{h:02d}:{m:02d}'

            # Estimar semanas necesarias
            days_per_week = len(selected)
            weeks_needed = (wizard.sessions_to_generate + days_per_week - 1) // days_per_week

            lines = [
                f'Kinesiólogo: {wizard.therapist_id.name}',
                f'Patrón semanal: {", ".join(selected)} a las {time_str}',
                f'Sesiones a generar: {wizard.sessions_to_generate}',
                f'Turnos por semana: {days_per_week}',
                f'Semanas estimadas: {weeks_needed}',
                f'Desde: {wizard.date_start}',
            ]
            wizard.preview_info = '\n'.join(lines)

    # ─── Helpers ────────────────────────────────────────────────────

    def _get_selected_weekdays(self):
        """Retorna set de weekday numbers (0=lunes) seleccionados."""
        self.ensure_one()
        days = set()
        if self.monday: days.add(0)
        if self.tuesday: days.add(1)
        if self.wednesday: days.add(2)
        if self.thursday: days.add(3)
        if self.friday: days.add(4)
        if self.saturday: days.add(5)
        if self.sunday: days.add(6)
        return days

    def _find_agendas_for_therapist(self):
        """Busca todas las agendas de kinesiología activas del profesional."""
        self.ensure_one()
        return self.env['medical.agenda'].search([
            ('doctor_id', '=', self.therapist_id.id),
            ('agenda_type', '=', 'kinesiology'),
            ('active', '=', True),
        ])

    def _is_agenda_valid_for_date(self, agenda, date):
        """Verifica si una agenda aplica para una fecha dada."""
        if agenda.date_from and date < agenda.date_from:
            return False
        if agenda.date_to and date > agenda.date_to:
            return False
        day_field_map = {
            0: 'monday', 1: 'tuesday', 2: 'wednesday',
            3: 'thursday', 4: 'friday', 5: 'saturday', 6: 'sunday',
        }
        day_field = day_field_map.get(date.weekday())
        return getattr(agenda, day_field, False)

    def _check_slot_available(self, date, time_float):
        """Verifica si hay cupo disponible en un slot específico."""
        Appointment = self.env['kinesiology.appointment']
        for agenda in self._find_agendas_for_therapist():
            if not self._is_agenda_valid_for_date(agenda, date):
                continue
            if agenda.time_from <= time_float < agenda.time_to:
                count = Appointment.search_count([
                    ('therapist_id', '=', self.therapist_id.id),
                    ('appointment_date', '=', date),
                    ('appointment_time', '=', time_float),
                    ('state', '!=', 'canceled'),
                ])
                if count < agenda.concurrent_capacity:
                    return {
                        'available': True,
                        'duration': agenda.slot_duration,
                        'location_id': agenda.location_id.id if agenda.location_id else False,
                    }
        return {'available': False}

    # ─── Action principal ───────────────────────────────────────────

    def action_generate(self):
        """Genera turnos recurrentes semanales según los días y hora seleccionados."""
        self.ensure_one()

        order = self.order_id
        order._check_can_generate_appointments()

        agendas = self._find_agendas_for_therapist()
        if not agendas:
            raise UserError(
                f'El kinesiólogo {self.therapist_id.name} no tiene agendas '
                f'de kinesiología configuradas.'
            )

        selected_weekdays = self._get_selected_weekdays()
        if not selected_weekdays:
            raise UserError('Debe seleccionar al menos un día de la semana.')

        # Validar que el horario elegido esté dentro de alguna agenda
        time_in_agenda = False
        for agenda in agendas:
            if agenda.time_from <= self.appointment_time < agenda.time_to:
                time_in_agenda = True
                break
        if not time_in_agenda:
            h = int(self.appointment_time)
            m = int((self.appointment_time % 1) * 60)
            raise UserError(
                f'El horario {h:02d}:{m:02d} no está dentro del rango '
                f'de la agenda del kinesiólogo.'
            )

        # Calcular cuántos turnos podemos generar
        active_appointments = order.appointment_ids.filtered(
            lambda a: a.state != 'canceled'
        )
        max_to_generate = order.total_sessions - len(active_appointments)
        to_generate = min(self.sessions_to_generate, max_to_generate)

        if to_generate <= 0:
            raise UserError('No se pueden generar más turnos para esta orden.')

        created = []
        current_date = self.date_start
        max_search_days = 365
        days_searched = 0
        session_number = len(active_appointments) + 1

        while len(created) < to_generate and days_searched < max_search_days:
            # Verificar vencimiento de orden
            if order.date_expiry and current_date > order.date_expiry:
                break

            # Solo generar en los días seleccionados
            if current_date.weekday() in selected_weekdays:
                slot = self._check_slot_available(current_date, self.appointment_time)
                if slot['available']:
                    vals = {
                        'order_id': order.id,
                        'therapist_id': self.therapist_id.id,
                        'appointment_date': current_date,
                        'appointment_time': self.appointment_time,
                        'duration': slot['duration'],
                        'location_id': slot['location_id'],
                        'session_number': session_number,
                        'state': 'reserved',
                    }
                    try:
                        appointment = self.env['kinesiology.appointment'].create(vals)
                        created.append(appointment)
                        session_number += 1
                    except Exception as e:
                        _logger.warning(
                            'Error creando turno kine para %s el %s: %s',
                            self.therapist_id.name, current_date, str(e)
                        )

            current_date += timedelta(days=1)
            days_searched += 1

        # Actualizar kinesiólogo en la orden si no estaba
        if not order.therapist_id and self.therapist_id:
            order.write({'therapist_id': self.therapist_id.id})

        # Mensaje de resultado
        day_names = {0: 'Lun', 1: 'Mar', 2: 'Mié', 3: 'Jue',
                     4: 'Vie', 5: 'Sáb', 6: 'Dom'}
        selected_names = [day_names[d] for d in sorted(selected_weekdays)]
        h = int(self.appointment_time)
        m = int((self.appointment_time % 1) * 60)

        message = f'Generación completada:\n'
        message += f'- Patrón: {", ".join(selected_names)} a las {h:02d}:{m:02d}\n'
        message += f'- Turnos creados: {len(created)}\n'
        message += f'- Sesiones restantes por asignar: {to_generate - len(created)}\n'

        if created:
            first = created[0]
            last = created[-1]
            message += f'- Primer turno: {first.appointment_date}\n'
            message += f'- Último turno: {last.appointment_date}\n'

        if len(created) < to_generate:
            if order.date_expiry and current_date > order.date_expiry:
                message += '\nNo se pudieron generar todos los turnos: la orden vence antes.'
            else:
                message += '\nNo se encontraron suficientes slots disponibles.'

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Turnos de Kinesiología Generados',
                'message': message,
                'type': 'success' if created else 'warning',
                'sticky': True,
            },
        }
