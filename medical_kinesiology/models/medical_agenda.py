from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MedicalAgendaKinesiology(models.Model):
    _inherit = 'medical.agenda'

    agenda_type = fields.Selection(
        selection_add=[('kinesiology', 'Kinesiología')],
        ondelete={'kinesiology': 'set default'},
    )

    concurrent_capacity = fields.Integer(
        'Cupo Simultáneo', default=1,
        help='Cantidad máxima de pacientes que pueden atenderse en el mismo horario. '
             'Solo aplica para agendas de kinesiología (máximo 3).',
    )

    @api.constrains('concurrent_capacity', 'agenda_type')
    def _check_concurrent_capacity(self):
        for record in self:
            if record.agenda_type == 'kinesiology':
                if record.concurrent_capacity < 1 or record.concurrent_capacity > 3:
                    raise ValidationError(
                        'El cupo simultáneo para kinesiología debe ser entre 1 y 3.'
                    )
            else:
                if record.concurrent_capacity != 1:
                    raise ValidationError(
                        'El cupo simultáneo solo puede ser mayor a 1 para agendas de kinesiología.'
                    )

    @api.onchange('agenda_type')
    def _onchange_agenda_type_kinesiology(self):
        if self.agenda_type == 'kinesiology':
            self.modality_id = False
        elif self.agenda_type != 'kinesiology':
            if self.concurrent_capacity > 1:
                self.concurrent_capacity = 1
