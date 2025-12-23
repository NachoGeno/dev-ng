# Datos Demo de My Center

Este directorio contiene los datos de demostración para el módulo `my_center`.

## Archivos

- **`medical_branch_demo.xml`** - 5 sucursales de ejemplo
- **`medical_office_demo.xml`** - 22 consultorios de ejemplo distribuidos en las sucursales
- **`load_demo_data.sh`** - Script para cargar manualmente los datos demo

## ¿Por qué necesito un script manual?

Cuando la base de datos se sincroniza desde producción, viene con `demo=False`, lo que hace que Odoo ignore automáticamente los archivos en la carpeta `demo/` durante la instalación del módulo.

El script `load_demo_data.sh` permite cargar estos datos manualmente en cualquier momento.

## Uso

### Cargar datos demo

```bash
# Ejecutar el script
/home/go/apps/develop/odoo/dev-mtg/custom_addons/my_center/demo/load_demo_data.sh
```

### Resultado esperado

El script cargará:
- ✅ 5 sucursales (Centro, Norte, Sur, Express, Diagnóstico)
- ✅ 22 consultorios distribuidos en las sucursales

### Características del script

- **Idempotente**: Puede ejecutarse múltiples veces sin duplicar datos
- **Actualiza existentes**: Si un registro ya existe (por XML ID), lo actualiza
- **Resuelve referencias**: Maneja correctamente `ref=` y `eval=` de los XML
- **Crea XML IDs**: Genera identificadores externos para futuras referencias

## Cuándo usar

- Después de sincronizar la base de datos desde producción
- Para restaurar datos demo después de una reinstalación
- Para testing y desarrollo

## Notas

Los datos demo están diseñados con `noupdate="1"`, lo que significa que:
- Se crean una sola vez
- No se sobrescriben en actualizaciones del módulo
- Pueden ser modificados manualmente sin que se pierdan los cambios
