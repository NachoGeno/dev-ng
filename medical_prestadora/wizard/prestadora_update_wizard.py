# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError
import json
import os
from datetime import datetime


class PrestadoraUpdateWizard(models.TransientModel):
    _name = 'prestadora.update.wizard'
    _description = 'Wizard para actualizar prestadoras desde fuentes oficiales'

    password = fields.Char(
        string='Contraseña de Confirmación',
        required=True,
        help='Ingrese la contraseña para confirmar la actualización'
    )
    
    update_type = fields.Selection([
        ('single', 'Solo esta prestadora'),
        ('all', 'Todas las prestadoras')
    ], string='Tipo de Actualización', default='single', required=True)
    
    prestadora_id = fields.Many2one(
        'medical.prestadora',
        string='Prestadora',
        readonly=True
    )
    
    @api.model
    def default_get(self, fields_list):
        res = super(PrestadoraUpdateWizard, self).default_get(fields_list)
        if self.env.context.get('active_id'):
            res['prestadora_id'] = self.env.context.get('active_id')
        return res
    
    def action_update(self):
        """Ejecutar actualización después de validar contraseña"""
        self.ensure_one()
        
        # Validar contraseña
        VALID_PASSWORD = 'Phax0r!2614'
        if self.password != VALID_PASSWORD:
            raise ValidationError('Contraseña incorrecta. No se puede proceder con la actualización.')
        
        # Ejecutar actualización según tipo
        if self.update_type == 'single':
            return self._update_single_prestadora()
        else:
            return self._update_all_prestadoras()
    
    def _update_single_prestadora(self):
        """Actualizar una sola prestadora"""
        if not self.prestadora_id.rnos:
            raise UserError('Esta prestadora no tiene RNOS. No se puede actualizar desde fuentes oficiales.')
        
        # Buscar en el JSON
        json_path = '/home/go/apps/develop/odoo/dev-mtg/custom_addons/obras-sociales-argentinas-master/oss_ar/data/final-oss.json'
        
        if not os.path.exists(json_path):
            raise UserError(f'No se encuentra el archivo de datos: {json_path}')
        
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        rnos = self.prestadora_id.rnos
        oss_data = data.get(rnos)
        
        if not oss_data or not oss_data.get('exists', False):
            raise UserError(f'No se encontraron datos para RNOS {rnos} en las fuentes oficiales.')
        
        # Actualizar datos
        values = self._prepare_values_from_json(oss_data, rnos)
        self.prestadora_id.write(values)
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Actualización Exitosa',
                'message': f'Prestadora {self.prestadora_id.name} actualizada desde fuentes oficiales.',
                'type': 'success',
                'sticky': False,
            }
        }
    
    def _update_all_prestadoras(self):
        """Actualizar/Importar todas las prestadoras desde JSON"""
        json_path = '/home/go/apps/develop/odoo/dev-mtg/custom_addons/obras-sociales-argentinas-master/oss_ar/data/final-oss.json'
        
        if not os.path.exists(json_path):
            raise UserError(f'No se encuentra el archivo de datos: {json_path}')
        
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        created = 0
        updated = 0
        skipped = 0
        errors = []
        
        # Procesar todas las prestadoras del JSON
        for rnos, oss_data in data.items():
            if not oss_data.get('exists', False):
                skipped += 1
                continue
            
            try:
                values = self._prepare_values_from_json(oss_data, rnos)
                
                # Buscar si ya existe
                existing = self.env['medical.prestadora'].search([('rnos', '=', rnos)], limit=1)
                
                if existing:
                    existing.write(values)
                    updated += 1
                else:
                    self.env['medical.prestadora'].create(values)
                    created += 1
                    
            except Exception as e:
                errors.append(f'Error con RNOS {rnos}: {str(e)}')
        
        message = f'Importación/Actualización completada:\n'
        message += f'- Creadas: {created}\n'
        message += f'- Actualizadas: {updated}\n'
        message += f'- Omitidas: {skipped}\n'
        message += f'- Errores: {len(errors)}'
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Actualización Masiva Completada',
                'message': message,
                'type': 'success',
                'sticky': True,
            }
        }
    
    def _prepare_values_from_json(self, oss_data, rnos):
        """Preparar valores desde JSON"""
        def map_tipo_cobertura(tipo_original):
            mapping = {
                'Obra social': 'obra_social',
                'Prepaga': 'prepaga',
                'Mutual': 'mutual',
                'Plan o seguro público': 'plan_publico',
            }
            return mapping.get(tipo_original, 'otro')
        
        values = {
            'name': oss_data.get('nombre', 'SIN NOMBRE'),
            'rnos': rnos,
            'sigla': oss_data.get('sigla', ''),
            'tipo_cobertura': map_tipo_cobertura(oss_data.get('tipo_de_cobertura', '')),
            'provincia': oss_data.get('provincia', ''),
            'localidad': oss_data.get('localidad', ''),
            'domicilio': oss_data.get('domicilio', ''),
            'cp': oss_data.get('cp', ''),
            'website': oss_data.get('web'),
            'data_source': ', '.join(oss_data.get('sources', [])),
            'last_update': datetime.now(),
        }
        
        # Teléfonos
        telefonos = oss_data.get('telefonos', [])
        if telefonos:
            values['phone'] = telefonos[0] if len(telefonos) > 0 else ''
            values['phone_2'] = telefonos[1] if len(telefonos) > 1 else ''
            if len(telefonos) > 2:
                values['other_phones'] = '\n'.join(telefonos[2:])
        
        # Emails (sin validación estricta)
        emails = oss_data.get('emails', [])
        if emails:
            # No asignar email si está vacío o es inválido
            if emails[0] and '@' in emails[0]:
                values['email'] = emails[0]
            if len(emails) > 1:
                valid_emails = [e for e in emails[1:] if e and '@' in e]
                if valid_emails:
                    values['other_emails'] = '\n'.join(valid_emails)
        
        return values
