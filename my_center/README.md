# My Center - Gestión Centralizada del Centro Médico

## 📋 Descripción

`my_center` es el módulo **núcleo de datos maestros** para el ecosistema de aplicaciones médicas en Odoo. Su propósito principal es **centralizar tablas de información compartida** que son utilizadas por múltiples módulos de la aplicación médica, evitando duplicación de datos y manteniendo un desarrollo ordenado y escalable.

---

## 🎯 Propósito y Filosofía

### Centralización de Datos Maestros

Este módulo actúa como **repositorio central** de información fundamental que necesitan otros módulos médicos:

- ✅ **Evita duplicación**: Una sola fuente de verdad para datos compartidos
- ✅ **Facilita mantenimiento**: Cambios en un solo lugar
- ✅ **Mejora integridad**: Relaciones consistentes entre módulos
- ✅ **Simplifica desarrollo**: Otros módulos solo referencian, no duplican

### Principio de Diseño

> **"Si un dato es usado por más de un módulo médico, debe vivir en `my_center`"**

---

## 📦 Modelos Implementados

### 1. `medical.specialty` - Especialidades Médicas

**Propósito**: Catálogo centralizado de especialidades médicas

**Campos principales**:
- `name`: Nombre de la especialidad (único)
- `code`: Código identificador
- `description`: Descripción detallada
- `active`: Estado activo/inactivo

**Usado por**:
- `extranet_doctor`: Especialidades de médicos
- `medical_turnos`: Filtrado de turnos por especialidad
- `medical_practice`: Clasificación de prácticas médicas (futuro)

**Datos precargados**: 50+ especialidades médicas estándar (Cardiología, Pediatría, etc.)

---

### 2. `medical.branch` - Sucursales del Centro

**Propósito**: Gestión de sucursales/sedes del centro médico

**Campos principales**:
- `name`: Nombre de la sucursal
- `code`: Código identificador
- `street`, `city`, `state_id`, `country_id`: Dirección completa
- `phone`, `email`, `website`: Datos de contacto
- `opening_hours`: Horarios de atención (texto libre)
- `monday_from/to`, `tuesday_from/to`, etc.: Horarios detallados por día
- `office_ids`: Consultorios de la sucursal (One2many)

**Usado por**:
- `medical_turnos`: Ubicación de turnos
- `medical_office`: Relación con consultorios
- `medical_reception`: Gestión de recepciones por sucursal

**Funcionalidades**:
- Smart button para ver consultorios de la sucursal
- Contador de consultorios
- Soporte para múltiples sucursales

---

### 3. `medical.office` - Consultorios

**Propósito**: Gestión de consultorios dentro de cada sucursal

**Campos principales**:
- `name`: Nombre/número del consultorio
- `code`: Código identificador
- `branch_id`: Sucursal a la que pertenece (Many2one)
- `floor`: Piso
- `room_number`: Número de sala
- `capacity`: Capacidad de personas
- `equipment`: Equipamiento disponible
- `available_for_appointments`: Disponibilidad para turnos

**Usado por**:
- `medical_turnos`: Asignación de consultorios a turnos
- `medical_agenda`: Disponibilidad de consultorios

**Funcionalidades**:
- Display name compuesto: "Sucursal - Consultorio"
- Restricción de eliminación si tiene sucursal asignada

---

### 4. `medical.holiday` - Feriados y Días No Laborables

**Propósito**: Gestión centralizada de feriados para cálculo de disponibilidad

**Campos principales**:
- `name`: Nombre del feriado
- `date`: Fecha (indexada)
- `country_id`: País (default: Argentina)
- `state_id`: Provincia/estado (opcional)
- `holiday_type`: Tipo (nacional, provincial, local, institucional)
- `recurring`: Si se repite cada año
- `active`: Estado activo/inactivo

**Usado por**:
- `medical_turnos`: Validación de fechas disponibles
- `medical_agenda`: Generación de agendas
- Cualquier módulo que necesite validar días laborables

**Funcionalidades**:
- Método `is_holiday(date, country_id, state_id)`: Verifica si una fecha es feriado
- Constraint único por fecha + país + provincia
- Datos precargados: Feriados nacionales de Argentina 2024-2025

---

## 🔗 Dependencias

### Depende de:
- `base`: Módulo base de Odoo

### Es usado por:
- `extranet_doctor`: Especialidades de médicos
- `medical_turnos`: Sucursales, consultorios, especialidades, feriados
- `medical_reception`: Sucursales y consultorios
- `medical_prestadora`: Especialidades (futuro)
- `medical_practice`: Especialidades y sucursales (futuro - nomencladores)

---

## 📁 Estructura del Módulo

```
my_center/
├── __init__.py
├── __manifest__.py
├── README.md                          # Este archivo
├── models/
│   ├── __init__.py
│   ├── medical_specialty.py          # Especialidades médicas
│   ├── medical_branch.py             # Sucursales
│   ├── medical_office.py             # Consultorios
│   └── medical_holiday.py            # Feriados
├── views/
│   ├── medical_specialty_views.xml   # Vistas de especialidades
│   ├── medical_branch_views.xml      # Vistas de sucursales
│   ├── medical_office_views.xml      # Vistas de consultorios
│   ├── medical_holiday_views.xml     # Vistas de feriados
│   └── menu.xml                      # Menú principal
├── data/
│   ├── medical_specialty_data.xml    # 50+ especialidades precargadas
│   └── medical_holiday_data.xml      # Feriados Argentina 2024-2025
├── demo/
│   ├── medical_branch_demo.xml       # Datos demo de sucursales
│   ├── medical_office_demo.xml       # Datos demo de consultorios
│   ├── load_demo_data.sh             # Script para cargar demos manualmente
│   └── README.md                     # Documentación de datos demo
├── security/
│   └── ir.model.access.csv           # Permisos de acceso
└── scripts/
    └── load_demo_data.py             # Script Python para carga de demos
```

---

## 🚀 Instalación

### Requisitos
- Odoo 19.0
- Módulo `base` instalado

### Pasos de Instalación

1. Copiar el módulo a la carpeta de addons:
```bash
cp -r my_center /path/to/odoo/addons/
```

2. Actualizar lista de módulos en Odoo:
```
Aplicaciones > Actualizar lista de aplicaciones
```

3. Instalar el módulo:
```
Aplicaciones > Buscar "My Center" > Instalar
```

### Datos Precargados

Al instalar, se cargan automáticamente:
- ✅ 50+ especialidades médicas estándar
- ✅ Feriados nacionales de Argentina 2024-2025

---

## 📊 Uso

### Acceso al Módulo

**Menú principal**: `My Center`

**Submenús**:
- `Configuración > Especialidades`: Gestión de especialidades médicas
- `Configuración > Sucursales`: Gestión de sucursales
- `Configuración > Consultorios`: Gestión de consultorios
- `Configuración > Feriados`: Gestión de feriados

### Permisos

**Usuarios normales** (`base.group_user`):
- ✅ Lectura de todos los modelos
- ❌ Sin permisos de escritura/creación/eliminación

**Administradores** (`base.group_system`):
- ✅ Acceso completo (CRUD) a todos los modelos

---

## 🔧 Extensión del Módulo

### Agregar Nuevos Modelos Centralizados

Si necesitas agregar un nuevo modelo de datos maestros:

1. **Crear el modelo** en `models/`:
```python
# models/medical_new_model.py
from odoo import models, fields

class MedicalNewModel(models.Model):
    _name = 'medical.new.model'
    _description = 'Descripción del Modelo'
    
    name = fields.Char('Nombre', required=True)
    code = fields.Char('Código')
    active = fields.Boolean(default=True)
```

2. **Importar en `__init__.py`**:
```python
from . import medical_new_model
```

3. **Crear vistas** en `views/`:
```xml
<!-- views/medical_new_model_views.xml -->
<odoo>
    <record id="view_medical_new_model_tree" model="ir.ui.view">
        ...
    </record>
</odoo>
```

4. **Agregar permisos** en `security/ir.model.access.csv`:
```csv
access_medical_new_model_user,medical.new.model.user,model_medical_new_model,base.group_user,1,0,0,0
access_medical_new_model_admin,medical.new.model.admin,model_medical_new_model,base.group_system,1,1,1,1
```

5. **Actualizar `__manifest__.py`**:
```python
'data': [
    ...
    'views/medical_new_model_views.xml',
],
```

---

## 📈 Roadmap y Futuras Extensiones

### Próximos Modelos a Centralizar

#### `medical.practice` - Prácticas Médicas (En desarrollo)
**Propósito**: Catálogo clínico de prácticas médicas del centro

**Campos planificados**:
- `code`: Código interno único
- `name`: Nombre de la práctica
- `specialty_id`: Especialidad médica (Many2one)
- `product_tmpl_id`: Vinculación a `product.template` (servicio)
- `active`: Estado

**Usado por** (futuro):
- `medical_prestadora`: Nomencladores de obras sociales
- `medical_turnos`: Selección de prácticas en turnos
- `medical_billing`: Facturación de prácticas

**Ver documentación**: `/custom_addons/Documentacion Nomencladores y Practicas medicas/`

---

## 🧪 Datos de Demostración

El módulo incluye datos demo para facilitar testing:

### Sucursales Demo
- Sede Central (Buenos Aires)
- Sede Norte (Zona Norte)
- Sede Sur (Zona Sur)

### Consultorios Demo
- 3 consultorios por sucursal
- Con equipamiento y capacidad definidos

### Carga Manual de Demos

Si la base de datos tiene `demo=False`, puedes cargar demos manualmente:

```bash
cd /home/go/apps/develop/odoo/dev-mtg/custom_addons/my_center/demo
./load_demo_data.sh
```

Ver: `demo/README.md` para más detalles

---

## 🐛 Troubleshooting

### Problema: No aparecen las especialidades precargadas

**Solución**: Verificar que el archivo `data/medical_specialty_data.xml` esté en el `__manifest__.py`:
```python
'data': [
    'data/medical_specialty_data.xml',
    ...
],
```

### Problema: No se pueden crear consultorios sin sucursal

**Solución**: Esto es por diseño. Primero crear una sucursal, luego asignar consultorios.

### Problema: Error al verificar feriados

**Solución**: Verificar que el país Argentina esté instalado:
```python
self.env.ref('base.ar', raise_if_not_found=False)
```

---

## 📚 Documentación Relacionada

- **Arquitectura de Nomencladores**: `/custom_addons/Documentacion Nomencladores y Practicas medicas/ARQUITECTURA_NOMENCLADORES.md`
- **Modelo de Datos**: `/custom_addons/Documentacion Nomencladores y Practicas medicas/MODELO_DATOS_NOMENCLADORES.md`
- **Roadmap de Desarrollo**: `/custom_addons/Documentacion Nomencladores y Practicas medicas/ROADMAP_NOMENCLADORES.md`

---

## 🤝 Contribución

### Criterios para Agregar Modelos a `my_center`

Un modelo debe agregarse a `my_center` si cumple **al menos 2** de estos criterios:

1. ✅ Es usado por **2 o más módulos** médicos
2. ✅ Es un **dato maestro** (catálogo, configuración)
3. ✅ Tiene **baja frecuencia de cambio**
4. ✅ Es **independiente** de lógica de negocio específica
5. ✅ Representa **información del centro médico** (no del paciente/doctor)

### Criterios para NO Agregar a `my_center`

❌ **NO agregar** si:
- Es específico de un solo módulo
- Contiene lógica de negocio compleja
- Cambia frecuentemente
- Es transaccional (turnos, facturas, etc.)

---

## 📝 Changelog

### Versión 19.0.1.4.1 (Actual)
- ✅ Modelo `medical.specialty` con 50+ especialidades
- ✅ Modelo `medical.branch` con horarios detallados
- ✅ Modelo `medical.office` con relación a sucursales
- ✅ Modelo `medical.holiday` con método `is_holiday()`
- ✅ Datos demo de sucursales y consultorios
- ✅ Feriados Argentina 2024-2025 precargados
- ✅ Script de carga manual de demos

### Versión 19.0.1.4.0
- Versión inicial con especialidades y sucursales básicas

---

## 📄 Licencia

LGPL-3

---

## 👥 Autor

**Tu Empresa**  
Website: https://www.tuempresa.com

---

## 🔗 Enlaces Útiles

- [Documentación Odoo 19](https://www.odoo.com/documentation/19.0/)
- [Guía de Desarrollo Odoo](https://www.odoo.com/documentation/19.0/developer.html)
- [ORM de Odoo](https://www.odoo.com/documentation/19.0/developer/reference/backend/orm.html)

---

**Última actualización**: Diciembre 2024  
**Versión del módulo**: 19.0.1.4.1  
**Estado**: ✅ Producción - Estable
