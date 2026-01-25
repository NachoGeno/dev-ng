# -*- coding: utf-8 -*-
from odoo import models, fields, api
import base64
from io import BytesIO

try:
    import qrcode
    QR_AVAILABLE = True
except ImportError:
    QR_AVAILABLE = False


class MaintenanceEquipment(models.Model):
    _inherit = 'maintenance.equipment'

    qr_code = fields.Binary(
        string='Código QR',
        compute='_compute_qr_code',
        store=True
    )
    qr_code_url = fields.Char(
        string='URL del QR',
        compute='_compute_qr_code_url',
        store=True
    )

    @api.depends('id')
    def _compute_qr_code_url(self):
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        for equipment in self:
            if equipment.id:
                equipment.qr_code_url = f"{base_url}/maintenance/equipment/{equipment.id}/request"
            else:
                equipment.qr_code_url = False

    @api.depends('qr_code_url')
    def _compute_qr_code(self):
        for equipment in self:
            if equipment.qr_code_url and QR_AVAILABLE:
                qr = qrcode.QRCode(
                    version=1,
                    error_correction=qrcode.constants.ERROR_CORRECT_L,
                    box_size=10,
                    border=4,
                )
                qr.add_data(equipment.qr_code_url)
                qr.make(fit=True)
                img = qr.make_image(fill_color="black", back_color="white")
                buffer = BytesIO()
                img.save(buffer, format='PNG')
                equipment.qr_code = base64.b64encode(buffer.getvalue())
            else:
                equipment.qr_code = False

    def action_regenerate_qr(self):
        """Regenerar el código QR"""
        for equipment in self:
            equipment._compute_qr_code_url()
            equipment._compute_qr_code()
        return True

    def action_print_qr(self):
        """Abrir página para imprimir QR"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_url',
            'url': f'/maintenance/equipment/{self.id}/qr/print',
            'target': 'new',
        }
