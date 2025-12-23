#!/bin/bash
# Script para cargar manualmente los datos demo de extranet_patient
# Funciona incluso con demo=False en la BD

echo "=== Cargando datos demo de Pacientes ==="
echo ""

/home/go/apps/develop/odoo/dev-mtg/venv/bin/python3 /home/go/apps/develop/odoo/dev-mtg/odoo-server/odoo-bin shell -c /home/go/apps/develop/odoo/dev-mtg/odoo.conf -d dev-mtg-production --no-http << 'PYTHON_EOF'
import os
from lxml import etree

# Path al archivo demo
demo_file = '/home/go/apps/develop/odoo/dev-mtg/custom_addons/extranet_patient/demo/res_partner_patient_demo.xml'

print("Cargando pacientes desde archivo XML...")
print("")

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
                except Exception as e:
                    # Si falla, intentar con el módulo extranet_patient
                    try:
                        ref_obj = env.ref(f'extranet_patient.{ref}')
                        vals[field_name] = ref_obj.id
                    except:
                        print(f"  ⚠ No se pudo resolver referencia: {ref} - {e}")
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
                    existing = env.ref(f'extranet_patient.{xml_id}')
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
                        'module': 'extranet_patient',
                        'model': model_name,
                        'res_id': record_obj.id,
                    })
                    
                    print(f"  ✓ Creado: {vals.get('name', xml_id)}")
            except Exception as e:
                print(f"  ✗ Error creando {xml_id}: {e}")
    
    return records_created

# Cargar pacientes
print("👥 Cargando pacientes...")
patients_created = load_demo_xml(demo_file, 'res.partner')
env.cr.commit()
print(f"   Total: {patients_created} pacientes creados")
print("")

# Verificar totales
patients = env['res.partner'].search([('is_patient', '=', True)])

print("=" * 50)
print("RESUMEN FINAL")
print("=" * 50)
print(f"✓ Pacientes en BD: {len(patients)}")
for patient in patients[:10]:
    prestadora = patient.patient_prestadora_id.name if patient.patient_prestadora_id else 'Sin obra social'
    print(f"  - {patient.name} ({prestadora})")
if len(patients) > 10:
    print(f"  ... y {len(patients) - 10} más")

print("")
print("✓ Datos demo de pacientes cargados exitosamente!")

PYTHON_EOF

echo ""
echo "=== Proceso completado ==="
