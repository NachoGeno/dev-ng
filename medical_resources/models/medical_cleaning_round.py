# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MedicalCleaningRound(models.Model):
    _name = 'medical.cleaning.round'
    _description = 'Ronda de Limpieza'
    _order = 'name'
    _inherit = ['mail.thread']

    name = fields.Char(
        string='Nombre',
        required=True,
        help='Ej: Ronda matutina Piso 2, Desinfección semanal Quirófanos',
    )
    active = fields.Boolean(string='Activa', default=True)

    branch_id = fields.Many2one(
        'medical.branch',
        string='Sucursal',
        required=True,
        ondelete='restrict',
    )
    sector_id = fields.Many2one(
        'medical.sector',
        string='Piso',
        ondelete='restrict',
        domain="[('branch_id', '=', branch_id)]",
    )

    resource_ids = fields.Many2many(
        'medical.resource',
        'medical_cleaning_round_resource_rel',
        'round_id',
        'resource_id',
        string='Recursos Incluidos',
        domain="[('branch_id', '=', branch_id)]",
    )

    frequency = fields.Selection([
        ('daily', 'Diaria'),
        ('weekly', 'Semanal'),
        ('biweekly', 'Quincenal'),
        ('monthly', 'Mensual'),
    ], string='Frecuencia', required=True, default='daily')

    cleaning_type = fields.Selection([
        ('routine', 'Rutina / Ronda'),
        ('deep', 'Limpieza Profunda'),
    ], string='Tipo de Limpieza', required=True, default='routine')

    assigned_to = fields.Many2one(
        'res.users',
        string='Responsable',
        tracking=True,
    )

    checklist_template = fields.Text(
        string='Plantilla de Checklist',
        help='Una tarea por línea. Se usará como checklist al generar órdenes.\n'
             'Ej:\nDesinfectar superficies\nLimpiar pisos\nVaciar cestos',
    )

    notes = fields.Text(string='Notas')

    order_ids = fields.One2many(
        'medical.cleaning.order',
        'round_id',
        string='Órdenes Generadas',
    )
    order_count = fields.Integer(
        string='Total Órdenes',
        compute='_compute_order_count',
    )

    def _compute_order_count(self):
        for rec in self:
            rec.order_count = len(rec.order_ids)

    def action_generate_orders(self):
        """Genera órdenes de limpieza para todos los recursos de la ronda."""
        self.ensure_one()
        if not self.resource_ids:
            raise ValidationError('No hay recursos asignados a esta ronda.')

        checklist_lines = []
        if self.checklist_template:
            checklist_lines = [
                line.strip() for line in self.checklist_template.split('\n')
                if line.strip()
            ]

        orders = self.env['medical.cleaning.order']
        for resource in self.resource_ids:
            order = orders.create({
                'resource_id': resource.id,
                'round_id': self.id,
                'cleaning_type': self.cleaning_type,
                'assigned_to': self.assigned_to.id if self.assigned_to else False,
                'notes': f'Generada desde ronda: {self.name}',
            })
            for seq, line in enumerate(checklist_lines, start=1):
                self.env['medical.cleaning.checklist'].create({
                    'order_id': order.id,
                    'name': line,
                    'sequence': seq * 10,
                })
            orders |= order

        return {
            'name': 'Órdenes Generadas',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.cleaning.order',
            'view_mode': 'list,form',
            'domain': [('id', 'in', orders.ids)],
        }

    def action_view_orders(self):
        self.ensure_one()
        return {
            'name': f'Órdenes - {self.name}',
            'type': 'ir.actions.act_window',
            'res_model': 'medical.cleaning.order',
            'view_mode': 'list,form',
            'domain': [('round_id', '=', self.id)],
            'context': {'default_round_id': self.id},
        }
