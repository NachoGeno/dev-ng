# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from werkzeug.utils import redirect

class AdminMedicalPortal(http.Controller):
    
    @http.route(['/my/admin/qr-generator'], type='http', auth='user', website=True)
    def admin_qr_generator(self, **kwargs):
        """
        Ruta para redirigir desde el portal al generador QR en el backend.
        Solo accesible para usuarios administrativos.
        """
        # Verificar que el usuario sea administrativo
        partner = request.env.user.partner_id
        
        if not partner.is_administrative:
            return request.redirect('/my')
        
        # Obtener el ID de la acción
        action = request.env.ref('medical_portal.action_qr_main')
        menu = request.env.ref('medical_portal.menu_qr_generator')
        
        # Construir URL del backend con la acción
        url = f'/web#menu_id={menu.id}&action={action.id}'
        
        return redirect(url)
