# ARQUITECTURA DE MÓDULOS
## Sistema de Gestión de Turnos Médicos - Odoo 19

**Última actualización**: Diciembre 2024

---

## 📦 MÓDULOS DEL SISTEMA

### 1. **medical_turnos** (Módulo Principal Unificado)
**Ubicación**: `/custom_addons/medical_turnos/`  
**Tipo**: Aplicación (`application=True`)  
**Versión**: 19.0.2.0.0

#### Descripción
Módulo principal que contiene toda la funcionalidad del sistema de turnos médicos. Unifica la gestión de agendas, bloqueos y turnos en un solo módulo.

#### Modelos
- **`medical.agenda`**: Agendas médicas (franjas horarias de atención)
- **`medical.agenda.block`**: Bloqueos de agenda (vacaciones, licencias, etc.)
- **`medical.appointment`**: Turnos médicos con pacientes
- **`medical.agenda.generate.wizard`**: Wizard para generación masiva de turnos

#### Dependencias
```python
'depends': [
    'base',
    'extranet',
    'extranet_doctor',
    'extranet_patient',
    'my_center',
    'medical_prestadora',
    'mail',
    'portal',
]
```

#### Funcionalidades Principales
1. **Gestión de Agendas**
   - Configuración de horarios por médico
   - Selección múltiple de días (checkboxes)
   - Franjas horarias flexibles
   - Duración de turnos configurable
   - Vigencia con fecha desde/hasta

2. **Bloqueos de Agenda**
   - Vacaciones, licencias, congresos
   - Bloqueos de día completo o parcial
   - Estados: borrador, confirmado, cancelado

3. **Turnos Médicos**
   - Estados: draft, reserved, confirmed, done, no_show, canceled
   - Confirmación y recordatorios
   - Reserva web pública
   - Generación masiva de turnos

4. **Wizard de Generación Masiva**
   - Selección de médico y consultorio
   - Días de la semana (checkboxes)
   - Rango horario y duración
   - Período de generación
   - Estimación de turnos a crear

---

### 2. **medical_reception**
**Ubicación**: `/custom_addons/medical_reception/`  
**Tipo**: Módulo (`application=False`)  
**Versión**: 19.0.1.0.1

#### Descripción
Módulo para la gestión operativa de recepción de pacientes.

#### Modelos
- **`medical.reception.event`**: Eventos de recepción (llegada, atención, finalización)

#### Dependencias
```python
'depends': ['medical_turnos']
```

#### Funcionalidades
- Registro de llegada de pacientes
- Estados operativos: waiting, in_attention, done, no_show
- Métricas de tiempo de espera
- Integración con turnos médicos

---

### 3. **medical_prestadora**
**Ubicación**: `/custom_addons/medical_prestadora/`  
**Tipo**: Módulo (`application=False`)

#### Descripción
Gestión de obras sociales y prestadoras de salud.

#### Modelos
- **`medical.prestadora`**: Obras sociales/prestadoras
- **`prestadora.update.wizard`**: Wizard para actualización masiva desde JSON

#### Funcionalidades
- ABM de obras sociales
- Importación desde base de datos de obras sociales argentinas
- Validación de RNOS (Registro Nacional de Obras Sociales)

---

### 4. **extranet_doctor**
**Ubicación**: `/custom_addons/extranet_doctor/`  
**Tipo**: Módulo (`application=False`)

#### Descripción
Extensión de funcionalidad para médicos.

#### Modelos
- **`doctor.prestadora.rel`**: Relación médico-prestadora con plus
- Extensión de `res.partner` para médicos

#### Funcionalidades
- Gestión de obras sociales por médico
- Configuración de "plus" por prestadora
- Tab "Obras Sociales" en ficha de médico

---

### 5. **extranet_patient**
**Ubicación**: `/custom_addons/extranet_patient/`  
**Tipo**: Módulo (`application=False`)

#### Descripción
Extensión de funcionalidad para pacientes.

#### Modelos
- Extensión de `res.partner` para pacientes

#### Funcionalidades
- Campos específicos de pacientes
- Historial médico
- Integración con turnos

---

### 6. **my_center**
**Ubicación**: `/custom_addons/my_center/`  
**Tipo**: Módulo (`application=False`)

#### Descripción
Configuración del centro médico.

#### Modelos
- **`medical.office`**: Consultorios
- **`medical.specialty`**: Especialidades médicas

#### Funcionalidades
- Gestión de consultorios
- Gestión de especialidades médicas
- Configuración general del centro

---

## 🔄 CAMBIOS RECIENTES (Diciembre 2024)

### ❌ Módulo Eliminado: `medical_turnos_core`
**Razón**: Unificación de arquitectura para simplificar mantenimiento

**Migración realizada**:
- ✅ Todos los modelos movidos a `medical_turnos`
- ✅ Todas las vistas y menús consolidados
- ✅ Permisos de seguridad actualizados
- ✅ Referencias en otros módulos actualizadas
- ✅ Carpeta física eliminada del filesystem

### ✨ Mejoras en `medical.agenda`
1. **Días de la semana**: Cambio de campo `day_of_week` (selección) a checkboxes individuales
2. **Vigencia obligatoria**: Campo `date_from` ahora es requerido con valor por defecto
3. **Vistas mejoradas**: 
   - Vista lista como predeterminada
   - Vista calendario con botón crear habilitado
   - Campo computado `days_display` para mostrar días seleccionados

### ✨ Wizard de Generación Masiva de Turnos
**Ubicación**: Movido de agendas a turnos

**Características**:
- Funciona de forma independiente (sin requerir agenda)
- Permite seleccionar médico, días, horarios y duración
- Genera turnos individuales en estado "draft"
- Evita duplicados
- Muestra estimación de turnos a crear
- Reporte detallado de creación (creados, omitidos, errores)

---

## 📊 DIAGRAMA DE DEPENDENCIAS

```
┌─────────────────────────────────────────────────┐
│                  medical_turnos                 │
│  (Módulo Principal - Agendas, Turnos, Wizard)  │
└─────────────────────────────────────────────────┘
                      ▲
                      │
        ┌─────────────┼─────────────┐
        │             │             │
┌───────────────┐ ┌──────────┐ ┌──────────────┐
│medical_       │ │extranet_ │ │my_center     │
│reception      │ │doctor    │ │              │
└───────────────┘ └──────────┘ └──────────────┘
                      │
              ┌───────┴───────┐
              │               │
        ┌──────────┐    ┌──────────┐
        │extranet  │    │medical_  │
        │          │    │prestadora│
        └──────────┘    └──────────┘
```

---

## 🎯 ESTRUCTURA DE MENÚS

```
Turnos Médicos (menu_medical_root)
├── Turnos (menu_medical_appointments)
│   └── Todos los Turnos (menu_medical_appointment)
│       └── Botón: Generar Turnos Masivos
├── Recepción (menu_medical_reception) [medical_reception]
│   └── Recepción del Día
├── Agendas (menu_medical_agendas)
│   ├── Agendas Médicas (menu_medical_agenda)
│   └── Bloqueos (menu_medical_agenda_block)
└── Configuración (menu_medical_config)
```

---

## 📁 ESTRUCTURA DE ARCHIVOS

### medical_turnos/
```
medical_turnos/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── medical_agenda.py
│   ├── medical_agenda_block.py
│   └── medical_appointment.py
├── wizard/
│   ├── __init__.py
│   ├── medical_agenda_generate_wizard.py
│   └── medical_agenda_generate_wizard_views.xml
├── views/
│   ├── medical_agenda_views.xml
│   ├── medical_agenda_block_views.xml
│   ├── medical_appointment_views.xml
│   └── menu.xml
├── security/
│   └── ir.model.access.csv
├── data/
│   └── ir_sequence.xml
└── static/
    └── description/
        └── icon.png
```

---

**Documento creado por**: Cascade AI  
**Última actualización**: Diciembre 2024
