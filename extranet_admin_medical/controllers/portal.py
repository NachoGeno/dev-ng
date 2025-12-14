# -*- coding: utf-8 -*-
from odoo import http, _
from odoo.http import request
import base64
import json
import logging

_logger = logging.getLogger(__name__)

class AdminMedicalPortal(http.Controller):
    
    @http.route(['/my/admin/qr-generator'], type='http', auth='user', website=True)
    def admin_qr_generator(self, **kwargs):
        """ Render the QR Generator form """
        partner = request.env.user.partner_id
        if not partner.is_administrative:
            return request.redirect('/my')
            
        values = {
            'page_name': 'qr_generator',
            'error': kwargs.get('error'),
            'no_footer': True,
        }
        return request.render("extranet_admin_medical.portal_qr_generator", values)

    @http.route(['/my/admin/qr-generator/preview'], type='json', auth='user', website=True)
    def admin_qr_generator_preview(self, qr_type, patient_dni=False):
        """ Calculate and return the URL for preview """
        try:
            # Use transient record to leverage existing logic
            generator = request.env['medical.qr.generator'].sudo().new({
                'qr_type': qr_type,
                'patient_dni': patient_dni if qr_type == 'personalized' else False,
            })
            generator._compute_generated_url()
            return {'url': generator.generated_url}
        except Exception as e:
            return {'error': str(e)}

    @http.route(['/my/admin/qr-generator/submit'], type='http', auth='user', website=True, methods=['POST'])
    def admin_qr_generator_submit(self, **post):
        """ Generate and download the PDF """
        partner = request.env.user.partner_id
        if not partner.is_administrative:
            return request.redirect('/my')

        try:
            qr_type = post.get('qr_type')
            patient_dni = post.get('patient_dni')
            paper_format = post.get('paper_format')

            # Create record and generate PDF
            generator = request.env['medical.qr.generator'].sudo().create({
                'qr_type': qr_type,
                'patient_dni': patient_dni if qr_type == 'personalized' else False,
                'paper_format': paper_format,
            })
            
            # generate_qr_pdf returns an action dict if successful OR if failed (notification)
            # We need to check if it returned an error notification
            result = generator.generate_qr_pdf()
            
            if isinstance(result, dict) and result.get('tag') == 'display_notification':
                # It failed, extract message
                error_msg = result.get('params', {}).get('message', 'Unknown Error')
                _logger.error(f"PDF Generation Failed in Backend: {error_msg}")
                return request.redirect(f'/my/admin/qr-generator?error={error_msg}')
            
            if not generator.pdf_data:
                _logger.error("PDF Data is empty but no error returned")
                return request.redirect('/my/admin/qr-generator?error=PDFGenerationFailed_NoData')

            pdf_content = base64.b64decode(generator.pdf_data)
            
            # Filename
            if qr_type == 'generic':
                filename = f"QR_Generico_{paper_format}.pdf"
            else:
                filename = f"QR_{patient_dni}_{paper_format}.pdf"

            headers = [
                ('Content-Type', 'application/pdf'),
                ('Content-Disposition', f'attachment; filename={filename}'),
                ('Content-Length', len(pdf_content))
            ]
            return request.make_response(pdf_content, headers)
            
        except Exception as e:
            _logger.exception("Error generating QR PDF")
            return request.redirect(f'/my/admin/qr-generator?error={str(e)}')
