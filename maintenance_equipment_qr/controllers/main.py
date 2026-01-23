from odoo import http, fields
from odoo.http import request
import base64


class MaintenanceEquipmentQRController(http.Controller):

    @http.route('/maintenance/equipment/<int:equipment_id>/request', type='http', auth='user', website=True)
    def request_form(self, equipment_id, **kwargs):
        """Formulario para crear solicitud de mantenimiento (requiere login)"""
        equipment = request.env['maintenance.equipment'].sudo().browse(equipment_id)
        if not equipment.exists():
            return request.not_found()
        
        user = request.env.user
        values = {
            'equipment': equipment,
            'user': user,
            'success': kwargs.get('success'),
            'error': kwargs.get('error'),
        }
        return request.render('maintenance_equipment_qr.request_form_template', values)

    @http.route('/maintenance/equipment/<int:equipment_id>/request/submit', type='http', auth='user', website=True, methods=['POST'], csrf=True)
    def submit_request(self, equipment_id, **kwargs):
        """Procesa el formulario y crea la solicitud de mantenimiento"""
        equipment = request.env['maintenance.equipment'].sudo().browse(equipment_id)
        if not equipment.exists():
            return request.not_found()
        
        user = request.env.user
        
        description = kwargs.get('description', '').strip()
        priority = kwargs.get('priority', 'normal')
        phone = kwargs.get('phone', '').strip()
        email = kwargs.get('email', '').strip()
        
        if not description:
            return request.redirect(f'/maintenance/equipment/{equipment_id}/request?error=description')
        
        request_vals = {
            'name': f"Solicitud - {equipment.name}",
            'equipment_id': equipment.id,
            'description': description,
            'priority_level': priority,
            'reporter_user_id': user.id,
            'reporter_phone': phone,
            'reporter_email': email,
            'request_date': fields.Date.today(),
            'maintenance_team_id': equipment.maintenance_team_id.id if equipment.maintenance_team_id else False,
            'created_from_qr': True,
        }
        
        maintenance_request = request.env['maintenance.request'].sudo().create(request_vals)
        
        uploaded_files = request.httprequest.files.getlist('photos')
        if uploaded_files:
            attachments = []
            for file in uploaded_files:
                if file and file.filename:
                    file_content = file.read()
                    if file_content:
                        attachment = request.env['ir.attachment'].sudo().create({
                            'name': file.filename,
                            'type': 'binary',
                            'datas': base64.b64encode(file_content),
                            'res_model': 'maintenance.request',
                            'res_id': maintenance_request.id,
                        })
                        attachments.append(attachment.id)
            
            if attachments:
                maintenance_request.sudo().write({
                    'attachment_ids': [(6, 0, attachments)]
                })
        
        return request.redirect(f'/maintenance/equipment/{equipment_id}/request?success=1')

    @http.route('/maintenance/equipment/<int:equipment_id>/qr/print', type='http', auth='user', website=True)
    def print_qr(self, equipment_id, **kwargs):
        """Página para imprimir el QR del equipo"""
        equipment = request.env['maintenance.equipment'].browse(equipment_id)
        if not equipment.exists():
            return request.not_found()
        
        values = {
            'equipment': equipment,
        }
        return request.render('maintenance_equipment_qr.qr_print_template', values)
