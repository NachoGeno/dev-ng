#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para importar datos de obras sociales desde el JSON de obras-sociales-argentinas

Uso:
    python3 import_oss_data.py

Este script debe ejecutarse desde la línea de comandos de Odoo o como un wizard en el módulo.
"""

import json
import os
from datetime import datetime


def map_tipo_cobertura(tipo_original):
    """Mapear tipo de cobertura del JSON al modelo"""
    mapping = {
        'Obra social': 'obra_social',
        'Prepaga': 'prepaga',
        'Mutual': 'mutual',
        'Plan o seguro público': 'plan_publico',
    }
    return mapping.get(tipo_original, 'otro')


def import_oss_from_json(env, json_file_path):
    """
    Importar obras sociales desde el archivo JSON
    
    Args:
        env: Entorno de Odoo
        json_file_path: Ruta al archivo final-oss.json
    """
    
    if not os.path.exists(json_file_path):
        print(f"Error: No se encuentra el archivo {json_file_path}")
        return
    
    with open(json_file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    MedicalPrestadora = env['medical.prestadora']
    
    created = 0
    updated = 0
    skipped = 0
    errors = []
    
    for rnos, oss_data in data.items():
        try:
            # Saltar si no existe
            if not oss_data.get('exists', False):
                skipped += 1
                continue
            
            # Buscar si ya existe por RNOS
            existing = MedicalPrestadora.search([('rnos', '=', rnos)], limit=1)
            
            # Preparar valores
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
            
            # Emails
            emails = oss_data.get('emails', [])
            if emails:
                values['email'] = emails[0] if len(emails) > 0 else ''
                if len(emails) > 1:
                    values['other_emails'] = '\n'.join(emails[1:])
            
            # Crear o actualizar
            if existing:
                existing.write(values)
                updated += 1
            else:
                MedicalPrestadora.create(values)
                created += 1
                
        except Exception as e:
            errors.append(f"Error con RNOS {rnos}: {str(e)}")
            continue
    
    print(f"\n=== Resumen de Importación ===")
    print(f"Creadas: {created}")
    print(f"Actualizadas: {updated}")
    print(f"Omitidas (no existen): {skipped}")
    print(f"Errores: {len(errors)}")
    
    if errors:
        print("\n=== Errores ===")
        for error in errors[:10]:  # Mostrar solo los primeros 10
            print(error)


# Ejemplo de uso desde Odoo shell:
# from odoo import api, SUPERUSER_ID
# env = api.Environment(cr, SUPERUSER_ID, {})
# json_path = '/home/go/apps/develop/odoo/dev-mtg/custom_addons/obras-sociales-argentinas-master/oss_ar/data/final-oss.json'
# import_oss_from_json(env, json_path)
# env.cr.commit()
