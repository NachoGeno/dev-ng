# TODO MASTER - Sistema de Turnos Médicos
## Roadmap de Desarrollo

**Versión:** 1.0  
**Fecha:** Diciembre 2024  
**Metodología:** Incremental, testeable, sin deuda técnica

---

## 📋 RESUMEN EJECUTIVO

Este documento define el roadmap de desarrollo del Sistema de Turnos Médicos, organizado en fases incrementales donde cada ticket produce un entregable instalable y verificable.

### Principios Rectores
1. **Incremental**: Cada ticket = un incremento pequeño y testeable
2. **Instalable**: Cada fase termina con módulos funcionales
3. **Verificable**: Criterios de aceptación claros y pruebas manuales
4. **Sin deuda técnica**: Código limpio desde el inicio
5. **Alineado a arquitectura**: Extranet para operación, Enterprise para gobernanza

---

## 🏗️ ARQUITECTURA DE MÓDULOS

### Orden de Desarrollo (Dependencias)

```
FASE 0-1: FUNDAMENTOS
├── medical_prestadora          [Sin dependencias médicas]
├── medical_doctor              [Extiende res.partner]
├── medical_patient             [Extiende res.partner]
└── medical_core                [Depende de los anteriores]
    ├── medical.specialty
    ├── medical.location
    ├── medical.agenda
    └── medical.agenda.block

FASE 2: TURNOS
└── medical_appointment         [Depende de medical_core]
    └── medical.appointment

FASE 3: BRIDGES EXTRANET
├── extranet_admin_turnos       [extranet_admin + medical_appointment]
├── extranet_admin_prestadora   [extranet_admin + medical_prestadora]
└── extranet_doctor_appointment [extranet_doctor + medical_appointment]

FASE 4: WEB PÚBLICA
└── medical_appointment_web     [Controllers públicos]

FASE 5: RECEPCIÓN
├── medical_reception           [medical.reception.event]
└── extranet_admin_reception    [Bridge recepción]

FASE 6: PORTAL PACIENTE
└── extranet_patient_appointment [extranet_patient + medical_appointment]
```

---

## 📅 FASES DE DESARROLLO

### FASE 0: Estructura Base ("Hola Mundo")
**Objetivo:** Módulos instalables sin errores, estructura mínima
**Duración estimada:** 2-3 días
**Entregable:** 6 módulos instalables (sin lógica de negocio)

| Ticket | Módulo | Descripción |
|--------|--------|-------------|
| T001 | medical_prestadora | Manifest + init + security vacía |
| T002 | medical_doctor | Manifest + init + security vacía |
| T003 | medical_patient | Manifest + init + security vacía |
| T004 | medical_core | Manifest + init + security vacía |
| T005 | medical_appointment | Manifest + init + security vacía |
| T006 | medical_reception | Manifest + init + security vacía |

**Criterio de éxito:** `odoo -u all` sin errores

---

### FASE 1: Modelos y Seguridad Mínima
**Objetivo:** Modelos funcionales con CRUD básico en backend
**Duración estimada:** 5-7 días
**Entregable:** Modelos con campos, seguridad básica

| Ticket | Módulo | Modelo/Extensión |
|--------|--------|------------------|
| T007 | medical_prestadora | medical.prestadora (campos básicos) |
| T008 | medical_prestadora | Seguridad + access rights |
| T009 | medical_doctor | res.partner extensión (is_doctor) |
| T010 | medical_doctor | Seguridad + access rights |
| T011 | medical_patient | res.partner extensión (is_patient) |
| T012 | medical_patient | Seguridad + access rights |
| T013 | medical_doctor_prestadora | medical.doctor.prestadora (relación) |
| T014 | medical_core | medical.specialty |
| T015 | medical_core | medical.location |
| T016 | medical_core | medical.agenda |
| T017 | medical_core | medical.agenda.block |
| T018 | medical_core | Seguridad completa |
| T019 | medical_appointment | medical.appointment (campos básicos) |
| T020 | medical_appointment | Estados y transiciones |
| T021 | medical_appointment | Seguridad + access rights |
| T022 | medical_reception | medical.reception.event |
| T023 | medical_reception | Seguridad + access rights |

**Criterio de éxito:** CRUD funcional desde backend Odoo

---

### FASE 2: Vistas Backend Mínimas
**Objetivo:** UI administrativa funcional en Odoo Enterprise
**Duración estimada:** 4-5 días
**Entregable:** Vistas tree/form/search para cada modelo

| Ticket | Módulo | Vista |
|--------|--------|-------|
| T024 | medical_prestadora | Tree + Form + Search + Menú |
| T025 | medical_doctor | Form extendido res.partner |
| T026 | medical_patient | Form extendido res.partner |
| T027 | medical_doctor_prestadora | Tree + Form inline |
| T028 | medical_core | Vistas specialty + location |
| T029 | medical_core | Vistas agenda + agenda.block |
| T030 | medical_appointment | Tree + Form + Search |
| T031 | medical_appointment | Vista Calendar |
| T032 | medical_appointment | Vista Kanban por estado |
| T033 | medical_reception | Tree + Form + Search |
| T034 | Todos | Menús backend organizados |

**Criterio de éxito:** Navegación completa desde menú Odoo

---

### FASE 3: Bridges Extranet (Cards Estándar)
**Objetivo:** Integración con portal admin usando patrón `.medical-tool-card`
**Duración estimada:** 5-6 días
**Entregable:** Cards funcionales en portal admin

| Ticket | Módulo | Funcionalidad |
|--------|--------|---------------|
| T035 | extranet_admin_turnos | Manifest + estructura |
| T036 | extranet_admin_turnos | Card "Gestión de Turnos" |
| T037 | extranet_admin_turnos | Card "Gestión de Agendas" |
| T038 | extranet_admin_turnos | Card "Bloques de Agenda" |
| T039 | extranet_admin_prestadora | Manifest + estructura |
| T040 | extranet_admin_prestadora | Card "Obras Sociales" |
| T041 | extranet_doctor_appointment | Manifest + estructura |
| T042 | extranet_doctor_appointment | Card "Mi Agenda" |
| T043 | extranet_doctor_appointment | Card "Mis Bloqueos" |

**Criterio de éxito:** Cards visibles y navegables en portal

---

### FASE 4: Web Pública + Confirmación + Crons
**Objetivo:** Flujo completo de reserva web pública
**Duración estimada:** 7-10 días
**Entregable:** Reserva funcional sin login

| Ticket | Módulo | Funcionalidad |
|--------|--------|---------------|
| T044 | medical_appointment | Controller /book (estructura) |
| T045 | medical_appointment | Template selección especialidad |
| T046 | medical_appointment | Template selección médico |
| T047 | medical_appointment | Template calendario disponible |
| T048 | medical_appointment | Template formulario paciente |
| T049 | medical_appointment | Validaciones DNI/email/teléfono |
| T050 | medical_appointment | Creación turno + res.partner |
| T051 | medical_appointment | Template confirmación |
| T052 | medical_appointment | Email template reserva |
| T053 | medical_appointment | Token de confirmación |
| T054 | medical_appointment | Controller /confirm/<token> |
| T055 | medical_appointment | Cron recordatorios |
| T056 | medical_appointment | Cron cancelación automática |
| T057 | medical_appointment | Email template recordatorio |

**Criterio de éxito:** Reserva completa desde web anónima

---

### FASE 5: Recepción (Extranet Admin)
**Objetivo:** Operación de recepción desde portal admin
**Duración estimada:** 5-6 días
**Entregable:** Flujo de llegada/atención funcional

| Ticket | Módulo | Funcionalidad |
|--------|--------|---------------|
| T058 | extranet_admin_reception | Manifest + estructura |
| T059 | extranet_admin_reception | Card "Recepción del Día" |
| T060 | extranet_admin_reception | Vista turnos del día |
| T061 | extranet_admin_reception | Controller marcar llegada |
| T062 | extranet_admin_reception | Controller iniciar atención |
| T063 | extranet_admin_reception | Controller finalizar |
| T064 | extranet_admin_reception | Controller no_show |
| T065 | medical_reception | Métricas tiempo espera |

**Criterio de éxito:** Flujo completo waiting→in_attention→done

---

### FASE 6: Portal Paciente + Endurecimiento
**Objetivo:** Portal paciente + robustez del sistema
**Duración estimada:** 5-7 días
**Entregable:** Sistema completo y robusto

| Ticket | Módulo | Funcionalidad |
|--------|--------|---------------|
| T066 | extranet_patient_appointment | Manifest + estructura |
| T067 | extranet_patient_appointment | Card "Mis Turnos" |
| T068 | extranet_patient_appointment | Vista próximos turnos |
| T069 | extranet_patient_appointment | Vista historial |
| T070 | extranet_patient_appointment | Controller cancelar turno |
| T071 | Todos | Logs de auditoría |
| T072 | Todos | Constraints adicionales |
| T073 | Todos | Optimización queries |
| T074 | Todos | Tests unitarios básicos |

**Criterio de éxito:** Sistema completo MVP v1.0

---

## 🎯 VERSIONES Y MILESTONES

### MVP v1.0 (Fases 0-5)
- ✅ Gestión de prestadoras
- ✅ Gestión de médicos y pacientes
- ✅ Agendas y bloques
- ✅ Turnos con estados
- ✅ Reserva web pública
- ✅ Confirmación por email
- ✅ Recepción desde Extranet Admin
- ✅ Portal médico básico

### v1.1 (Fase 6)
- ✅ Portal paciente completo
- ✅ Auditoría y logs
- ✅ Optimizaciones

### v2.0 (Futuro)
- ⬜ Reportes y métricas avanzadas
- ⬜ Integración WhatsApp
- ⬜ Prácticas médicas
- ⬜ Autorizaciones por prestadora
- ⬜ Copagos
- ⬜ Liquidación médica

---

## 📊 MATRIZ DE DEPENDENCIAS

```
Módulo                      | Depende de
----------------------------|------------------------------------------
medical_prestadora          | extranet, mail
medical_doctor              | extranet
medical_patient             | extranet
medical_doctor_prestadora   | medical_prestadora, medical_doctor
medical_core                | medical_doctor, medical_patient
medical_appointment         | medical_core, medical_prestadora
medical_reception           | medical_appointment
extranet_admin_turnos       | extranet_admin, medical_appointment
extranet_admin_prestadora   | extranet_admin, medical_prestadora
extranet_admin_reception    | extranet_admin, medical_reception
extranet_doctor_appointment | extranet_doctor, medical_appointment
extranet_patient_appointment| extranet_patient, medical_appointment
```

---

## ⚠️ DECISIONES ARQUITECTÓNICAS

### Decisiones Confirmadas (Documentación Corregida)

✅ **Portal users NO usan grupos internos** - Escrituras vía controllers con `sudo()` + validaciones  
✅ **UI Portal Admin = card-grid** - Clase `.medical-tool-card`, sin tablas complejas  
✅ **Estados operativos en medical.reception.event** - No en medical.appointment  
✅ **Plus vive en medical.doctor.prestadora** - No en turno ni en prestadora  
✅ **Inspiración UI de calendar nativo** - Pero modelos propios desacoplados  

### TODO: Decisiones Pendientes

1. **Duración default de turno**: ¿30 min fijo o configurable por médico/especialidad?
   - Opción A: Campo en medical.agenda (slot_duration)
   - Opción B: Campo en medical.specialty
   - **Recomendación:** Opción A (más flexible)

2. **Cancelación por paciente**: ¿Hasta cuántas horas antes?
   - Opción A: Configurable globalmente
   - Opción B: Configurable por médico
   - **Recomendación:** Opción A para MVP, B para v2

3. **Múltiples agendas por día**: ¿Un médico puede tener mañana y tarde?
   - Opción A: Sí, múltiples registros medical.agenda
   - Opción B: No, un registro con breaks
   - **Recomendación:** Opción A (más simple)

---

## 📁 ARCHIVOS RELACIONADOS

- `TODO_TICKETS.md` - Tickets detallados con criterios de aceptación
- `TODO_CHECKLIST_QA.md` - Checklist de pruebas manuales
- `ESPECIFICACION_TECNICA_TURNOS_MEDICOS.md` - Especificación técnica
- `ESTRUCTURA_MODULOS.md` - Estructura de archivos
- `MODELOS_DETALLADOS.md` - Código de modelos
- `DIAGRAMAS_Y_FLUJOS.md` - Diagramas de flujo

---

**Documento creado por:** Cascade AI  
**Última actualización:** Diciembre 2024
