from odoo import models, fields, api


class MaintenanceRequest(models.Model):
    _inherit = 'maintenance.request'

    reporter_user_id = fields.Many2one(
        'res.users',
        string='Reportado por',
        help='Usuario que reportó el problema'
    )
    reporter_phone = fields.Char(
        string='Teléfono de contacto'
    )
    reporter_email = fields.Char(
        string='Email de contacto'
    )
    priority_level = fields.Selection([
        ('low', 'Baja'),
        ('normal', 'Normal'),
        ('urgent', 'Urgente'),
    ], string='Prioridad', default='normal')
    
    attachment_ids = fields.Many2many(
        'ir.attachment',
        'maintenance_request_attachment_rel',
        'request_id',
        'attachment_id',
        string='Fotos del problema'
    )
    
    created_from_qr = fields.Boolean(
        string='Creado desde QR',
        default=False,
        help='Indica si la solicitud fue creada escaneando el QR del equipo'
    )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for record in records:
            if record.created_from_qr and record.maintenance_team_id:
                record._send_notification_to_team()
        return records

    def _send_notification_to_team(self):
        """Envía notificación por email al equipo de mantenimiento"""
        self.ensure_one()
        template = self.env.ref(
            'maintenance_equipment_qr.mail_template_maintenance_request_created',
            raise_if_not_found=False
        )
        if template:
            template.send_mail(self.id, force_send=True)
