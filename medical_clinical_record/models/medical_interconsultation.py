# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError


class MedicalInterconsultation(models.Model):
    _name = 'medical.interconsultation'
    _description = 'Interconsulta entre Especialidades'
    _inherit = ['mail.thread']
    _order = 'id desc'

    name = fields.Char(
        string='Número',
        required=True,
        copy=False,
        readonly=True,
        default='Nuevo',
    )
    episode_id = fields.Many2one(
        'medical.episode',
        string='Episodio',
        required=True,
        ondelete='cascade',
    )
    patient_id = fields.Many2one(
        related='episode_id.patient_id',
        string='Paciente',
        store=True,
    )
    clinical_record_id = fields.Many2one(
        related='episode_id.clinical_record_id',
        string='Historia Clínica',
        store=True,
    )
    requesting_doctor_id = fields.Many2one(
        'res.partner',
        string='Médico Solicitante',
        domain=[('is_doctor', '=', True)],
        required=True,
    )
    specialty_id = fields.Many2one(
        'medical.specialty',
        string='Especialidad Solicitada',
        required=True,
    )
    consulting_doctor_id = fields.Many2one(
        'res.partner',
        string='Médico Interconsultante',
        domain=[('is_doctor', '=', True)],
    )
    reason = fields.Text(
        string='Motivo de la Interconsulta',
        required=True,
    )
    priority = fields.Selection(
        selection=[
            ('normal', 'Normal'),
            ('urgent', 'Urgente'),
            ('emergency', 'Emergencia'),
        ],
        string='Prioridad',
        default='normal',
        required=True,
    )
    response = fields.Html(
        string='Respuesta Clínica',
    )
    response_date = fields.Datetime(
        string='Fecha de Respuesta',
        readonly=True,
    )
    state = fields.Selection(
        selection=[
            ('draft', 'Borrador'),
            ('notified', 'Notificada'),
            ('accepted', 'Aceptada'),
            ('responded', 'Respondida'),
            ('closed', 'Cerrada'),
            ('cancelled', 'Cancelada'),
        ],
        string='Estado',
        default='draft',
        required=True,
        tracking=True,
        index=True,
    )
    has_plus = fields.Boolean(
        string='Cobra Plus',
        default=False,
    )
    plus_amount = fields.Float(
        string='Monto Plus',
    )
    prestadora_id = fields.Many2one(
        'medical.prestadora',
        string='Prestadora',
    )
    notes = fields.Text(
        string='Notas',
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'medical.interconsultation') or 'Nuevo'
        return super().create(vals_list)

    def action_notify(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError('Solo se pueden notificar interconsultas en borrador.')
            doctors = self.env['res.partner'].search([
                ('is_doctor', '=', True),
                ('specialty_ids', 'in', rec.specialty_id.id),
            ])
            body = (
                f'<p>Nueva interconsulta solicitada:</p>'
                f'<ul>'
                f'<li><b>Paciente:</b> {rec.patient_id.name}</li>'
                f'<li><b>Especialidad:</b> {rec.specialty_id.name}</li>'
                f'<li><b>Solicitante:</b> {rec.requesting_doctor_id.name}</li>'
                f'<li><b>Prioridad:</b> {dict(rec._fields["priority"].selection).get(rec.priority, rec.priority)}</li>'
                f'<li><b>Motivo:</b> {rec.reason}</li>'
                f'</ul>'
            )
            rec.message_post(
                body=body,
                message_type='notification',
                partner_ids=doctors.ids,
                subtype_xmlid='mail.mt_note',
            )
            rec.write({'state': 'notified'})
            if rec.clinical_record_id:
                rec.clinical_record_id.log_event(
                    'interconsultation_notified',
                    f'Interconsulta notificada - {rec.specialty_id.name}',
                    f'Solicitante: {rec.requesting_doctor_id.name}\nMotivo: {rec.reason}',
                    ref_model='medical.interconsultation',
                    ref_id=rec.id,
                )

    def action_accept(self):
        for rec in self:
            if rec.state != 'notified':
                raise UserError('Solo se pueden aceptar interconsultas notificadas.')
            if rec.consulting_doctor_id:
                raise UserError('Esta interconsulta ya tiene un médico interconsultante asignado.')
            rec.write({
                'state': 'accepted',
                'consulting_doctor_id': self.env.user.partner_id.id,
            })

    def action_respond(self):
        for rec in self:
            if rec.state != 'accepted':
                raise UserError('Solo se pueden responder interconsultas aceptadas.')
            if not rec.response:
                raise UserError('Debe completar la respuesta clínica antes de responder.')
            rec.write({
                'state': 'responded',
                'response_date': fields.Datetime.now(),
            })
            if rec.clinical_record_id:
                rec.clinical_record_id.log_event(
                    'interconsultation_responded',
                    f'Interconsulta respondida - {rec.specialty_id.name}',
                    f'Interconsultante: {rec.consulting_doctor_id.name}',
                    ref_model='medical.interconsultation',
                    ref_id=rec.id,
                )

    def action_close(self):
        for rec in self:
            if rec.state != 'responded':
                raise UserError('Solo se pueden cerrar interconsultas respondidas.')
            user_partner = self.env.user.partner_id
            if user_partner not in (rec.requesting_doctor_id | rec.episode_id.doctor_id):
                raise UserError(
                    'Solo el médico solicitante o el médico del episodio puede cerrar la interconsulta.'
                )
            rec.write({'state': 'closed'})

    def action_cancel(self):
        for rec in self:
            if rec.state == 'closed':
                raise UserError('No se puede cancelar una interconsulta cerrada.')
            rec.write({'state': 'cancelled'})
