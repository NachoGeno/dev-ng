#!/bin/bash
# Script para cargar manualmente los datos demo de my_center
# Funciona incluso con demo=False en la BD

echo "=== Cargando datos demo de my_center ==="
echo ""

/home/go/apps/develop/odoo/dev-mtg/venv/bin/python3 /home/go/apps/develop/odoo/dev-mtg/odoo-server/odoo-bin shell -c /home/go/apps/develop/odoo/dev-mtg/odoo.conf -d dev-mtg-production --no-http << 'PYTHON_EOF'
import os
from lxml import etree

# Paths a los archivos demo
demo_branch_file = '/home/go/apps/develop/odoo/dev-mtg/custom_addons/my_center/demo/medical_branch_demo.xml'
demo_office_file = '/home/go/apps/develop/odoo/dev-mtg/custom_addons/my_center/demo/medical_office_demo.xml'

print("Cargando datos demo desde archivos XML...")
print("")

# Función para procesar archivos XML demo
def load_demo_xml(xml_file, model_name):
    """Carga un archivo XML demo manualmente"""
    if not os.path.exists(xml_file):
        print(f"✗ Archivo no encontrado: {xml_file}")
        return 0
    
    tree = etree.parse(xml_file)
    root = tree.getroot()
    records_created = 0
    
    # Buscar todos los records del modelo
    for record in root.xpath(f"//record[@model='{model_name}']"):
        xml_id = record.get('id')
        vals = {}
        
        # Procesar cada field del record
        for field in record:
            if field.tag != 'field':
                continue
                
            field_name = field.get('name')
            
            # Manejar referencias externas (ref)
            if field.get('ref'):
                ref = field.get('ref')
                try:
                    # Intentar resolver la referencia
                    ref_obj = env.ref(ref)
                    vals[field_name] = ref_obj.id
                except:
                    # Si falla, intentar con el módulo my_center
                    try:
                        ref_obj = env.ref(f'my_center.{ref}')
                        vals[field_name] = ref_obj.id
                    except:
                        print(f"  ⚠ No se pudo resolver referencia: {ref}")
                        continue
            
            # Manejar evaluaciones Python (eval)
            elif field.get('eval'):
                try:
                    vals[field_name] = eval(field.get('eval'))
                except Exception as e:
                    print(f"  ⚠ Error evaluando {field_name}: {e}")
                    continue
            
            # Texto simple
            else:
                vals[field_name] = field.text
        
        # Crear el registro
        if vals:
            try:
                # Verificar si ya existe (por xml_id)
                existing = None
                try:
                    existing = env.ref(f'my_center.{xml_id}')
                except:
                    pass
                
                if existing:
                    # Actualizar existente
                    existing.write(vals)
                    print(f"  ↻ Actualizado: {vals.get('name', xml_id)}")
                else:
                    # Crear nuevo
                    record_obj = env[model_name].create(vals)
                    records_created += 1
                    
                    # Crear el XML ID para futuras referencias
                    env['ir.model.data'].create({
                        'name': xml_id,
                        'module': 'my_center',
                        'model': model_name,
                        'res_id': record_obj.id,
                    })
                    
                    print(f"  ✓ Creado: {vals.get('name', xml_id)}")
            except Exception as e:
                print(f"  ✗ Error creando {xml_id}: {e}")
    
    return records_created

# Cargar sucursales
print("📍 Cargando sucursales...")
branches_created = load_demo_xml(demo_branch_file, 'medical.branch')
env.cr.commit()
print(f"   Total: {branches_created} sucursales creadas")
print("")

# Cargar consultorios
print("🏥 Cargando consultorios...")
offices_created = load_demo_xml(demo_office_file, 'medical.office')
env.cr.commit()
print(f"   Total: {offices_created} consultorios creados")
print("")

# Verificar totales
branches = env['medical.branch'].search([])
offices = env['medical.office'].search([])

print("=" * 50)
print("RESUMEN FINAL")
print("=" * 50)
print(f"✓ Sucursales en BD: {len(branches)}")
for branch in branches:
    office_count = env['medical.office'].search_count([('branch_id', '=', branch.id)])
    print(f"  - {branch.name} ({office_count} consultorios)")

print(f"\n✓ Consultorios totales: {len(offices)}")
print("")
print("✓ Datos demo cargados exitosamente!")

PYTHON_EOF

echo ""
echo "=== Proceso completado ==="
