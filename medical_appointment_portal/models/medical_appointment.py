# -*- coding: utf-8 -*-
from odoo import models, fields, api


class MedicalAppointment(models.Model):
    _inherit = 'medical.appointment'

    access_token = fields.Char('Access Token', copy=False)

    def _compute_access_url(self):
        super(MedicalAppointment, self)._compute_access_url()
        for appointment in self:
            appointment.access_url = '/my/turnos/%s' % appointment.id

    def _get_report_base_filename(self):
        self.ensure_one()
        return 'Turno-%s' % self.name

    def _generate_access_token(self):
        for appointment in self:
            appointment.access_token = self.env['ir.attachment']._generate_access_token()

    @api.model_create_multi
    def create(self, vals_list):
        appointments = super(MedicalAppointment, self).create(vals_list)
        for appointment in appointments:
            if not appointment.access_token:
                appointment._generate_access_token()
        return appointments
