# -*- coding: utf-8 -*-
from odoo import models, fields, api

class PortalRapidoConfig(models.TransientModel):
    _name = 'portal.rapido.config'
    _description = 'Configuración del Portal Rápido'
    _check_company_auto = True
    
    access_code = fields.Char(
        string='Código de Acceso',
        help='Código que los pacientes deben ingresar para ver sus estudios'
    )
    
    background_image = fields.Binary(
        string='Imagen de Fondo',
        help='Imagen de fondo para el portal de estudios'
    )
    
    background_image_filename = fields.Char(
        string='Nombre del Archivo'
    )
    
    @api.model
    def default_get(self, fields_list):
        """Cargar valores actuales desde parámetros del sistema"""
        res = super(PortalRapidoConfig, self).default_get(fields_list)
        
        IrConfigParameter = self.env['ir.config_parameter'].sudo()
        
        if 'access_code' in fields_list:
            res['access_code'] = IrConfigParameter.get_param('medical_portal.access_code', '1234')
        
        if 'background_image' in fields_list:
            res['background_image'] = IrConfigParameter.get_param('medical_portal.background_image', False)
        
        if 'background_image_filename' in fields_list:
            res['background_image_filename'] = IrConfigParameter.get_param('medical_portal.background_image_filename', '')
        
        return res
    
    def save_config(self):
        """Guardar configuración en parámetros del sistema"""
        self.ensure_one()
        
        IrConfigParameter = self.env['ir.config_parameter'].sudo()
        
        # Guardar código de acceso
        if self.access_code:
            IrConfigParameter.set_param('medical_portal.access_code', self.access_code)
        
        # Guardar imagen de fondo
        if self.background_image:
            IrConfigParameter.set_param('medical_portal.background_image', self.background_image)
            IrConfigParameter.set_param('medical_portal.background_image_filename', self.background_image_filename or 'background.jpg')
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': '¡Configuración Guardada!',
                'message': 'Los cambios se han aplicado correctamente.',
                'type': 'success',
                'sticky': False,
            }
        }
