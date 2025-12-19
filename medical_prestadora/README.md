# Medical Prestadora - Obras Sociales y Prepagas

## Descripción

Módulo completo para la gestión de obras sociales, prepagas y mutuales en Argentina, basado en datos oficiales de SISA y SSSalud.

## Características

### 📋 Datos Completos

- **RNOS**: Registro Nacional de Obras Sociales
- **Identificación**: Nombre, sigla, código interno
- **Clasificación**: Tipo de cobertura y tipo de agente
- **Ubicación**: Provincia, localidad, domicilio, código postal
- **Contacto**: Múltiples teléfonos, emails y sitio web
- **Trazabilidad**: Fuente de datos y última actualización

### 🔍 Búsqueda Avanzada

- Búsqueda por nombre, RNOS, código, provincia
- Filtros por tipo de cobertura (obra social, prepaga, mutual, plan público)
- Filtros por estado (activo/inactivo)
- Agrupación por provincia, tipo de cobertura, tipo de agente

### 📊 Tipos de Cobertura

- **Obra Social**: Obras sociales sindicales y estatales
- **Prepaga**: Empresas de medicina prepaga
- **Mutual**: Mutuales de salud
- **Plan Público**: Planes y seguros públicos de salud
- **Otro**: Otras formas de cobertura

### 🏥 Tipos de Agente

Clasificación según normativa argentina:
1. Personal de Servicio Doméstico
2. Empleados de Monotributistas
3. Monotributistas
4. Régimen de Adherentes
5. Jubilados y Pensionados
6. Otra Naturaleza
7. Sindicales
8. Estatales
9. Por Convenio
10. Personal de Dirección
11. Administración Mixta
12. Asociaciones (A.D.O.S.)
13. Ley 21.476
14. Empresas
15. Federaciones
16. Mutuales
17. Universitarios
18. Por Adhesión
19. Ley 23.660, Art.1°, inc. i)

## Instalación

1. Instalar dependencias:
   - `extranet`
   - `mail`

2. Actualizar lista de aplicaciones en Odoo

3. Instalar módulo `medical_prestadora`

## Importación de Datos

### Desde JSON Oficial

El módulo incluye un script para importar datos desde el repositorio [obras-sociales-argentinas](https://github.com/cluster311/obras-sociales-argentinas):

```bash
# Acceder a Odoo shell
/path/to/odoo-bin shell -c /path/to/odoo.conf -d database_name

# Ejecutar importación
from odoo import api, SUPERUSER_ID
env = api.Environment(cr, SUPERUSER_ID, {})

# Importar desde JSON
json_path = '/path/to/obras-sociales-argentinas-master/oss_ar/data/final-oss.json'
exec(open('/path/to/custom_addons/medical_prestadora/data/import_oss_data.py').read())
import_oss_from_json(env, json_path)
env.cr.commit()
```

### Datos Incluidos

El archivo `final-oss.json` contiene aproximadamente **340 obras sociales** con datos de:
- SISA: 332 registros
- SSSalud: 296 registros
- Combinados: Datos más completos de ambas fuentes

## Uso

### Crear Obra Social Manualmente

1. Ir a **Obras Sociales** → **Obras Sociales**
2. Clic en **Crear**
3. Completar datos:
   - Nombre (requerido)
   - RNOS (opcional pero recomendado)
   - Tipo de cobertura
   - Ubicación
   - Contacto
4. Guardar

### Buscar Obra Social

1. Usar barra de búsqueda
2. Aplicar filtros:
   - Por tipo de cobertura
   - Por provincia
   - Con/sin RNOS
3. Agrupar resultados según necesidad

### Actualizar desde Fuentes Oficiales

1. Abrir registro de obra social
2. Clic en **Actualizar desde Fuentes Oficiales**
3. (Funcionalidad en desarrollo - requiere integración con APIs)

## Estructura de Datos

### Modelo: `medical.prestadora`

```python
{
    'name': 'OBRA SOCIAL UNION PERSONAL',
    'rnos': '102801',
    'sigla': 'OSUP',
    'tipo_cobertura': 'obra_social',
    'tipo_agente': '7',  # Sindicales
    'provincia': 'CABA',
    'localidad': 'CIUDAD DE BUENOS AIRES',
    'domicilio': 'BARTOLOME MITRE 2815',
    'cp': '1039',
    'phone': '0800-222-6787',
    'phone_2': '4961-6300',
    'email': 'info@osup.org.ar',
    'website': 'www.osup.org.ar',
    'data_source': 'SISA, SSSalud',
    'last_update': '2025-12-19 12:00:00'
}
```

## Validaciones

- **RNOS**: Solo números
- **Email**: Formato válido de email
- **Unicidad**: RNOS y código interno únicos

## Integración

### Con Pacientes (`extranet_patient`)

Los pacientes pueden vincularse a una obra social:

```python
patient.patient_prestadora_id = prestadora_id
patient.patient_prestadora_plan = 'Plan 210'
patient.patient_prestadora_number = '123456789'
```

### Con Médicos (`medical_doctor_prestadora`)

Relación médico-prestadora con gestión de plus:

```python
doctor_prestadora = {
    'doctor_id': doctor_id,
    'prestadora_id': prestadora_id,
    'plus_type': 'percentage',
    'plus_amount': 15.0
}
```

## Fuentes de Datos

### SISA (Sistema Integrado de Información Sanitaria Argentina)
- URL: https://sisa.msal.gov.ar/sisa/
- Cobertura: 332 obras sociales
- Campos: RNOS, nombre, tipo, provincia, localidad, contacto

### SSSalud (Superintendencia de Servicios de Salud)
- URL: https://www.sssalud.gob.ar/
- Cobertura: 296 obras sociales
- Campos: Denominación, domicilio, CP, teléfonos, emails, web

### Repositorio obras-sociales-argentinas
- GitHub: https://github.com/cluster311/obras-sociales-argentinas
- Licencia: Open Source
- Actualización: Periódica desde fuentes oficiales

## Desarrollo Futuro

### Funcionalidades Planificadas

- [ ] Integración automática con APIs de SISA
- [ ] Integración automática con APIs de SSSalud
- [ ] Actualización automática periódica
- [ ] Gestión de planes por prestadora
- [ ] Nomenclador de prácticas por prestadora
- [ ] Convenios y autorizaciones
- [ ] Facturación por prestadora

### Mejoras Técnicas

- [ ] Wizard de importación desde interfaz web
- [ ] Validación de CUIT/CUIL
- [ ] Geolocalización de domicilios
- [ ] API REST para consultas externas

## Soporte

Para reportar problemas o sugerencias:
- Revisar documentación en `/custom_addons/estructura.md`
- Consultar guías en `/custom_addons/Tips desarrollo/`

## Licencia

LGPL-3

## Créditos

- Datos oficiales: SISA y SSSalud
- Repositorio base: [obras-sociales-argentinas](https://github.com/cluster311/obras-sociales-argentinas) por Cluster311
- Adaptación Odoo 19: Tu Empresa

---

**Última actualización**: 19 de diciembre de 2025  
**Versión**: 19.0.1.0.0
