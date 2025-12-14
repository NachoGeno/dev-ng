# -*- coding: utf-8 -*-
from odoo import http, _
from odoo.http import request
import base64

class AdminMedicalPortal(http.Controller):
    
    @http.route(['/my/admin/qr-generator'], type='http', auth='user', website=True)
    def admin_qr_generator(self, **kwargs):
        """
        Ruta para renderizar el formulario de generador QR en el portal.
        Solo accesible para usuarios administrativos.
        """
        partner = request.env.user.partner_id
        if not partner.is_administrative:
            return request.redirect('/my')
            
        values = {
            'page_name': 'qr_generator',
        }
        return request.render("extranet_admin_medical.portal_qr_generator", values)

    @http.route(['/my/admin/qr-generator/submit'], type='http', auth='user', website=True, methods=['POST'])
    def admin_qr_generator_submit(self, **post):
        """
        Procesar el formulario y descargar el PDF.
        """
        partner = request.env.user.partner_id
        if not partner.is_administrative:
            return request.redirect('/my')

        # Obtener datos del formulario
        qr_type = post.get('qr_type')
        patient_dni = post.get('patient_dni')
        paper_format = post.get('paper_format')

        # Crear el registro transient
        # Usamos sudo() porque los usuarios del portal pueden no tener permiso para crear transients directamente
        # o para acceder a ciertas configuraciones
        generator = request.env['medical.qr.generator'].sudo().create({
            'qr_type': qr_type,
            'patient_dni': patient_dni if qr_type == 'personalized' else False,
            'paper_format': paper_format,
        })

        # Generar el PDF
        # El método generate_qr_pdf devuelve una acción, pero también guarda el PDF en el registro
        generator.generate_qr_pdf()
        
        # Obtener el PDF generado
        if not generator.pdf_data:
            return request.redirect('/my/admin/qr-generator?error=GenerationFailed')

        pdf_content = base64.b64decode(generator.pdf_data)

        # Definir nombre del archivo
        if qr_type == 'generic':
            filename = f"QR_Generico_{paper_format}.pdf"
        else:
            filename = f"QR_{patient_dni}_{paper_format}.pdf"

        # Retornar el PDF como descarga
        headers = [
            ('Content-Type', 'application/pdf'),
            ('Content-Disposition', f'attachment; filename={filename}'),
            ('Content-Length', len(pdf_content))
        ]
        
        return request.make_response(pdf_content, headers)
