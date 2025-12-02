# -*- coding: utf-8 -*-
from odoo import models, fields, api
import qrcode
import io
import base64
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, A5, A6
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
import logging

_logger = logging.getLogger(__name__)

class QRGenerator(models.TransientModel):
    _name = 'medical.qr.generator'
    _description = 'Generador de Códigos QR para Portal Médico'
    
    # Tipo de QR
    qr_type = fields.Selection([
        ('generic', 'QR Genérico (solo código de estudio)'),
        ('personalized', 'QR Personalizado (DNI + código)')
    ], string='Tipo de QR', default='generic', required=True)
    
    # DNI del paciente (solo para QR personalizado)
    patient_dni = fields.Char(
        string='DNI del Paciente',
        help='DNI del paciente para QR personalizado'
    )
    
    # Formato de papel
    paper_format = fields.Selection([
        ('A4', 'A4 (210 x 297 mm)'),
        ('A5', 'A5 (148 x 210 mm)'),
        ('A6', 'A6 (105 x 148 mm)')
    ], string='Formato de Papel', required=True)
    
    @api.model
    def default_get(self, fields_list):
        """Cargar formato por defecto desde configuración"""
        res = super(QRGenerator, self).default_get(fields_list)
        
        if 'paper_format' in fields_list:
            default_format = self.env['ir.config_parameter'].sudo().get_param('medical_qr.paper_format', 'A4')
            res['paper_format'] = default_format
        
        return res
    
    @api.onchange('qr_type')
    def _onchange_qr_type(self):
        """Limpiar DNI cuando se cambia a genérico"""
        if self.qr_type == 'generic':
            self.patient_dni = False
    
    def _get_page_size(self):
        """Obtener tamaño de página según formato"""
        sizes = {
            'A4': A4,
            'A5': A5,
            'A6': A6
        }
        return sizes.get(self.paper_format, A4)
    
    def _generate_qr_code(self, url):
        """Generar código QR y retornarlo como imagen en base64"""
        try:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(url)
            qr.make(fit=True)
            
            # Crear imagen del QR
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Convertir a base64
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            img_data = base64.b64encode(buffer.getvalue()).decode()
            
            return img_data
        except Exception as e:
            _logger.error(f"Error generando QR: {str(e)}")
            return False
    
    def _build_url(self):
        """Construir URL según el tipo de QR"""
        IrConfigParameter = self.env['ir.config_parameter'].sudo()
        
        # Obtener URL base
        base_url = IrConfigParameter.get_param('medical_qr.portal_url', 'https://imacsalta.com/my/studies')
        
        # Obtener código de acceso actual
        access_code = IrConfigParameter.get_param('medical_portal.access_code', '1234')
        
        if self.qr_type == 'generic':
            # QR genérico: usar ruta específica para formulario simplificado
            url = f"{base_url}/qr?access_code={access_code}"
        else:
            # QR personalizado: pre-llena DNI y código
            if not self.patient_dni:
                raise ValueError("DNI del paciente es requerido para QR personalizado")
            url = f"{base_url}?dni={self.patient_dni}&access_code={access_code}"
        
        return url
    
    def _generate_pdf(self, qr_image_data, url):
        """Generar PDF con QR, logo e instrucciones"""
        try:
            buffer = io.BytesIO()
            page_size = self._get_page_size()
            width, height = page_size
            
            # Crear PDF
            p = canvas.Canvas(buffer, pagesize=page_size)
            
            # Obtener configuración
            IrConfigParameter = self.env['ir.config_parameter'].sudo()
            company_logo = IrConfigParameter.get_param('medical_qr.company_logo', False)
            instructions = IrConfigParameter.get_param('medical_qr.instructions', '')
            
            # Posiciones según formato
            if self.paper_format == 'A4':
                logo_y = height - 80
                qr_y = height - 300
                text_y = 200
                qr_size = 150
            elif self.paper_format == 'A5':
                logo_y = height - 60
                qr_y = height - 220
                text_y = 120
                qr_size = 120
            else:  # A6
                logo_y = height - 40
                qr_y = height - 150
                text_y = 80
                qr_size = 80
            
            # Logo de la empresa (si existe)
            if company_logo:
                try:
                    logo_data = base64.b64decode(company_logo)
                    logo_image = ImageReader(io.BytesIO(logo_data))
                    p.drawImage(logo_image, 50, logo_y, width=100, height=50, preserveAspectRatio=True)
                except:
                    pass
            
            # Título
            p.setFont("Helvetica-Bold", 16 if self.paper_format == 'A4' else 12)
            title_text = "Portal de Estudios Médicos"
            text_width = p.stringWidth(title_text)
            p.drawString((width - text_width) / 2, logo_y - 20, title_text)
            
            # Código QR
            if qr_image_data:
                qr_data = base64.b64decode(qr_image_data)
                qr_image = ImageReader(io.BytesIO(qr_data))
                qr_x = (width - qr_size) / 2
                p.drawImage(qr_image, qr_x, qr_y, width=qr_size, height=qr_size)
            
            # URL debajo del QR
            p.setFont("Helvetica", 8 if self.paper_format == 'A6' else 10)
            url_width = p.stringWidth(url)
            p.drawString((width - url_width) / 2, qr_y - 20, url)
            
            # Instrucciones (simplificadas para PDF)
            if instructions:
                p.setFont("Helvetica", 10 if self.paper_format == 'A4' else 8)
                # Texto simplificado para PDF
                simple_text = [
                    "Instrucciones:",
                    "1. Escanee el código QR con su teléfono",
                    "2. Complete los datos solicitados",
                    "3. Acceda a sus estudios médicos"
                ]
                
                y_pos = text_y
                for line in simple_text:
                    p.drawString(50, y_pos, line)
                    y_pos -= 15
            
            p.showPage()
            p.save()
            
            pdf_data = base64.b64encode(buffer.getvalue()).decode()
            return pdf_data
            
        except Exception as e:
            _logger.error(f"Error generando PDF: {str(e)}")
            raise ValueError(f"Error generando PDF: {str(e)}")
    
    def generate_qr_pdf(self):
        """Generar QR y PDF"""
        try:
            # Validaciones
            if self.qr_type == 'personalized' and not self.patient_dni:
                raise ValueError("DNI del paciente es requerido para QR personalizado")
            
            # Construir URL
            url = self._build_url()
            
            # Generar QR
            qr_image_data = self._generate_qr_code(url)
            if not qr_image_data:
                raise ValueError("Error generando código QR")
            
            # Generar PDF
            pdf_data = self._generate_pdf(qr_image_data, url)
            
            # Guardar PDF en el registro
            self.pdf_data = pdf_data
            
            # Crear nombre del archivo
            if self.qr_type == 'generic':
                filename = f"QR_Generico_{self.paper_format}.pdf"
            else:
                filename = f"QR_{self.patient_dni}_{self.paper_format}.pdf"
            
            # Retornar acción de descarga
            return {
                'type': 'ir.actions.act_url',
                'url': f'/web/content/?model=medical.qr.generator&id={self.id}&field=pdf_data&filename={filename}&download=true',
                'target': 'new',
            }
            
        except Exception as e:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Error',
                    'message': str(e),
                    'type': 'danger',
                    'sticky': True,
                }
            }
    
    # Campo para almacenar temporalmente el PDF
    pdf_data = fields.Binary(string='PDF Data')
    
    def open_qr_generic(self):
        """Abrir formulario para QR genérico"""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Generar QR Genérico',
            'res_model': 'medical.qr.generator',
            'view_mode': 'form',
            'view_id': self.env.ref('medical_portal.view_qr_generator_form').id,
            'target': 'new',
            'context': {'default_qr_type': 'generic'}
        }
    
    def open_qr_personalized(self):
        """Abrir formulario para QR personalizado"""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Generar QR Personalizado',
            'res_model': 'medical.qr.generator',
            'view_mode': 'form',
            'view_id': self.env.ref('medical_portal.view_qr_generator_form').id,
            'target': 'new',
            'context': {'default_qr_type': 'personalized'}
        }
    
    def open_qr_config(self):
        """Abrir configuración QR"""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Configuración QR',
            'res_model': 'medical.qr.config',
            'view_mode': 'form',
            'view_id': self.env.ref('medical_portal.view_qr_config_form').id,
            'target': 'new'
        }
