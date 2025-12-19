# Estructura de Módulos - Sistema Médico Odoo 19

## 📋 Índice
- [Arquitectura General](#arquitectura-general)
- [Módulos Base](#módulos-base)
- [Módulos de Gestión](#módulos-de-gestión)
- [Dependencias](#dependencias)
- [Modelos y Relaciones](#modelos-y-relaciones)

---

## 🏗️ Arquitectura General

El sistema está organizado en módulos independientes y reutilizables, siguiendo el principio de separación de responsabilidades.

### Principios de Diseño
- **Modularidad**: Cada módulo tiene una responsabilidad específica
- **Reutilización**: Los módulos base son independientes y reutilizables
- **Extensibilidad**: Fácil agregar nuevas funcionalidades
- **Claridad**: Nombres descriptivos y estructura lógica

---

## 📦 Módulos Base

### 1. **extranet** (ExtraNet)
**Ubicación**: `/custom_addons/extranet/`  
**Tipo**: Módulo Base  
**Aplicación**: Sí

**Descripción**: Sistema base de portal para usuarios externos.

**Funcionalidades**:
- Gestión de roles (paciente, médico, administrativo)
- Portal personalizado por rol
- Sistema de permisos y seguridad
- Dashboard específico por tipo de usuario

**Modelos**:
- `extranet.role` - Roles de usuarios externos
- Extensión de `res.partner` con campos base

**Dependencias**: `portal`, `website`

---

### 2. **extranet_doctor** (ExtraNet - Médicos)
**Ubicación**: `/custom_addons/extranet_doctor/`  
**Tipo**: Extensión de ExtraNet  
**Aplicación**: No

**Descripción**: Gestión de médicos y especialidades médicas.

**Funcionalidades**:
- Campos específicos de médicos (matrícula, especialidad, contacto profesional)
- Gestión de especialidades médicas
- Portal específico para médicos
- Menú de médicos en ExtraNet

**Modelos**:
- `medical.specialty` - Especialidades médicas
- Extensión de `res.partner` con campos de médico:
  - `doctor_specialty` - Especialidad médica
  - `doctor_license_number` - Matrícula profesional
  - `doctor_phone` - Teléfono profesional
  - `doctor_email` - Email profesional

**Dependencias**: `extranet`

**Menús**:
- ExtraNet → Médicos
- ExtraNet → Configuración → Especialidades Médicas

---

### 3. **extranet_patient** (ExtraNet - Pacientes)
**Ubicación**: `/custom_addons/extranet_patient/`  
**Tipo**: Extensión de ExtraNet  
**Aplicación**: No

**Descripción**: Gestión de pacientes con información médica completa.

**Funcionalidades**:
- Datos de identificación y contacto
- Información de obra social
- Contacto de emergencia
- Información médica (grupo sanguíneo, alergias, observaciones)
- Portal específico para pacientes

**Modelos**:
- Extensión de `res.partner` con campos de paciente:
  - `patient_dni` - DNI
  - `patient_birth_date` - Fecha de nacimiento
  - `patient_phone` - Teléfono de contacto
  - `patient_email` - Email de contacto
  - `patient_prestadora_id` - Obra social/Prepaga
  - `patient_prestadora_plan` - Plan
  - `patient_prestadora_number` - Número de afiliado
  - `patient_emergency_contact` - Contacto de emergencia
  - `patient_emergency_phone` - Teléfono de emergencia
  - `patient_blood_type` - Grupo sanguíneo
  - `patient_allergies` - Alergias
  - `patient_medical_notes` - Observaciones médicas

**Dependencias**: `extranet`, `medical_prestadora`

**Menús**:
- ExtraNet → Pacientes

---

### 4. **my_center** (My Center)
**Ubicación**: `/custom_addons/my_center/`  
**Tipo**: Módulo Base  
**Aplicación**: Sí

**Descripción**: Gestión centralizada del centro médico (sucursales y consultorios).

**Funcionalidades**:
- Gestión de sucursales con direcciones y horarios
- Gestión de consultorios vinculados a sucursales
- Información de contacto y equipamiento
- Disponibilidad para turnos

**Modelos**:
- `medical.branch` - Sucursales
  - `name` - Nombre
  - `code` - Código
  - `street`, `city`, `state_id`, `country_id` - Dirección
  - `phone`, `email`, `website` - Contacto
  - `monday_hours` ... `sunday_hours` - Horarios por día
  - `office_ids` - Consultorios (One2many)

- `medical.office` - Consultorios
  - `name` - Nombre/Número
  - `code` - Código
  - `branch_id` - Sucursal (Many2one)
  - `floor` - Piso
  - `room_number` - Número de sala
  - `capacity` - Capacidad
  - `equipment` - Equipamiento
  - `available_for_appointments` - Disponible para turnos

**Dependencias**: `base`

**Menús**:
- My Center → Sucursales
- My Center → Consultorios
- My Center → Configuración

---

### 5. **medical_prestadora** (Obras Sociales)
**Ubicación**: `/custom_addons/medical_prestadora/`  
**Tipo**: Módulo Base  
**Aplicación**: Sí

**Descripción**: Gestión completa de obras sociales, prepagas y mutuales con datos oficiales de Argentina.

**Funcionalidades**:
- Gestión completa de prestadoras con datos oficiales (SISA, SSSalud)
- RNOS (Registro Nacional de Obras Sociales)
- Clasificación por tipo de cobertura y agente
- Información de contacto completa (múltiples teléfonos y emails)
- Ubicación geográfica detallada
- Importación masiva desde fuentes oficiales
- Búsqueda y filtrado avanzado
- Trazabilidad de fuente de datos

**Modelos**:
- `medical.prestadora` - Obras Sociales/Prepagas
  - **Identificación**:
    - `name` - Nombre completo
    - `rnos` - Registro Nacional de Obras Sociales
    - `code` - Código interno
    - `sigla` - Sigla o abreviatura
    - `active` - Activo
  - **Clasificación**:
    - `tipo_cobertura` - Tipo (obra social, prepaga, mutual, plan público)
    - `tipo_agente` - Tipo de agente según normativa (19 categorías)
  - **Ubicación**:
    - `provincia` - Provincia
    - `localidad` - Localidad/Ciudad
    - `domicilio` - Dirección completa
    - `cp` - Código postal
  - **Contacto**:
    - `phone` - Teléfono principal
    - `phone_2` - Teléfono secundario
    - `other_phones` - Otros teléfonos
    - `email` - Email principal
    - `other_emails` - Otros emails
    - `website` - Sitio web
  - **Metadata**:
    - `data_source` - Fuente de datos (SISA, SSSalud, Manual)
    - `last_update` - Última actualización
    - `notes` - Notas adicionales

**Dependencias**: `extranet`, `mail`

**Datos**:
- Incluye script de importación desde obras-sociales-argentinas
- ~340 obras sociales de fuentes oficiales
- Actualizable desde SISA y SSSalud

**Menús**:
- Obras Sociales (aplicación independiente)

**Fuentes Oficiales**:
- SISA: https://sisa.msal.gov.ar/sisa/
- SSSalud: https://www.sssalud.gob.ar/
- Repositorio: https://github.com/cluster311/obras-sociales-argentinas

---

## 🔧 Módulos de Gestión

### 6. **medical_doctor_prestadora** (Médicos por Prestadora)
**Ubicación**: `/custom_addons/medical_doctor_prestadora/`  
**Tipo**: Módulo Relacional  
**Aplicación**: No

**Descripción**: Relación entre médicos y obras sociales con gestión de plus.

**Funcionalidades**:
- Relación médico-prestadora
- Gestión de plus (fijo o porcentaje)
- Vigencia de convenios
- Validaciones de fechas

**Modelos**:
- `medical.doctor.prestadora` - Relación Médico-Prestadora
  - `doctor_id` - Médico (Many2one res.partner)
  - `prestadora_id` - Prestadora (Many2one medical.prestadora)
  - `plus_type` - Tipo de plus ('fixed', 'percentage')
  - `plus_amount` - Monto del plus
  - `date_from` - Vigencia desde
  - `date_to` - Vigencia hasta
  - `active` - Activo

**Dependencias**: `medical_prestadora`, `extranet_doctor`

**Menús**:
- Turnos Médicos → Configuración → Médicos por Prestadora

---

### 7. **medical_turnos_core** (Turnos Médicos - Core)
**Ubicación**: `/custom_addons/medical_turnos_core/`  
**Tipo**: Módulo Core  
**Aplicación**: Sí

**Descripción**: Módulo core del sistema de turnos médicos (agendas y bloqueos).

**Funcionalidades**:
- Gestión de agendas médicas por día y horario
- Bloqueos de agenda
- Duración de turnos configurable
- Validaciones de horarios

**Modelos**:
- `medical.agenda` - Agendas Médicas
  - `doctor_id` - Médico (Many2one res.partner)
  - `day_of_week` - Día de la semana
  - `time_from` - Hora desde
  - `time_to` - Hora hasta
  - `slot_duration` - Duración turno (minutos)
  - `location_id` - Consultorio (Many2one medical.office)
  - `date_from`, `date_to` - Vigencia

- `medical.agenda.block` - Bloqueos de Agenda
  - `agenda_id` - Agenda (Many2one medical.agenda)
  - `date` - Fecha
  - `time_from` - Hora desde
  - `time_to` - Hora hasta
  - `reason` - Motivo

**Dependencias**: `extranet_doctor`, `extranet_patient`, `my_center`

**Menús**:
- Turnos Médicos (aplicación independiente)
- Turnos Médicos → Agendas → Agendas Médicas
- Turnos Médicos → Agendas → Bloqueos
- Turnos Médicos → Configuración

---

### 8. **medical_turnos** (Gestión de Turnos)
**Ubicación**: `/custom_addons/medical_turnos/`  
**Tipo**: Módulo de Gestión  
**Aplicación**: No

**Descripción**: Gestión completa de turnos médicos (reservas, confirmaciones, cancelaciones).

**Funcionalidades**:
- Reserva de turnos
- Estados (draft, confirmed, done, cancelled, no_show)
- Gestión de pacientes y médicos
- Vinculación con obras sociales
- Notas y observaciones

**Modelos**:
- `medical.appointment` - Turnos Médicos
  - `name` - Número de turno
  - `doctor_id` - Médico (Many2one res.partner)
  - `patient_id` - Paciente (Many2one res.partner)
  - `specialty_id` - Especialidad (Many2one medical.specialty)
  - `location_id` - Consultorio (Many2one medical.office)
  - `prestadora_id` - Obra social (Many2one medical.prestadora)
  - `appointment_date` - Fecha
  - `appointment_time` - Hora
  - `duration` - Duración (minutos)
  - `state` - Estado
  - `notes` - Notas

**Dependencias**: `medical_turnos_core`, `medical_prestadora`, `medical_doctor_prestadora`, `mail`, `portal`

**Menús**:
- Turnos Médicos → Turnos

---

### 9. **medical_reception** (Recepción)
**Ubicación**: `/custom_addons/medical_reception/`  
**Tipo**: Módulo de Gestión  
**Aplicación**: No

**Descripción**: Gestión de recepción de pacientes y estados operativos.

**Funcionalidades**:
- Registro de llegada de pacientes
- Estados operativos (waiting, in_attention, done, no_show)
- Métricas de tiempo de espera
- Integración con turnos

**Modelos**:
- `medical.reception.event` - Eventos de Recepción
  - `appointment_id` - Turno (Many2one medical.appointment)
  - `patient_id` - Paciente
  - `doctor_id` - Médico
  - `arrival_time` - Hora de llegada
  - `attention_start_time` - Inicio de atención
  - `attention_end_time` - Fin de atención
  - `state` - Estado
  - `wait_time` - Tiempo de espera

**Dependencias**: `medical_turnos`

**Menús**:
- Turnos Médicos → Recepción

---

### 10. **medical_portal** (Portal de Estudios)
**Ubicación**: `/custom_addons/medical_portal/`  
**Tipo**: Módulo Portal  
**Aplicación**: Sí

**Descripción**: Portal para acceso a estudios médicos (integración con PACS).

**Funcionalidades**:
- Acceso a estudios médicos
- Integración con PACS
- Códigos de acceso
- Log de accesos
- Portal para pacientes

**Modelos**:
- Modelos relacionados con estudios médicos y accesos

**Dependencias**: `portal`, `website`

---

## 🔗 Dependencias

### Diagrama de Dependencias

```
base
 ├── extranet (portal, website)
 │   ├── extranet_doctor
 │   └── extranet_patient (medical_prestadora)
 │
 ├── my_center
 │
 └── medical_prestadora (extranet)
     └── medical_doctor_prestadora (extranet_doctor)

medical_turnos_core (extranet_doctor, extranet_patient, my_center)
 ├── medical_turnos (medical_prestadora, medical_doctor_prestadora)
 │   └── medical_reception
 │
 └── medical_portal
```

### Tabla de Dependencias

| Módulo | Depende de |
|--------|------------|
| `extranet` | `portal`, `website` |
| `extranet_doctor` | `extranet` |
| `extranet_patient` | `extranet`, `medical_prestadora` |
| `my_center` | `base` |
| `medical_prestadora` | `extranet` |
| `medical_doctor_prestadora` | `medical_prestadora`, `extranet_doctor` |
| `medical_turnos_core` | `extranet_doctor`, `extranet_patient`, `my_center` |
| `medical_turnos` | `medical_turnos_core`, `medical_prestadora`, `medical_doctor_prestadora`, `mail`, `portal` |
| `medical_reception` | `medical_turnos` |
| `medical_portal` | `portal`, `website` |

---

## 🗄️ Modelos y Relaciones

### Modelos Principales

#### Usuarios y Roles
- `res.partner` (extendido por extranet_doctor, extranet_patient)
- `extranet.role` (roles de usuarios externos)

#### Centro Médico
- `medical.branch` (sucursales)
- `medical.office` (consultorios)

#### Médicos y Especialidades
- `medical.specialty` (especialidades médicas)
- Campos en `res.partner` para médicos

#### Pacientes
- Campos en `res.partner` para pacientes

#### Obras Sociales
- `medical.prestadora` (obras sociales/prepagas)
- `medical.doctor.prestadora` (relación médico-prestadora)

#### Turnos
- `medical.agenda` (agendas médicas)
- `medical.agenda.block` (bloqueos)
- `medical.appointment` (turnos)
- `medical.reception.event` (eventos de recepción)

### Relaciones Clave

```
res.partner (médico)
 ├── medical.agenda (One2many)
 ├── medical.appointment (One2many como doctor)
 ├── medical.doctor.prestadora (One2many)
 └── medical.specialty (Many2one)

res.partner (paciente)
 ├── medical.appointment (One2many como patient)
 ├── medical.prestadora (Many2one)
 └── medical.reception.event (One2many)

medical.office
 ├── medical.branch (Many2one)
 ├── medical.agenda (One2many)
 └── medical.appointment (One2many)

medical.appointment
 ├── doctor_id → res.partner
 ├── patient_id → res.partner
 ├── specialty_id → medical.specialty
 ├── location_id → medical.office
 ├── prestadora_id → medical.prestadora
 └── medical.reception.event (One2many)
```

---

## 📱 Aplicaciones en el Backend

Las siguientes aplicaciones aparecen como iconos independientes en la grilla del backend:

1. **ExtraNet** (`extranet`) - Portal de usuarios externos
2. **My Center** (`my_center`) - Gestión del centro médico
3. **Obras Sociales** (`medical_prestadora`) - Gestión de obras sociales
4. **Turnos Médicos** (`medical_turnos_core`) - Sistema de turnos
5. **Portal de Estudios** (`medical_portal`) - Acceso a estudios médicos

---

## 🔄 Orden de Instalación Recomendado

1. `extranet` (base del portal)
2. `my_center` (sucursales y consultorios)
3. `medical_prestadora` (obras sociales)
4. `extranet_doctor` (médicos y especialidades)
5. `extranet_patient` (pacientes)
6. `medical_doctor_prestadora` (relación médico-prestadora)
7. `medical_turnos_core` (agendas)
8. `medical_turnos` (turnos)
9. `medical_reception` (recepción)
10. `medical_portal` (portal de estudios)

---

## 📝 Notas de Desarrollo

### Módulos Eliminados (Fusionados)
- ~~`medical_doctor`~~ → Fusionado en `extranet_doctor`
- ~~`medical_patient`~~ → Fusionado en `extranet_patient`
- ~~`medical_core`~~ → Renombrado a `medical_turnos_core`
- ~~`medical_appointment`~~ → Renombrado a `medical_turnos`

### Cambios de Nomenclatura
- `medical.location` → `medical.office` (movido a `my_center`)
- Especialidades médicas movidas de `medical_turnos_core` a `extranet_doctor`

### Convenciones
- Prefijo `medical_` para módulos específicos del dominio médico
- Prefijo `extranet_` para extensiones del portal
- Sufijo `_core` para módulos base de funcionalidades complejas
- Nombres descriptivos en español para campos y menús

---

**Última actualización**: 19 de diciembre de 2025  
**Versión Odoo**: 19.0  
**Mantenedor**: Equipo de Desarrollo
