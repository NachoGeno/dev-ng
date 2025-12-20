# -*- coding: utf-8 -*-
from datetime import datetime, timedelta
from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError


class MedicalAgendaGenerateWizard(models.TransientModel):
    _name = 'medical.agenda.generate.wizard'
    _description = 'Wizard para Generar Turnos Masivos'

    # Campos principales
    doctor_id = fields.Many2one('res.partner', string='Médico', required=True, domain=[('is_doctor', '=', True)])
    patient_id = fields.Many2one(
        'res.partner', 
        string='Paciente', 
        domain=[('is_patient', '=', True)],
        context={'default_is_patient': True, 'form_view_ref': 'extranet_patient.res_partner_patient_form'},
        options={'no_create': True},
        help='Opcional: Si se selecciona un paciente, todos los turnos se asignarán a este paciente'
    )
    location_id = fields.Many2one('medical.office', string='Consultorio')
    date_from = fields.Date('Generar Desde', required=True, default=fields.Date.today)
    date_to = fields.Date('Generar Hasta', required=True)
    
    # Opciones de filtrado
    skip_weekends = fields.Boolean('Omitir Fines de Semana', default=False, help='No generar turnos en sábados y domingos')
    skip_holidays = fields.Boolean('Omitir Feriados', default=False, help='No generar turnos en días feriados configurados')
    
    # Días de la semana
    monday = fields.Boolean('Lunes', default=False)
    tuesday = fields.Boolean('Martes', default=False)
    wednesday = fields.Boolean('Miércoles', default=False)
    thursday = fields.Boolean('Jueves', default=False)
    friday = fields.Boolean('Viernes', default=False)
    saturday = fields.Boolean('Sábado', default=False)
    sunday = fields.Boolean('Domingo', default=False)
    
    # Horarios
    time_from = fields.Float('Hora Desde', required=True, default=9.0)
    time_to = fields.Float('Hora Hasta', required=True, default=18.0)
    slot_duration = fields.Integer('Duración Turno (min)', required=True, default=30)
    
    # Resultados
    estimated_slots = fields.Integer('Turnos Estimados', compute='_compute_estimated_slots')
    
    @api.constrains('date_from', 'date_to')
    def _check_dates(self):
        for record in self:
            if record.date_to < record.date_from:
                raise ValidationError('La fecha hasta debe ser mayor o igual a la fecha desde.')
    
    @api.constrains('time_from', 'time_to')
    def _check_times(self):
        for record in self:
            if record.time_to <= record.time_from:
                raise ValidationError('La hora hasta debe ser mayor a la hora desde.')
    
    @api.constrains('slot_duration')
    def _check_slot_duration(self):
        for record in self:
            if record.slot_duration <= 0:
                raise ValidationError('La duración del turno debe ser mayor a 0.')
    
    @api.constrains('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
    def _check_days(self):
        for record in self:
            if not any([record.monday, record.tuesday, record.wednesday, record.thursday, 
                       record.friday, record.saturday, record.sunday]):
                raise ValidationError('Debe seleccionar al menos un día de la semana.')
    
    @api.depends('date_from', 'date_to', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'time_from', 'time_to', 'slot_duration')
    def _compute_estimated_slots(self):
        for wizard in self:
            if not wizard.date_from or not wizard.date_to:
                wizard.estimated_slots = 0
                continue
            
            # Obtener días seleccionados
            selected_days = wizard.get_selected_days()
            if not selected_days:
                wizard.estimated_slots = 0
                continue
            
            # Calcular días entre fechas
            delta = wizard.date_to - wizard.date_from
            total_days = delta.days + 1
            
            # Contar días seleccionados
            selected_days_count = len(selected_days)
            
            # Calcular slots por día
            if wizard.slot_duration > 0:
                time_range = (wizard.time_to - wizard.time_from) * 60  # en minutos
                slots_per_day = int(time_range / wizard.slot_duration)
            else:
                slots_per_day = 0
            
            # Estimación aproximada (asume distribución uniforme de días)
            weeks = total_days / 7
            wizard.estimated_slots = int(weeks * selected_days_count * slots_per_day)
    
    def get_selected_days(self):
        """Retorna lista de tuplas (day_number, day_name) de días seleccionados"""
        self.ensure_one()
        days = []
        if self.monday: days.append(('0', 'Lunes'))
        if self.tuesday: days.append(('1', 'Martes'))
        if self.wednesday: days.append(('2', 'Miércoles'))
        if self.thursday: days.append(('3', 'Jueves'))
        if self.friday: days.append(('4', 'Viernes'))
        if self.saturday: days.append(('5', 'Sábado'))
        if self.sunday: days.append(('6', 'Domingo'))
        return days
    
    def _is_holiday(self, date):
        """Verifica si una fecha es feriado"""
        Holiday = self.env['medical.holiday']
        return Holiday.is_holiday(date)
    
    def action_generate(self):
        """Genera los turnos según los parámetros configurados"""
        self.ensure_one()
        
        if not self.doctor_id:
            raise UserError('Debe seleccionar un médico.')
        
        Appointment = self.env['medical.appointment']
        
        # Obtener días seleccionados
        selected_days = self.get_selected_days()
        if not selected_days:
            raise UserError('Debe seleccionar al menos un día de la semana.')
        
        # Mapeo de día de semana (0=Lunes en agenda, 0=Lunes en Python)
        day_map = {day_num: day_num for day_num, _ in selected_days}
        
        created_count = 0
        skipped_count = 0
        skipped_weekend_count = 0
        skipped_holiday_count = 0
        errors = []
        
        # Iterar sobre cada día en el rango
        current_date = self.date_from
        while current_date <= self.date_to:
            # Verificar si este día está en los días seleccionados
            weekday = str(current_date.weekday())  # 0=Lunes, 6=Domingo
            
            # Verificar si es fin de semana y debe omitirse
            if self.skip_weekends and current_date.weekday() in [5, 6]:  # 5=Sábado, 6=Domingo
                skipped_weekend_count += 1
                current_date += timedelta(days=1)
                continue
            
            # Verificar si es feriado y debe omitirse
            if self.skip_holidays and self._is_holiday(current_date):
                skipped_holiday_count += 1
                current_date += timedelta(days=1)
                continue
            
            if weekday in [day_num for day_num, _ in selected_days]:
                # Generar slots para este día
                current_time = self.time_from
                
                while current_time < self.time_to:
                    # Verificar si ya existe un turno
                    existing = Appointment.search([
                        ('doctor_id', '=', self.doctor_id.id),
                        ('appointment_date', '=', current_date),
                        ('appointment_time', '=', current_time),
                    ], limit=1)
                    
                    if existing:
                        skipped_count += 1
                    else:
                        try:
                            vals = {
                                'doctor_id': self.doctor_id.id,
                                'patient_id': self.patient_id.id if self.patient_id else False,
                                'appointment_date': current_date,
                                'appointment_time': current_time,
                                'duration': self.slot_duration,
                                'location_id': self.location_id.id if self.location_id else False,
                                'state': 'draft',
                                'booking_source': 'backend',
                            }
                            Appointment.create(vals)
                            created_count += 1
                        except Exception as e:
                            import traceback
                            error_detail = f'Error en {current_date} {current_time}: {str(e)}\n{traceback.format_exc()}'
                            errors.append(error_detail)
                    
                    # Avanzar al siguiente slot
                    current_time += self.slot_duration / 60.0
            
            # Avanzar al siguiente día
            current_date += timedelta(days=1)
        
        # Mensaje de resultado
        message = f'Generación completada:\n'
        message += f'- Turnos creados: {created_count}\n'
        message += f'- Turnos omitidos (ya existían): {skipped_count}\n'
        if self.skip_weekends:
            message += f'- Fines de semana omitidos: {skipped_weekend_count}\n'
        if self.skip_holidays:
            message += f'- Feriados omitidos: {skipped_holiday_count}\n'
        message += f'- Errores: {len(errors)}'
        
        if errors:
            # Mostrar todos los errores (máximo 50 para no saturar)
            message += '\n\nErrores encontrados:\n' + '\n'.join(errors[:50])
            if len(errors) > 50:
                message += f'\n... y {len(errors) - 50} errores más'
        
        # Si hay errores, usar raise para mostrar en diálogo
        if errors and created_count == 0:
            raise UserError(message)
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Turnos Generados',
                'message': message,
                'type': 'success' if created_count > 0 else 'warning',
                'sticky': True,
            }
        }
