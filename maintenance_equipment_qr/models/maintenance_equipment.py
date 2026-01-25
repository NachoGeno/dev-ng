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

    qr_code = fields.Binary(string='Código QR', attachment=True)
    qr_code_url = fields.Char(string='URL del QR')

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._generate_qr()
        return records

    def _generate_qr(self):
        """Generar URL y código QR"""
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        for equipment in self:
            if equipment.id:
                url = f"{base_url}/maintenance/equipment/{equipment.id}/request"
                vals = {'qr_code_url': url}
                if QR_AVAILABLE:
                    qr = qrcode.QRCode(
                        version=1,
                        error_correction=qrcode.constants.ERROR_CORRECT_L,
                        box_size=10,
                        border=4,
                    )
                    qr.add_data(url)
                    qr.make(fit=True)
                    img = qr.make_image(fill_color="black", back_color="white")
                    buffer = BytesIO()
                    img.save(buffer, format='PNG')
                    vals['qr_code'] = base64.b64encode(buffer.getvalue())
                # Usar super().write() para evitar recursión
                super(MaintenanceEquipment, equipment).write(vals)

    def action_regenerate_qr(self):
        """Regenerar el código QR"""
        self._generate_qr()
        return True

    def action_print_qr(self):
        """Abrir página para imprimir QR"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_url',
            'url': f'/maintenance/equipment/{self.id}/qr/print',
            'target': 'new',
        }
