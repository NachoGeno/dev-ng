# Datos Demo de Médicos

Este directorio contiene los datos de demostración para el módulo `extranet_doctor`.

## Archivos

- **`res_partner_doctor_demo.xml`** - 5 médicos de ejemplo con especialidades
- **`load_demo_data.sh`** - Script para cargar manualmente los datos demo

## Datos Demo Incluidos

### Médicos (5)

1. **Dr. Roberto Sánchez** - Cardiólogo (MP 5432)
2. **Dra. Patricia Gómez** - Pediatra (MP 6543)
3. **Dr. Miguel Torres** - Traumatólogo (MP 7654)
4. **Dra. Silvia Ramírez** - Ginecóloga (MP 8765)
5. **Dr. Fernando Castro** - Oftalmólogo (MP 9876)

Cada médico incluye:
- ✅ Datos personales (CUIT)
- ✅ Dirección del consultorio
- ✅ Contacto (teléfono, móvil, email)
- ✅ Matrícula profesional
- ✅ Teléfono y email profesional
- ✅ Especialidad médica asignada

## Uso

### Cargar datos demo

```bash
# Ejecutar el script
/home/go/apps/develop/odoo/dev-mtg/custom_addons/extranet_doctor/demo/load_demo_data.sh
```

### Resultado esperado

El script cargará 5 médicos con sus especialidades asignadas.

### Características del script

- **Idempotente**: Puede ejecutarse múltiples veces sin duplicar datos
- **Actualiza existentes**: Si un registro ya existe (por XML ID), lo actualiza
- **Resuelve referencias**: Maneja correctamente `ref=` y `eval=` de los XML
- **Crea XML IDs**: Genera identificadores externos para futuras referencias
- **Asigna especialidades**: Crea las relaciones many2many con especialidades

## Cuándo usar

- Después de sincronizar la base de datos desde producción
- Para testing del portal de médicos
- Para desarrollo de funcionalidades relacionadas con médicos
- Para demos y capacitaciones
- Para testing de agendas y turnos

## Notas

- Los datos demo están diseñados con `noupdate="1"`
- Las especialidades referenciadas deben existir en `my_center`
- Los CUITs y matrículas son ficticios y solo para demostración
- Todos los médicos tienen consultorio en Hospital Privado Salta - Centro
