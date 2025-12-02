# -*- coding: utf-8 -*-
from odoo import models, fields, api

class QRConfig(models.TransientModel):
    _name = 'medical.qr.config'
    _description = 'Configuración del Generador de QR'
    
    # URL base configurable
    portal_url = fields.Char(
        string='URL del Portal',
        default='https://imacsalta.com/my/studies',
        help='URL base del portal de estudios'
    )
    
    # Instrucciones editables
    instructions = fields.Html(
        string='Instrucciones para el Paciente',
        default="""
        <h3>Instrucciones para acceder a sus estudios:</h3>
        <ol>
            <li>Escanee este código QR con la cámara de su teléfono</li>
            <li>Se abrirá automáticamente el portal de estudios</li>
            <li>Complete los datos solicitados</li>
            <li>Podrá visualizar y descargar sus estudios</li>
        </ol>
        <p><strong>¿Necesita ayuda?</strong> Comuníquese con nosotros al teléfono de la institución.</p>
        """,
        help='Texto que aparecerá en el PDF junto al código QR'
    )
    
    # Formato de papel por defecto
    paper_format = fields.Selection([
        ('A4', 'A4 (210 x 297 mm)'),
        ('A5', 'A5 (148 x 210 mm)'),
        ('A6', 'A6 (105 x 148 mm)')
    ], string='Formato de Papel por Defecto', default='A4')
    
    # Logo de la empresa
    company_logo = fields.Binary(
        string='Logo de la Empresa',
        help='Logo que aparecerá en el PDF'
    )
    
    @api.model
    def default_get(self, fields_list):
        """Cargar valores desde parámetros del sistema"""
        res = super(QRConfig, self).default_get(fields_list)
        
        IrConfigParameter = self.env['ir.config_parameter'].sudo()
        
        if 'portal_url' in fields_list:
            res['portal_url'] = IrConfigParameter.get_param('medical_qr.portal_url', 'https://imacsalta.com/my/studies')
        
        if 'instructions' in fields_list:
            default_instructions = """
            <h3>Instrucciones para acceder a sus estudios:</h3>
            <ol>
                <li>Escanee este código QR con la cámara de su teléfono</li>
                <li>Se abrirá automáticamente el portal de estudios</li>
                <li>Complete los datos solicitados</li>
                <li>Podrá visualizar y descargar sus estudios</li>
            </ol>
            <p><strong>¿Necesita ayuda?</strong> Comuníquese con nosotros al teléfono de la institución.</p>
            """
            res['instructions'] = IrConfigParameter.get_param('medical_qr.instructions', default_instructions)
        
        if 'paper_format' in fields_list:
            res['paper_format'] = IrConfigParameter.get_param('medical_qr.paper_format', 'A4')
        
        if 'company_logo' in fields_list:
            res['company_logo'] = IrConfigParameter.get_param('medical_qr.company_logo', False)
        
        return res
    
    def save_config(self):
        """Guardar configuración en parámetros del sistema"""
        self.ensure_one()
        
        IrConfigParameter = self.env['ir.config_parameter'].sudo()
        
        # Guardar configuraciones
        IrConfigParameter.set_param('medical_qr.portal_url', self.portal_url or 'https://imacsalta.com/my/studies')
        IrConfigParameter.set_param('medical_qr.instructions', self.instructions or '')
        IrConfigParameter.set_param('medical_qr.paper_format', self.paper_format or 'A4')
        
        if self.company_logo:
            IrConfigParameter.set_param('medical_qr.company_logo', self.company_logo)
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': '¡Configuración Guardada!',
                'message': 'La configuración del generador QR se ha actualizado correctamente.',
                'type': 'success',
                'sticky': False,
            }
        }
