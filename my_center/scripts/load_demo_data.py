#!/usr/bin/env python3
"""
Script para cargar datos demo de my_center manualmente.
Útil cuando la BD fue sincronizada desde producción (demo=False).
"""

import sys
import os

# Agregar path de Odoo
sys.path.insert(0, '/home/go/apps/develop/odoo/dev-mtg/odoo-server')

import odoo
from odoo import api, SUPERUSER_ID

# Configuración
DB_NAME = 'dev-mtg-production'
CONFIG_FILE = '/home/go/apps/develop/odoo/dev-mtg/odoo.conf'

def load_demo_data():
    """Carga los datos demo de sucursales y consultorios"""
    
    odoo.tools.config.parse_config(['-c', CONFIG_FILE])
    
    with api.Environment.manage():
        registry = odoo.registry(DB_NAME)
        with registry.cursor() as cr:
            env = api.Environment(cr, SUPERUSER_ID, {})
            
            print("=== Cargando datos demo de my_center ===\n")
            
            # Datos de sucursales
            branches_data = [
                {
                    'name': 'Hospital Privado Salta - Centro',
                    'code': 'HPS-CENTRO',
                    'street': 'Av. Entre Ríos 545',
                    'city': 'Salta',
                    'zip': '4400',
                    'phone': '+54 387 4310000',
                    'email': 'info@hospitalprivadosalta.ar',
                    'opening_hours': 'Lunes a Viernes: 7:00 - 20:00\nSábados: 8:00 - 13:00',
                    'notes': 'Sede principal del hospital con todas las especialidades.',
                },
                {
                    'name': 'Hospital Privado Salta - Norte',
                    'code': 'HPS-NORTE',
                    'street': 'Av. Paraguay 1250',
                    'city': 'Salta',
                    'zip': '4400',
                    'phone': '+54 387 4310100',
                    'email': 'norte@hospitalprivadosalta.ar',
                    'opening_hours': 'Lunes a Viernes: 8:00 - 19:00\nSábados: 9:00 - 13:00',
                    'notes': 'Sucursal zona norte con especialidades ambulatorias.',
                },
                {
                    'name': 'Hospital Privado Salta - Sur',
                    'code': 'HPS-SUR',
                    'street': 'Av. Belgrano 2890',
                    'city': 'Salta',
                    'zip': '4400',
                    'phone': '+54 387 4310200',
                    'email': 'sur@hospitalprivadosalta.ar',
                    'opening_hours': 'Lunes a Viernes: 8:00 - 19:00',
                    'notes': 'Sucursal zona sur con atención de urgencias.',
                },
                {
                    'name': 'Centro Médico Express',
                    'code': 'CME',
                    'street': 'Av. San Martín 1580',
                    'city': 'Salta',
                    'zip': '4400',
                    'phone': '+54 387 4310300',
                    'email': 'express@hospitalprivadosalta.ar',
                    'opening_hours': 'Lunes a Sábado: 7:00 - 21:00',
                    'notes': 'Centro de atención rápida sin turno previo.',
                },
                {
                    'name': 'Centro de Diagnóstico por Imágenes',
                    'code': 'CDI',
                    'street': 'Av. Entre Ríos 550',
                    'city': 'Salta',
                    'zip': '4400',
                    'phone': '+54 387 4310400',
                    'email': 'diagnostico@hospitalprivadosalta.ar',
                    'opening_hours': 'Lunes a Viernes: 7:00 - 20:00\nSábados: 8:00 - 14:00',
                    'notes': 'Centro especializado en estudios de diagnóstico por imágenes.',
                },
            ]
            
            # Crear sucursales
            branches = {}
            for branch_data in branches_data:
                branch = env['medical.branch'].create(branch_data)
                branches[branch_data['code']] = branch
                print(f"✓ Sucursal creada: {branch.name}")
            
            # Datos de consultorios
            offices_data = [
                # Centro - Planta Baja
                {'name': 'Consultorio 101', 'code': 'C-101', 'branch': 'HPS-CENTRO', 'floor': 'Planta Baja', 'room_number': '101'},
                {'name': 'Consultorio 102', 'code': 'C-102', 'branch': 'HPS-CENTRO', 'floor': 'Planta Baja', 'room_number': '102'},
                {'name': 'Consultorio 103', 'code': 'C-103', 'branch': 'HPS-CENTRO', 'floor': 'Planta Baja', 'room_number': '103'},
                
                # Centro - Primer Piso
                {'name': 'Consultorio 201', 'code': 'C-201', 'branch': 'HPS-CENTRO', 'floor': 'Primer Piso', 'room_number': '201'},
                {'name': 'Consultorio 202', 'code': 'C-202', 'branch': 'HPS-CENTRO', 'floor': 'Primer Piso', 'room_number': '202'},
                {'name': 'Consultorio 203', 'code': 'C-203', 'branch': 'HPS-CENTRO', 'floor': 'Primer Piso', 'room_number': '203'},
                
                # Centro - Segundo Piso
                {'name': 'Consultorio 301', 'code': 'C-301', 'branch': 'HPS-CENTRO', 'floor': 'Segundo Piso', 'room_number': '301'},
                {'name': 'Consultorio 302', 'code': 'C-302', 'branch': 'HPS-CENTRO', 'floor': 'Segundo Piso', 'room_number': '302'},
                
                # Norte
                {'name': 'Consultorio Norte 1', 'code': 'N-01', 'branch': 'HPS-NORTE', 'floor': 'Planta Baja', 'room_number': '01'},
                {'name': 'Consultorio Norte 2', 'code': 'N-02', 'branch': 'HPS-NORTE', 'floor': 'Planta Baja', 'room_number': '02'},
                {'name': 'Consultorio Norte 3', 'code': 'N-03', 'branch': 'HPS-NORTE', 'floor': 'Planta Baja', 'room_number': '03'},
                {'name': 'Consultorio Norte 4', 'code': 'N-04', 'branch': 'HPS-NORTE', 'floor': 'Primer Piso', 'room_number': '04'},
                
                # Sur
                {'name': 'Consultorio Sur 1', 'code': 'S-01', 'branch': 'HPS-SUR', 'floor': 'Planta Baja', 'room_number': '01'},
                {'name': 'Consultorio Sur 2', 'code': 'S-02', 'branch': 'HPS-SUR', 'floor': 'Planta Baja', 'room_number': '02'},
                {'name': 'Consultorio Sur 3', 'code': 'S-03', 'branch': 'HPS-SUR', 'floor': 'Planta Baja', 'room_number': '03'},
                
                # Express
                {'name': 'Box Express 1', 'code': 'E-01', 'branch': 'CME', 'floor': 'Planta Baja', 'room_number': '01'},
                {'name': 'Box Express 2', 'code': 'E-02', 'branch': 'CME', 'floor': 'Planta Baja', 'room_number': '02'},
                {'name': 'Box Express 3', 'code': 'E-03', 'branch': 'CME', 'floor': 'Planta Baja', 'room_number': '03'},
                
                # Diagnóstico
                {'name': 'Sala Rayos X 1', 'code': 'D-RX1', 'branch': 'CDI', 'floor': 'Planta Baja', 'room_number': 'RX1'},
                {'name': 'Sala Rayos X 2', 'code': 'D-RX2', 'branch': 'CDI', 'floor': 'Planta Baja', 'room_number': 'RX2'},
                {'name': 'Sala Ecografía', 'code': 'D-ECO', 'branch': 'CDI', 'floor': 'Planta Baja', 'room_number': 'ECO'},
                {'name': 'Sala Tomografía', 'code': 'D-TC', 'branch': 'CDI', 'floor': 'Primer Piso', 'room_number': 'TC'},
            ]
            
            # Crear consultorios
            offices_created = 0
            for office_data in offices_data:
                branch_code = office_data.pop('branch')
                office_data['branch_id'] = branches[branch_code].id
                office = env['medical.office'].create(office_data)
                offices_created += 1
            
            print(f"\n✓ Consultorios creados: {offices_created}")
            
            # Commit
            cr.commit()
            
            # Resumen
            print("\n=== RESUMEN ===")
            print(f"Sucursales: {len(branches)}")
            print(f"Consultorios: {offices_created}")
            print("\n✓ Datos demo cargados exitosamente!")

if __name__ == '__main__':
    load_demo_data()
