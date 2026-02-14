# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MedicalResourceOccupation(models.Model):
    _name = 'medical.resource.occupation'
    _description = 'Ocupación de Recurso Médico'
    _order = 'start_datetime desc'
    _inherit = ['mail.thread']

    resource_id = fields.Many2one(
        'medical.resource',
        string='Recurso',
        required=True,
        ondelete='restrict',
        index=True,
        tracking=True
    )
    resource_type_id = fields.Many2one(
        'medical.resource.type',
        string='Tipo de Recurso',
        related='resource_id.resource_type_id',
        store=True,
        readonly=True
    )
    branch_id = fields.Many2one(
        'medical.branch',
        string='Sucursal',
        related='resource_id.branch_id',
        store=True,
        readonly=True
    )
    sector_id = fields.Many2one(
        'medical.sector',
        string='Sector',
        related='resource_id.sector_id',
        store=True,
        readonly=True
    )

    patient_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        domain=[('is_patient', '=', True)],
        index=True,
        tracking=True
    )
    doctor_id = fields.Many2one(
        'res.partner',
        string='Médico Responsable',
        domain=[('is_doctor', '=', True)],
        index=True,
        tracking=True
    )

    start_datetime = fields.Datetime(
        string='Inicio',
        required=True,
        default=fields.Datetime.now,
        tracking=True
    )
    end_datetime = fields.Datetime(
        string='Fin',
        tracking=True,
        help='Vacío indica ocupación activa'
    )
    planned_end_datetime = fields.Datetime(
        string='Fin Planificado',
        help='Fecha/hora estimada de finalización'
    )

    state = fields.Selection([
        ('active', 'Activa'),
        ('done', 'Finalizada'),
        ('cancelled', 'Cancelada'),
    ], string='Estado', default='active', required=True, tracking=True, index=True)

    occupation_type = fields.Selection([
        ('internacion', 'Internación'),
        ('cirugia', 'Cirugía'),
        ('guardia', 'Guardia'),
        ('terapia_intensiva', 'Terapia Intensiva'),
        ('otro', 'Otro'),
    ], string='Tipo de Ocupación', required=True, default='otro', tracking=True)

    diagnosis = fields.Text(
        string='Diagnóstico / Motivo'
    )
    notes = fields.Text(
        string='Notas'
    )

    duration_hours = fields.Float(
        string='Duración (horas)',
        compute='_compute_duration_hours',
        store=True
    )

    gantt_end_datetime = fields.Datetime(
        string='Fin (Gantt)',
        compute='_compute_gantt_end_datetime',
        store=True,
        help='Campo auxiliar para vista Gantt: usa end_datetime, planned_end_datetime, o now+1h como fallback'
    )

    # --- Computes ---

    @api.depends('resource_id', 'patient_id', 'start_datetime')
    def _compute_display_name(self):
        for rec in self:
            parts = []
            if rec.resource_id:
                parts.append(rec.resource_id.name)
            if rec.patient_id:
                parts.append(rec.patient_id.name)
            if rec.start_datetime:
                parts.append(rec.start_datetime.strftime('%d/%m/%Y %H:%M'))
            rec.display_name = ' - '.join(parts) if parts else 'Nueva Ocupación'

    @api.depends('end_datetime', 'planned_end_datetime', 'state', 'start_datetime')
    def _compute_gantt_end_datetime(self):
        now = fields.Datetime.now()
        for rec in self:
            if rec.end_datetime:
                rec.gantt_end_datetime = rec.end_datetime
            elif rec.planned_end_datetime:
                rec.gantt_end_datetime = rec.planned_end_datetime
            elif rec.start_datetime:
                rec.gantt_end_datetime = max(rec.start_datetime + timedelta(hours=1), now)
            else:
                rec.gantt_end_datetime = now

    @api.depends('start_datetime', 'end_datetime')
    def _compute_duration_hours(self):
        for rec in self:
            if rec.start_datetime and rec.end_datetime:
                delta = rec.end_datetime - rec.start_datetime
                rec.duration_hours = delta.total_seconds() / 3600.0
            else:
                rec.duration_hours = 0.0

    # --- Constraints ---

    @api.constrains('start_datetime', 'end_datetime')
    def _check_dates(self):
        for rec in self:
            if rec.end_datetime and rec.start_datetime and rec.end_datetime < rec.start_datetime:
                raise ValidationError('La fecha de fin no puede ser anterior a la fecha de inicio.')

    @api.constrains('resource_id', 'state')
    def _check_single_active_occupation(self):
        """Single-capacity: solo 1 ocupación activa por recurso."""
        for rec in self:
            if rec.state != 'active':
                continue
            other_active = self.search([
                ('resource_id', '=', rec.resource_id.id),
                ('state', '=', 'active'),
                ('id', '!=', rec.id),
            ], limit=1)
            if other_active:
                raise ValidationError(
                    f'El recurso "{rec.resource_id.name}" ya tiene una ocupación activa. '
                    f'Finalice o cancele la ocupación existente antes de crear una nueva.'
                )

    @api.constrains('resource_id', 'state')
    def _check_operational_state(self):
        """No permitir ocupaciones en recursos fuera de servicio."""
        for rec in self:
            if rec.state != 'active':
                continue
            if rec.resource_id.operational_state != 'in_service':
                state_label = dict(
                    rec.resource_id._fields['operational_state'].selection
                ).get(rec.resource_id.operational_state, '')
                raise ValidationError(
                    f'No se puede ocupar el recurso "{rec.resource_id.name}" '
                    f'porque está en estado: {state_label}.'
                )

    @api.constrains('patient_id', 'resource_id')
    def _check_requires_patient(self):
        for rec in self:
            if rec.state != 'active':
                continue
            if rec.resource_id.resource_type_id.requires_patient and not rec.patient_id:
                raise ValidationError(
                    f'El tipo de recurso "{rec.resource_id.resource_type_id.name}" '
                    f'requiere un paciente asignado.'
                )

    @api.constrains('doctor_id', 'resource_id')
    def _check_requires_doctor(self):
        for rec in self:
            if rec.state != 'active':
                continue
            if rec.resource_id.resource_type_id.requires_doctor and not rec.doctor_id:
                raise ValidationError(
                    f'El tipo de recurso "{rec.resource_id.resource_type_id.name}" '
                    f'requiere un médico responsable.'
                )

    # --- Acciones ---

    def action_finalize(self):
        self.ensure_one()
        if self.state != 'active':
            raise ValidationError('Solo se pueden finalizar ocupaciones activas.')
        self.write({
            'state': 'done',
            'end_datetime': fields.Datetime.now(),
        })
        # Crear orden de limpieza automática
        self._create_cleaning_order()

    def _create_cleaning_order(self):
        """Crea una orden de limpieza post-ocupación para el recurso."""
        self.ensure_one()
        order = self.env['medical.cleaning.order'].create({
            'resource_id': self.resource_id.id,
            'occupation_id': self.id,
            'cleaning_type': 'post_occupation',
        })
        # Vincular la orden activa al recurso para activar estado 'cleaning'
        self.resource_id.write({'cleaning_order_id': order.id})

    def action_cancel(self):
        self.ensure_one()
        if self.state != 'active':
            raise ValidationError('Solo se pueden cancelar ocupaciones activas.')
        self.write({
            'state': 'cancelled',
            'end_datetime': fields.Datetime.now(),
        })

    def action_transfer(self):
        self.ensure_one()
        if self.state != 'active':
            raise ValidationError('Solo se pueden trasladar ocupaciones activas.')
        return {
            'name': 'Trasladar Paciente',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.resource.transfer',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_occupation_id': self.id,
                'default_new_occupation_type': self.occupation_type,
            },
        }
