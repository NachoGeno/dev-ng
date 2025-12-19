# ESPECIFICACIÓN TÉCNICA DETALLADA
## Sistema de Gestión de Turnos Médicos - Odoo 19

**Versión:** 1.0  
**Fecha:** Diciembre 2024  
**Proyecto:** Sistema de Turnos Médicos Integrado con Extranet

---

## TABLA DE CONTENIDOS

1. [Visión General del Sistema](#1-visión-general-del-sistema)
2. [Arquitectura del Sistema](#2-arquitectura-del-sistema)
3. [Módulos a Desarrollar](#3-módulos-a-desarrollar)
4. [Modelo de Datos Detallado](#4-modelo-de-datos-detallado)
5. [Flujos de Usuario](#5-flujos-de-usuario)
6. [Diagramas de Flujo](#6-diagramas-de-flujo)
7. [Estructura de Archivos](#7-estructura-de-archivos)
8. [Seguridad y Permisos](#8-seguridad-y-permisos)
9. [Interfaces de Usuario](#9-interfaces-de-usuario)
10. [Plan de Desarrollo MVP](#10-plan-de-desarrollo-mvp)

---

## 1. VISIÓN GENERAL DEL SISTEMA

### 1.1 Objetivo
Desarrollar un sistema completo de gestión de turnos médicos integrado con la arquitectura existente de Extranet, permitiendo:
- Gestión de agendas médicas
- Reserva de turnos (backend y web público)
- Confirmación y recordatorios automáticos
- Gestión de obras sociales/prepagas
- Control de asistencia y estados

### 1.2 Principios de Diseño
- **Modularidad**: Separación clara de responsabilidades
- **Extensibilidad**: Fácil adición de nuevas funcionalidades
- **Integración**: Uso del patrón bridge con módulos extranet existentes
- **Simplicidad**: Comenzar con MVP e iterar
- **Inspiración en UI nativa de Odoo (calendar/kanban), pero modelos críticos de turnos, recepción y prestadoras son propios y desacoplados de módulos nativos (Appointments/Reception).**

### 1.3 Stack Tecnológico
- **Plataforma**: Odoo 19.x Enterprise (Core Administrativo)
- **Backend**: Python 3.10+
- **Frontend**: QWeb, JavaScript, OWL Framework
- **Base de datos**: PostgreSQL
- **Estilos**: Bootstrap 5, CSS personalizado
    - **Licencias Enterprise**: Solo para usuarios administrativos internos. Médicos, pacientes y recepción operan vía Extranet (portal, sin licencia).

---

## 2. ARQUITECTURA DEL SISTEMA

### 2.1 Diagrama de Arquitectura General

```
┌─────────────────────────────────────────────────────────────────┐
│                        CAPA DE PRESENTACIÓN                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Backend    │  │    Portal    │  │  Web Público │          │
│  │   Odoo UI    │  │   Extranet   │  │   Booking    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      CAPA DE INTEGRACIÓN                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐ │
│  │ extranet_admin_  │  │ extranet_doctor_ │  │ extranet_     │ │
│  │   appointment    │  │   appointment    │  │ patient_      │ │
│  │   (Bridge)       │  │   (Bridge)       │  │ appointment   │ │
│  └──────────────────┘  └──────────────────┘  └───────────────┘ │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      CAPA DE NEGOCIO                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              medical_appointment (Core)                   │   │
│  │  - Gestión de turnos                                      │   │
│  │  - Agendas médicas                                        │   │
│  │  - Bloques de agenda                                      │   │
│  │  - Confirmaciones y recordatorios                         │   │
│  │  - Validaciones DNI/Email/Teléfono                        │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              medical_prestadora (Obras Sociales)          │   │
│  │  - Gestión de prestadoras                                 │   │
│  │  - Planes médicos                                         │   │
│  │  - Relación médico-prestadora                             │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      CAPA DE DATOS                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  extranet    │  │ res.partner  │  │  PostgreSQL  │          │
│  │   (Base)     │  │  (Extended)  │  │   Database   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```


### 2.2 Patrón de Módulos Bridge

```
extranet (Base)
    ↓
    ├─→ extranet_admin ──→ extranet_admin_appointment (Bridge)
    │                              ↓
    ├─→ extranet_doctor ──→ extranet_doctor_appointment (Bridge)
    │                              ↓
    └─→ extranet_patient ──→ extranet_patient_appointment (Bridge)
                                   ↓
                          medical_appointment (Core)
                                   ↓
                          medical_prestadora (Obras Sociales)
```

## 2.3 Estándar de Portal Administrativo (UI)

El portal administrativo utiliza un único estándar visual basado en grillas de tarjetas (card-grid),
siguiendo el patrón implementado en el módulo `extranet_admin_qr_dxi`.

Reglas obligatorias:
- Todas las funcionalidades administrativas se exponen como tarjetas.
- Se reutiliza la clase CSS `.medical-tool-card`.
- No se permiten layouts alternativos, tablas ni menús laterales.
- Las tarjetas pueden estar activas o en estado "Próximamente" como placeholder funcional.

---

## 3. MÓDULOS A DESARROLLAR

### 3.1 medical_appointment (Módulo Core)

**Propósito**: Módulo principal que contiene toda la lógica de negocio de turnos médicos.

**Responsabilidades**:
- Gestión de turnos médicos
- Agendas y disponibilidad de médicos
- Bloques de agenda (vacaciones, licencias)
- Sistema de confirmación y recordatorios
- Validaciones (DNI, email, teléfono)
- Estados de turnos
- Lógica de reserva web pública

**Dependencias**:
- `extranet`
- `medical_prestadora`
- `mail` (notificaciones)
- `calendar` (inspiración UI)

### 3.2 medical_prestadora (Obras Sociales)

**Propósito**: Gestión de obras sociales, prepagas y planes médicos.

**Responsabilidades**:
- CRUD de prestadoras
- Gestión de planes médicos
- Relación médico-prestadora
- Campos básicos extensibles
- El plus/cobro diferencial NO se almacena en el turno, sino en la relación médico-prestadora.
- Las prestadoras están diseñadas para ser reutilizadas por otros módulos futuros (facturación, liquidaciones, etc.).

**Dependencias**:
- `extranet`

### 3.2.1 medical.doctor.prestadora (Relación Médico–Prestadora)

Modelo intermedio que define las condiciones económicas entre un médico y una prestadora.

Campos principales:
- doctor_id (res.partner, is_doctor=True)
- prestadora_id (medical.prestadora)
- plus_type (fixed / percentage)
- plus_amount
- currency_id
- active
- date_from / date_to (opcional)

Este diseño permite:
- Diferentes plus por obra social para un mismo médico
- Evolución futura a reglas por práctica
- Auditoría histórica sin modificar turnos ya creados

### 3.3 medical_doctor_prestadora (Módulo)

**Propósito**: Módulo que define la relación contractual entre médicos y prestadoras.

**Responsabilidades**:
- Relación entre médicos y prestadoras (modelo intermedio)
- Condiciones económicas (plus fijo o porcentaje)
- Vigencia de convenios

**Modelo principal**:
- `medical.doctor.prestadora`

**Dependencias**:
- `medical_prestadora`
- `medical_doctor`

### 3.4 medical_reception

**Propósito**: Módulo responsable de la operación de recepción clínica.

**Responsabilidades**:
- Registro de llegada de pacientes
- Gestión de estados operativos (waiting, in_attention, done, no_show)
- Métricas de espera y atención
- Operación exclusiva desde Extranet Admin (sin backend)

**Modelo principal**:
- `medical.reception.event`

**IMPORTANTE - Separación de Estados**:

Los estados se dividen en dos modelos diferentes:

**Estados del Turno (`medical.appointment`):**
- draft (borrador)
- reserved (reservado)
- confirmed (confirmado)
- done (finalizado)
- no_show (no asistió)
- canceled (cancelado)

**Estados Operativos de Recepción (`medical.reception.event`):**
- waiting (en espera - paciente llegó)
- in_attention (en atención - siendo atendido)
- done (finalizado)
- no_show (no asistió)

El flujo es: cuando el paciente llega, se crea un `medical.reception.event` con state=waiting. Cuando finaliza la atención, el evento pasa a done y actualiza el `medical.appointment` asociado a state=done.

**Dependencias**:
- `medical_appointment`

### 3.5 extranet_admin_appointment (Bridge)

**Propósito**: Integración del sistema de turnos en el portal administrativo.

**Responsabilidades**:
- Menús en portal admin
- Vistas de gestión completa
- Grid de cards para acceso rápido
- Permisos administrativos

**Dependencias**:
- `extranet_admin`
- `medical_appointment`

### 3.6 extranet_doctor_appointment (Bridge)

**Propósito**: Integración del sistema de turnos en el portal de médicos.

**Responsabilidades**:
- Vista de agenda personal
- Gestión de bloques de agenda
- Vista de turnos del día
- Confirmación de asistencia
- Grid de cards personalizado

**Dependencias**:
- `extranet_doctor`
- `medical_appointment`

### 3.7 extranet_patient_appointment (Bridge)

**Propósito**: Integración del sistema de turnos en el portal de pacientes.

**Responsabilidades**:
- Vista de turnos propios
- Cancelación de turnos
- Historial de turnos
- Grid de cards personalizado

**Dependencias**:
- `extranet_patient`
- `medical_appointment`

---

## 4. MODELO DE DATOS DETALLADO

Ver archivo complementario: `MODELOS_DETALLADOS.md`

### 4.1 Resumen de Modelos

| Modelo | Descripción | Campos Clave |
|--------|-------------|--------------|
| `res.partner` (Extended) | Extensión con campos médicos y paciente | `is_doctor`, `is_patient`, `doctor_*`, `patient_*` |
| `medical.prestadora` | Obras sociales y prepagas | `name`, `code`, `doctor_ids`, `patient_ids` |
| `medical.appointment` | Turno médico | `doctor_id`, `patient_id`, `appointment_date`, `state` |
| `medical.agenda` | Agenda semanal del médico | `doctor_id`, `day_of_week`, `time_from`, `time_to` |
| `medical.agenda.block` | Bloqueos de agenda | `doctor_id`, `date_from`, `date_to`, `block_type` |

### 4.2 Diagrama de Relaciones

```
res.partner (Extended)
    ├── is_doctor ──────────┐
    ├── is_patient          │
    └── patient_prestadora_id│
                            │
medical.prestadora ◄────────┘
    ├── doctor_ids (Many2many)
    └── patient_ids (One2many)

medical.appointment
    ├── doctor_id ──► res.partner (is_doctor=True)
    ├── patient_id ──► res.partner (is_patient=True)
    └── prestadora_id ──► medical.prestadora

medical.agenda
    └── doctor_id ──► res.partner (is_doctor=True)

medical.agenda.block
    └── doctor_id ──► res.partner (is_doctor=True)
```

---

## 5. FLUJOS DE USUARIO

### 5.1 Flujo Administrativo
- Gestión completa de turnos
- Gestión de agendas médicas
- Gestión de bloques de agenda
- Gestión de prestadoras
- Reportes y estadísticas

### 5.2 Flujo Médico
- Ver agenda personal
- Gestionar bloques propios
- Confirmar asistencia de pacientes
- Ver turnos del día
- Actualizar estado de turnos

### 5.3 Flujo Paciente
- Ver turnos propios
- Cancelar turnos
- Ver historial

### 5.4 Flujo Web Público
1. Seleccionar especialidad
2. Seleccionar médico
3. Ver disponibilidad
4. Completar formulario (DNI, email, teléfono)
5. Validar datos
6. Confirmar reserva
7. Recibir email con invitación al portal

---

## 6. DIAGRAMAS DE FLUJO

### 6.1 Flujo de Reserva Web Pública

```
INICIO
  │
  ▼
Seleccionar Especialidad
  │
  ▼
Seleccionar Médico
  │
  ▼
Ver Calendario Disponible
  │
  ▼
Seleccionar Fecha/Hora
  │
  ▼
Completar Formulario
  │
  ▼
Validar Datos ──► [Inválido] ──► Mostrar Errores ──┐
  │                                                  │
  │ [Válido]                                         │
  ▼                                                  │
¿DNI ya registrado? ◄─────────────────────────────┘
  │
  ├─► [SÍ] ──────────────┐
  │                       │
  └─► [NO] ──► Crear res.partner (is_patient=True)
                          │
                          ▼
              Crear Turno (state='reserved')
                          │
                          ▼
              Enviar Email (Confirmación + Invitación Portal)
                          │
                          ▼
              Mostrar Página Confirmación
                          │
                          ▼
                        FIN
```

### 6.2 Flujo de Confirmación de Turnos

```
INICIO (Cron Job Diario - 8:00 AM)
  │
  ▼
Buscar Turnos
  - state='reserved'
  - requires_confirmation=True
  - fecha en X días
  │
  ▼
¿Hay turnos? ──► [NO] ──► FIN
  │
  │ [SÍ]
  ▼
Para cada turno:
  │
  ▼
Enviar Email/SMS
"Confirme su turno"
+ Link confirmación
  │
  ▼
Marcar reminder_sent=True
  │
  ▼
¿Paciente confirma?
  │
  ├─► [SÍ] ──► state='confirmed'
  │
  └─► [NO] ──► Si pasan Y días sin confirmar:
                state='canceled'
  │
  ▼
FIN
```

### 6.3 Flujo de Estados de Turno

```
=== ESTADOS DE medical.appointment ===

DRAFT (Borrador)
  │
  │ action_reserve()
  ▼
RESERVED (Reservado)
  │
  │ action_confirm()
  ▼
CONFIRMED (Confirmado)
  │
  └──────────────────────────────────┐
                                     │
                                     ▼
                              DONE (Finalizado)
                              [vía medical.reception.event]

ESTADOS ALTERNATIVOS:
- NO_SHOW (No asistió) ← desde RESERVED o CONFIRMED
- CANCELED (Cancelado) ← desde cualquier estado excepto DONE

=== ESTADOS DE medical.reception.event ===

WAITING (En Espera) ← Paciente llega
  │
  │ action_start_attention()
  ▼
IN_ATTENTION (En Atención)
  │
  │ action_done()
  ▼
DONE (Finalizado) → Actualiza appointment.state = done

NOTA: Los estados operativos (waiting, in_attention) viven
exclusivamente en medical.reception.event, NO en medical.appointment.
```

---

## 7. ESTRUCTURA DE ARCHIVOS

Ver archivo complementario: `ESTRUCTURA_MODULOS.md`

### 7.1 Resumen de Módulos

```
custom_addons/
├── medical_appointment/          # Módulo core
├── medical_prestadora/           # Obras sociales
├── extranet_admin_appointment/   # Bridge admin
├── extranet_doctor_appointment/  # Bridge doctor
└── extranet_patient_appointment/ # Bridge patient
```

---

## 8. SEGURIDAD Y PERMISOS

La arquitectura distingue claramente entre:
- **Usuarios de portal** (sin licencia, controlados por los roles `is_doctor`, `is_patient`, `is_administrative`).
- **Usuarios internos** (con licencia Enterprise, controlados por grupos de seguridad internos y record rules).

Las **permisos del portal** NO se gestionan mediante los grupos de seguridad internos de Odoo, sino a través de lógica de roles y reglas específicas del portal.

### 8.1 Grupos de Seguridad

- **Usuario**: Acceso básico
- **Médico**: Ver y gestionar agenda propia
- **Administrativo**: Gestión completa de turnos
- **Manager**: Acceso total + configuración

### 8.2 Matriz de Permisos

| Acción | Portal | Médico | Admin | Manager |
|--------|--------|--------|-------|---------|
| Ver turnos propios | ✓ | ✓ | ✓ | ✓ |
| Ver todos los turnos | ✗ | ✗ | ✓ | ✓ |
| Crear turnos | ✗ | ✗ | ✓ | ✓ |
| Modificar turnos | ✗ | ✓* | ✓ | ✓ |
| Eliminar turnos | ✗ | ✗ | ✗ | ✓ |
| Gestionar agendas | ✗ | ✓* | ✓ | ✓ |
| Gestionar prestadoras | ✗ | ✗ | ✓ | ✓ |

*Solo propios

---

## 9. INTERFACES DE USUARIO

### 9.1 Backend

**Vistas disponibles**:
- Kanban (agrupada por estado)
- Calendario (semanal/mensual)
- Lista
- Formulario
- Pivot (reportes)
- Gráficos

### 9.2 Portal Admin - Grid de Cards

```
┌─────────────────────────────────────────────────┐
│            TURNOS MÉDICOS                       │
├─────────────────────────────────────────────────┤
│                                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │ 📅       │  │ 🗓️       │  │ 🚫       │      │
│  │ Gestión  │  │ Gestión  │  │ Bloques  │      │
│  │ Turnos   │  │ Agendas  │  │ Agenda   │      │
│  └──────────┘  └──────────┘  └──────────┘      │
│                                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │ 🏥       │  │ 📊       │  │ ⚙️       │      │
│  │ Obras    │  │ Reportes │  │ Config   │      │
│  │ Sociales │  │          │  │          │      │
│  └──────────┘  └──────────┘  └──────────┘      │
│                                                  │
└─────────────────────────────────────────────────┘
```

### 9.3 Portal Doctor

- Vista de agenda personal (calendario)
- Lista de turnos del día
- Botones de acción rápida
- Gestión de bloques

### 9.4 Portal Paciente

- Lista de próximos turnos
- Historial de turnos
- Botón de cancelación (con restricciones)

---

## 10. PLAN DE DESARROLLO MVP

### Fase 1: Fundamentos (Semana 1-2)
- [ ] Crear módulo `medical_prestadora`
- [ ] Extender `res.partner` con campos médicos/paciente
- [ ] Crear modelo `medical.appointment` básico
- [ ] Crear modelo `medical.agenda`
- [ ] Crear modelo `medical.agenda.block`
- [ ] Implementar seguridad básica

### Fase 2: Backend (Semana 3-4)
- [ ] Vistas backend completas
- [ ] Lógica de estados de turno
- [ ] Validaciones y constraints
- [ ] Secuencias y datos iniciales
- [ ] Wizard de cancelación

### Fase 3: Portal Admin (Semana 5)
- [ ] Crear módulo bridge `extranet_admin_appointment`
- [ ] Grid de cards
- [ ] Vistas de gestión
- [ ] Permisos administrativos

### Fase 4: Portal Doctor (Semana 6)
- [ ] Crear módulo bridge `extranet_doctor_appointment`
- [ ] Vista de agenda personal
- [ ] Gestión de bloques
- [ ] Confirmación de asistencia

### Fase 5: Portal Paciente (Semana 7)
- [ ] Crear módulo bridge `extranet_patient_appointment`
- [ ] Vista de turnos propios
- [ ] Cancelación de turnos
- [ ] Historial

### Fase 6: Web Público (Semana 8-9)
- [ ] Controlador web público
- [ ] Templates de reserva
- [ ] Validaciones DNI/email/teléfono
- [ ] Integración con res.partner
- [ ] Email de confirmación

### Fase 7: Automatizaciones (Semana 10)
- [ ] Cron job de recordatorios
- [ ] Cron job de confirmaciones
- [ ] Templates de email
- [ ] Notificaciones

### Fase 8: Testing y Ajustes (Semana 11-12)
- [ ] Testing completo
- [ ] Ajustes de UI/UX
- [ ] Optimizaciones
- [ ] Documentación final

---

## PRÓXIMOS PASOS

1. **Revisar y aprobar** esta especificación
2. **Crear archivos complementarios** con detalles de modelos y estructura
3. **Iniciar Fase 1** del desarrollo
4. **Iteraciones** según feedback

---

**Documento creado por**: Cascade AI  
**Última actualización**: Diciembre 2024
