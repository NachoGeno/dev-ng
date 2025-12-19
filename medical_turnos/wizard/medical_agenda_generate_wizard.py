# -*- coding: utf-8 -*-
from datetime import datetime, timedelta
from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError


class MedicalAgendaGenerateWizard(models.TransientModel):
    _name = 'medical.agenda.generate.wizard'
    _description = 'Wizard para Generar Turnos desde Agenda'

    agenda_id = fields.Many2one('medical.agenda', string='Agenda', required=True)
    doctor_id = fields.Many2one('res.partner', related='agenda_id.doctor_id', string='Médico', readonly=True)
    date_from = fields.Date('Generar Desde', required=True, default=fields.Date.today)
    date_to = fields.Date('Generar Hasta', required=True)
    
    # Mostrar info de la agenda
    time_from = fields.Float('Hora Desde', related='agenda_id.time_from', readonly=True)
    time_to = fields.Float('Hora Hasta', related='agenda_id.time_to', readonly=True)
    slot_duration = fields.Integer('Duración Turno (min)', related='agenda_id.slot_duration', readonly=True)
    days_display = fields.Char('Días', related='agenda_id.days_display', readonly=True)
    
    # Resultados
    estimated_slots = fields.Integer('Turnos Estimados', compute='_compute_estimated_slots')
    
    @api.constrains('date_from', 'date_to')
    def _check_dates(self):
        for record in self:
            if record.date_to < record.date_from:
                raise ValidationError('La fecha hasta debe ser mayor o igual a la fecha desde.')
    
    @api.depends('date_from', 'date_to', 'agenda_id')
    def _compute_estimated_slots(self):
        for wizard in self:
            if not wizard.date_from or not wizard.date_to or not wizard.agenda_id:
                wizard.estimated_slots = 0
                continue
            
            # Calcular días entre fechas
            delta = wizard.date_to - wizard.date_from
            total_days = delta.days + 1
            
            # Contar días seleccionados en la agenda
            selected_days = len(wizard.agenda_id.get_selected_days())
            
            # Calcular slots por día
            if wizard.agenda_id.slot_duration > 0:
                time_range = (wizard.agenda_id.time_to - wizard.agenda_id.time_from) * 60  # en minutos
                slots_per_day = int(time_range / wizard.agenda_id.slot_duration)
            else:
                slots_per_day = 0
            
            # Estimación aproximada (asume distribución uniforme de días)
            weeks = total_days / 7
            wizard.estimated_slots = int(weeks * selected_days * slots_per_day)
    
    def action_generate(self):
        """Genera los turnos según la agenda y el rango de fechas"""
        self.ensure_one()
        
        if not self.agenda_id:
            raise UserError('Debe seleccionar una agenda.')
        
        Appointment = self.env['medical.appointment']
        agenda = self.agenda_id
        
        # Obtener días seleccionados
        selected_days = agenda.get_selected_days()
        if not selected_days:
            raise UserError('La agenda no tiene días seleccionados.')
        
        # Mapeo de día de semana (0=Lunes en agenda, 0=Lunes en Python)
        day_map = {day_num: day_num for day_num, _ in selected_days}
        
        created_count = 0
        skipped_count = 0
        errors = []
        
        # Iterar sobre cada día en el rango
        current_date = self.date_from
        while current_date <= self.date_to:
            # Verificar si este día está en los días seleccionados
            weekday = str(current_date.weekday())  # 0=Lunes, 6=Domingo
            
            if weekday in [day_num for day_num, _ in selected_days]:
                # Generar slots para este día
                current_time = agenda.time_from
                
                while current_time < agenda.time_to:
                    # Verificar si ya existe un turno
                    existing = Appointment.search([
                        ('doctor_id', '=', agenda.doctor_id.id),
                        ('appointment_date', '=', current_date),
                        ('appointment_time', '=', current_time),
                    ], limit=1)
                    
                    if existing:
                        skipped_count += 1
                    else:
                        try:
                            vals = {
                                'doctor_id': agenda.doctor_id.id,
                                'appointment_date': current_date,
                                'appointment_time': current_time,
                                'duration': agenda.slot_duration,
                                'location_id': agenda.location_id.id if agenda.location_id else False,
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
                    current_time += agenda.slot_duration / 60.0
            
            # Avanzar al siguiente día
            current_date += timedelta(days=1)
        
        # Mensaje de resultado
        message = f'Generación completada:\n'
        message += f'- Turnos creados: {created_count}\n'
        message += f'- Turnos omitidos (ya existían): {skipped_count}\n'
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
