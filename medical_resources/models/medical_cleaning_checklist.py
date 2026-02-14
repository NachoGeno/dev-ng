# -*- coding: utf-8 -*-
from odoo import models, fields


class MedicalCleaningChecklist(models.Model):
    _name = 'medical.cleaning.checklist'
    _description = 'Checklist de Limpieza'
    _order = 'sequence, id'

    order_id = fields.Many2one(
        'medical.cleaning.order',
        string='Orden de Limpieza',
        required=True,
        ondelete='cascade',
        index=True,
    )
    sequence = fields.Integer(string='Secuencia', default=10)
    name = fields.Char(
        string='Tarea',
        required=True,
        help='Ej: Desinfectar superficies, Cambiar sábanas, Limpiar baño',
    )
    done = fields.Boolean(string='Completado', default=False)
    done_by = fields.Many2one(
        'res.users',
        string='Realizado por',
    )
    done_datetime = fields.Datetime(string='Fecha/Hora')

    def action_toggle_done(self):
        for rec in self:
            if rec.done:
                rec.write({
                    'done': False,
                    'done_by': False,
                    'done_datetime': False,
                })
            else:
                rec.write({
                    'done': True,
                    'done_by': self.env.uid,
                    'done_datetime': fields.Datetime.now(),
                })
