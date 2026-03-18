# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError


class MedicalOrder(models.Model):
    _name = 'medical.order'
    _description = 'Orden Médica'
    _inherit = ['mail.thread']
    _order = 'date desc, id desc'

    name = fields.Char(
        string='Número',
        required=True,
        copy=False,
        readonly=True,
        default='Nuevo',
    )

    # ── Tipo de orden ──
    order_type = fields.Selection([
        ('laboratory', 'Laboratorio'),
        ('imaging', 'Diagnóstico por Imágenes'),
        ('interconsultation', 'Interconsulta'),
        ('procedure', 'Procedimiento'),
        ('other', 'Otro'),
    ], string='Tipo de Orden', required=True, tracking=True, index=True)

    # ── Estado ──
    state = fields.Selection([
        ('draft', 'Borrador'),
        ('requested', 'Solicitada'),
        ('in_progress', 'En Proceso'),
        ('reported', 'Informada'),
        ('cancelled', 'Anulada'),
    ], string='Estado', default='draft', required=True, tracking=True, index=True)

    # ── Prioridad ──
    priority = fields.Selection([
        ('normal', 'Normal'),
        ('urgent', 'Urgente'),
        ('emergency', 'Emergencia'),
    ], string='Prioridad', default='normal', required=True, tracking=True)

    # ── Relaciones ──
    episode_id = fields.Many2one(
        'medical.episode',
        string='Episodio',
        index=True,
        tracking=True,
    )
    patient_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        required=True,
        domain=[('is_patient', '=', True)],
        index=True,
        tracking=True,
    )
    clinical_record_id = fields.Many2one(
        'medical.clinical.record',
        string='Historia Clínica',
        index=True,
    )

    # ── Solicitud ──
    date = fields.Datetime(
        string='Fecha de Solicitud',
        default=fields.Datetime.now,
        required=True,
        tracking=True,
    )
    requesting_doctor_id = fields.Many2one(
        'res.partner',
        string='Médico Solicitante',
        domain=[('is_doctor', '=', True)],
        tracking=True,
    )
    requesting_specialty = fields.Char(
        string='Especialidad Solicitante (obsoleto)',
        deprecated=True,
    )
    requesting_specialty_id = fields.Many2one(
        'medical.specialty',
        string='Especialidad Solicitante',
        help='Especialidad del médico que solicita la orden',
    )
    presumptive_diagnosis = fields.Text(
        string='Diagnóstico Presuntivo',
    )
    description = fields.Text(
        string='Descripción / Estudios Solicitados',
        help='Detalle de lo que se solicita (ej: Hemograma completo, Rx Tórax F/P, etc.)',
    )

    # ── Ejecución ──
    executing_doctor_id = fields.Many2one(
        'res.partner',
        string='Profesional Ejecutor / Informante',
        domain=[('is_doctor', '=', True)],
        tracking=True,
    )
    execution_date = fields.Datetime(
        string='Fecha de Realización',
        tracking=True,
    )

    # ── Resultado / Informe ──
    result = fields.Html(
        string='Resultado / Informe',
        help='Texto libre del resultado o informe',
    )
    attachment_ids = fields.Many2many(
        'ir.attachment',
        'medical_order_attachment_rel',
        'order_id',
        'attachment_id',
        string='Archivos Adjuntos',
        help='Resultados de laboratorio, imágenes, informes escaneados',
    )

    # ── Campos específicos por tipo ──
    # Imágenes
    exam_type = fields.Char(
        string='Tipo de Examen',
        help='Ej: Rx Tórax, Ecografía Abdominal, TAC, RMN',
    )
    # Laboratorio
    lab_origin = fields.Selection([
        ('internal', 'Interno'),
        ('external', 'Externo'),
    ], string='Origen', default='internal')
    # Interconsulta
    specialty_id = fields.Many2one(
        'medical.specialty',
        string='Especialidad Consultada',
        help='Especialidad a la que se solicita la interconsulta',
    )
    interconsultation_id = fields.Many2one(
        'medical.interconsultation',
        string='Interconsulta Generada',
        readonly=True,
        copy=False,
        ondelete='set null',
    )

    # ── Notas ──
    notes = fields.Text(string='Observaciones')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'medical.order') or 'Nuevo'
            # Auto-asignar HC
            if vals.get('patient_id') and not vals.get('clinical_record_id'):
                cr = self.env['medical.clinical.record'].get_or_create(vals['patient_id'])
                vals['clinical_record_id'] = cr.id
        return super().create(vals_list)

    def action_request(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError('Solo se pueden solicitar órdenes en borrador.')

            vals = {'state': 'requested'}

            if rec.order_type == 'interconsultation':
                if not rec.specialty_id:
                    raise UserError(
                        'Debe indicar la Especialidad Consultada para generar la interconsulta.'
                    )
                if not rec.description:
                    raise UserError(
                        'Debe indicar el Motivo en la descripción de la orden.'
                    )
                ic = self.env['medical.interconsultation'].create({
                    'episode_id': rec.episode_id.id if rec.episode_id else False,
                    'requesting_doctor_id': rec.requesting_doctor_id.id if rec.requesting_doctor_id else False,
                    'specialty_id': rec.specialty_id.id,
                    'priority': rec.priority,
                    'reason': rec.description,
                    'notes': rec.notes or False,
                })
                ic.action_notify()
                vals['interconsultation_id'] = ic.id

            rec.write(vals)

    def action_in_progress(self):
        for rec in self:
            if rec.state != 'requested':
                raise UserError('Solo se pueden poner en proceso órdenes solicitadas.')
            rec.write({'state': 'in_progress'})

    def action_report(self):
        for rec in self:
            if rec.state not in ('requested', 'in_progress'):
                raise UserError('Solo se pueden informar órdenes solicitadas o en proceso.')
            rec.write({
                'state': 'reported',
                'execution_date': rec.execution_date or fields.Datetime.now(),
            })
            # Log en HC
            if rec.clinical_record_id:
                type_label = dict(rec._fields['order_type'].selection).get(rec.order_type, '')
                rec.clinical_record_id.log_event(
                    'note',
                    f'Orden {type_label} informada - {rec.name}',
                    f'Solicitante: {rec.requesting_doctor_id.name if rec.requesting_doctor_id else "-"}\n'
                    f'Ejecutor: {rec.executing_doctor_id.name if rec.executing_doctor_id else "-"}',
                    ref_model='medical.order',
                    ref_id=rec.id,
                )

    def action_cancel(self):
        for rec in self:
            if rec.state == 'cancelled':
                raise UserError('La orden ya está anulada.')
            rec.write({'state': 'cancelled'})

    def action_draft(self):
        for rec in self:
            if rec.state != 'cancelled':
                raise UserError('Solo se pueden reabrir órdenes anuladas.')
            rec.write({'state': 'draft'})
