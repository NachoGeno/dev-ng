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
    
    # URL generada (campo computado)
    generated_url = fields.Char(
        string='URL Generada',
        compute='_compute_generated_url',
        help='URL que será codificada en el QR'
    )
    
    @api.model
    def default_get(self, fields_list):
        """Cargar formato por defecto desde configuración"""
        res = super(QRGenerator, self).default_get(fields_list)
        
        if 'paper_format' in fields_list:
            default_format = self.env['ir.config_parameter'].sudo().get_param('medical_qr.paper_format', 'A4')
            res['paper_format'] = default_format
        
        return res
    
    @api.depends('qr_type', 'patient_dni')
    def _compute_generated_url(self):
        """Computar URL generada según el tipo de QR"""
        for record in self:
            try:
                if record.qr_type == 'personalized' and not record.patient_dni:
                    record.generated_url = "Ingrese el DNI para generar la URL"
                else:
                    record.generated_url = record._build_url()
            except Exception as e:
                record.generated_url = f"Error: {str(e)}"
    
    @api.onchange('qr_type', 'patient_dni')
    def _onchange_qr_fields(self):
        """Limpiar DNI cuando se cambia a genérico y recalcular URL"""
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
        base_url = IrConfigParameter.get_param('medical_qr.portal_url', 'https://imacsalta.com/my/studies').rstrip('/')
        
        # Asegurar que la URL apunta al portal de estudios
        if not base_url.endswith('/my/studies'):
            portal_url = f"{base_url}/my/studies"
        else:
            portal_url = base_url
        
        # Obtener código de acceso actual
        access_code = IrConfigParameter.get_param('medical_portal.access_code', '1234')
        
        if self.qr_type == 'generic':
            # QR genérico: usar ruta específica para formulario simplificado
            url = f"{portal_url}/qr?access_code={access_code}"
        else:
            # QR personalizado: apuntar directamente a la vista de validación (view)
            if not self.patient_dni:
                raise ValueError("DNI del paciente es requerido para QR personalizado")
                
            # Para el personalizado, queremos ir a /my/studies directamente
            # AGREGADO: source=qr_personalized para diferenciar en los logs
            url = f"{portal_url}?dni={self.patient_dni}&access_code={access_code}&source=qr_personalized"
        
        return url
    
    def _generate_pdf(self, qr_image_data, url):
        """Generar PDF con QR, logo e instrucciones"""
        try:
            buffer = io.BytesIO()
            page_size = self._get_page_size()
            width, height = page_size
            
            # Crear PDF
            p = canvas.Canvas(buffer, pagesize=page_size)
            
            # Inicializar parámetros por defecto si no existen
            self.env['medical.qr.config']._init_default_params()
            
            # Obtener configuración
            IrConfigParameter = self.env['ir.config_parameter'].sudo()
            company_logo = IrConfigParameter.get_param('medical_qr.company_logo', False)
            instructions = IrConfigParameter.get_param('medical_qr.instructions', 'Podrá acceder a su estudio de inmediato. El informe estará disponible dentro de las próximas 48 horas.')
            
            # Posiciones según formato - QR mucho más grande y mejor distribución
            if self.paper_format == 'A4':
                logo_y = height - 80
                title_y = height - 130
                qr_y = height - 450  # Más abajo para QR más grande
                instructions_y = qr_y - 250  # Más espacio para texto
                qr_size = 250  # QR mucho más grande (doble)
                qr_x = (width - qr_size) / 2  # Centrar QR
                logo_size = (120, 60)
                max_text_width = 400  # Ancho máximo del texto
            elif self.paper_format == 'A5':
                logo_y = height - 60
                title_y = height - 100
                qr_y = height - 320
                instructions_y = qr_y - 200
                qr_size = 200  # QR más grande
                qr_x = (width - qr_size) / 2  # Centrar QR
                logo_size = (100, 50)
                max_text_width = 300
            else:  # A6
                qr_size = 140
                logo_size = (120, 60)

                # Margen superior profesional ~12 mm
                top_margin = 34

                # Centrado perfecto del QR (eje X & Y)
                qr_y = (height - qr_size) / 2
                qr_x = (width - qr_size) / 2

                # Título centrado arriba del QR
                title_y = qr_y + qr_size + 20

                # Logo centrado arriba del título
                logo_y = title_y + 40
                logo_x = (width - logo_size[0]) / 2

                # Información centrada debajo del QR
                instructions_y = qr_y - 40

                # Límite inferior seguro
                if instructions_y < 60:
                    instructions_y = 60

                max_text_width = width - 30
            
            # Logo centrado
            if company_logo:
                try:
                    logo_data = base64.b64decode(company_logo)
                    logo_image = ImageReader(io.BytesIO(logo_data))
                    logo_x = (width - logo_size[0]) / 2  # Centrar logo
                    p.drawImage(logo_image, logo_x, logo_y, width=logo_size[0], height=logo_size[1], preserveAspectRatio=True)
                except:
                    pass
            
            # Título centrado
            if self.paper_format == 'A4':
                p.setFont("Helvetica-Bold", 16)
            elif self.paper_format == 'A5':
                p.setFont("Helvetica-Bold", 12)
            else:  # A6
                p.setFont("Helvetica-Bold", 11)  # Fuente más grande para A6
            
            title_text = "Portal de Estudios Médicos"
            text_width = p.stringWidth(title_text)
            p.drawString((width - text_width) / 2, title_y, title_text)
            
            # Código QR centrado
            if qr_image_data:
                qr_data = base64.b64decode(qr_image_data)
                qr_image = ImageReader(io.BytesIO(qr_data))
                p.drawImage(qr_image, qr_x, qr_y, width=qr_size, height=qr_size)
            
            # Información justo debajo del QR
            if self.paper_format == 'A4':
                p.setFont("Helvetica-Bold", 14)
            elif self.paper_format == 'A5':
                p.setFont("Helvetica-Bold", 12)
            else:  # A6
                p.setFont("Helvetica-Bold", 11)  # Fuente optimizada para A6
                
            info_title = "Información:"
            title_width = p.stringWidth(info_title)
            p.drawString((width - title_width) / 2, instructions_y, info_title)
            
            # Configurar fuente y espaciado para el texto
            if self.paper_format == 'A4':
                p.setFont("Helvetica", 12)
                line_spacing = 18
            elif self.paper_format == 'A5':
                p.setFont("Helvetica", 10)
                line_spacing = 16
            else:  # A6
                p.setFont("Helvetica", 9)  # Fuente optimizada para A6
                line_spacing = 12  # Espaciado más compacto para que quepa
            
            # Usar instrucciones de la configuración o texto por defecto
            if instructions:
                # Limpiar HTML y entidades HTML
                import re
                import html
                
                # Primero decodificar entidades HTML (&nbsp;, &amp;, etc.)
                clean_text = html.unescape(instructions)
                # Luego eliminar etiquetas HTML
                clean_text = re.sub('<[^<]+?>', '', clean_text)
                # Eliminar espacios extra y saltos de línea
                clean_text = re.sub(r'\s+', ' ', clean_text).strip()
                
                # Dividir texto en palabras para ajustar líneas
                words = clean_text.split()
                lines = []
                current_line = ""
                
                for word in words:
                    test_line = current_line + (" " if current_line else "") + word
                    if p.stringWidth(test_line) <= max_text_width:
                        current_line = test_line
                    else:
                        if current_line:
                            lines.append(current_line)
                        current_line = word
                
                if current_line:
                    lines.append(current_line)
                    
            else:
                # Texto por defecto si no hay configuración
                lines = [
                    "Podrá acceder a su estudio de inmediato.",
                    "El informe estará disponible dentro de",
                    "las próximas 48 horas."
                ]
            
            # Dibujar las líneas centradas
            if self.paper_format == 'A6':
                y_pos = instructions_y - 20
            else:
                y_pos = instructions_y - 35
            for line in lines:
                if line.strip():  # Solo procesar líneas no vacías
                    line_width = p.stringWidth(line)
                    p.drawString((width - line_width) / 2, y_pos, line)
                    y_pos -= line_spacing
            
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
            
            # Retornar acción para abrir PDF en ventana de impresión
            return {
                'type': 'ir.actions.act_url',
                'url': f'/web/content/?model=medical.qr.generator&id={self.id}&field=pdf_data&filename={filename}&download=false',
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
            'view_id': self.env.ref('medical_portal.view_qr_generator_generic_form').id,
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
            'view_id': self.env.ref('medical_portal.view_qr_generator_personalized_form').id,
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
