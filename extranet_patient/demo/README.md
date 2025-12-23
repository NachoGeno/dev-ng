# Datos Demo de Pacientes

Este directorio contiene los datos de demostración para el módulo `extranet_patient`.

## Archivos

- **`res_partner_patient_demo.xml`** - 5 pacientes de ejemplo con datos completos
- **`load_demo_data.sh`** - Script para cargar manualmente los datos demo

## Datos Demo Incluidos

### Pacientes (5)

1. **María González** - OSDE Plan 310
2. **Carlos Rodríguez** - Swiss Medical SMG 1
3. **Laura Fernández** - Galeno Plan Azul
4. **Jorge Martínez** - Medife Plan 500
5. **Ana López** - OSDE Plan 210

Cada paciente incluye:
- ✅ Datos personales (CUIT, fecha de nacimiento)
- ✅ Dirección completa
- ✅ Contacto (teléfono, móvil, email)
- ✅ Obra social/prepaga con plan y número de afiliado
- ✅ Contacto de emergencia
- ✅ Información médica (grupo sanguíneo, alergias)

## Uso

### Cargar datos demo

```bash
# Ejecutar el script
/home/go/apps/develop/odoo/dev-mtg/custom_addons/extranet_patient/demo/load_demo_data.sh
```

### Resultado esperado

El script cargará 5 pacientes con datos completos listos para testing.

### Características del script

- **Idempotente**: Puede ejecutarse múltiples veces sin duplicar datos
- **Actualiza existentes**: Si un registro ya existe (por XML ID), lo actualiza
- **Resuelve referencias**: Maneja correctamente `ref=` y `eval=` de los XML
- **Crea XML IDs**: Genera identificadores externos para futuras referencias

## Cuándo usar

- Después de sincronizar la base de datos desde producción
- Para testing del portal de pacientes
- Para desarrollo de funcionalidades relacionadas con pacientes
- Para demos y capacitaciones

## Notas

- Los datos demo están diseñados con `noupdate="1"`
- Las obras sociales referenciadas deben existir en `medical_prestadora`
- Los CUITs son ficticios y solo para demostración
