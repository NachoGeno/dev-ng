# TODO TICKETS - Sistema de Turnos Médicos

**Versión:** 1.0 | **Fecha:** Diciembre 2024

---

# FASE 0: ESTRUCTURA BASE

## T001 — medical_prestadora: Estructura Base
**Objetivo:** Módulo instalable mínimo  
**Dependencias:** extranet, mail  
**Archivos:** `__init__.py`, `__manifest__.py`, `models/__init__.py`, `security/.gitkeep`  
**Criterios:**
- [ ] Módulo aparece en Aplicaciones
- [ ] Se instala sin errores
**Prueba:** Aplicaciones → Instalar → Verificar log sin errores  
**Rollback:** Desinstalar módulo

---

## T002 — medical_doctor: Estructura Base
**Objetivo:** Módulo instalable mínimo  
**Dependencias:** extranet  
**Archivos:** Igual que T001  
**Criterios:** [ ] Se instala sin errores  
**Rollback:** Desinstalar módulo

---

## T003 — medical_patient: Estructura Base
**Objetivo:** Módulo instalable mínimo  
**Dependencias:** extranet  
**Criterios:** [ ] Se instala sin errores

---

## T004 — medical_core: Estructura Base
**Objetivo:** Módulo instalable mínimo  
**Dependencias:** medical_doctor, medical_patient  
**Criterios:** [ ] Se instala con dependencias correctas

---

## T005 — medical_appointment: Estructura Base
**Objetivo:** Módulo instalable con estructura completa  
**Dependencias:** medical_core, medical_prestadora, mail, portal  
**Archivos:** models/, views/, controllers/, wizards/, security/, data/, static/  
**Criterios:** [ ] Estructura completa creada

---

## T006 — medical_reception: Estructura Base
**Objetivo:** Módulo instalable mínimo  
**Dependencias:** medical_appointment  
**Criterios:** [ ] Se instala después de medical_appointment

---

# FASE 1: MODELOS Y SEGURIDAD

## T007 — medical_prestadora: Modelo
**Objetivo:** Modelo medical.prestadora con campos básicos  
**Campos:** name, code, active, phone, email, website, notes  
**Herencia:** mail.thread, mail.activity.mixin  
**Constraint:** code único  
**Criterios:**
- [ ] Tabla existe en BD
- [ ] Constraint funciona
**Prueba:** Crear prestadora, intentar duplicar código → debe fallar

---

## T008 — medical_prestadora: Seguridad
**Objetivo:** ir.model.access.csv  
**Permisos:** User=read, Admin=CRUD  
**Criterios:** [ ] Permisos verificables en Técnico → Seguridad

---

## T009 — medical_doctor: Extensión res.partner
**Objetivo:** Campos de médico en res.partner  
**Campos:** doctor_specialty, doctor_license_number, doctor_phone, doctor_email  
**Criterios:**
- [ ] Campos visibles cuando is_doctor=True
- [ ] Datos persisten
**Prueba:** Crear contacto médico, completar campos, guardar, recargar

---

## T010 — medical_doctor: Seguridad
**Objetivo:** Verificar permisos heredados de res.partner  
**Criterios:** [ ] Usuario interno puede editar campos doctor_*

---

## T011 — medical_patient: Extensión res.partner
**Objetivo:** Campos de paciente en res.partner  
**Campos:** patient_dni, patient_birth_date, patient_phone, patient_email, patient_prestadora_id, patient_prestadora_plan, patient_prestadora_number, patient_emergency_contact, patient_emergency_phone, patient_blood_type, patient_allergies, patient_medical_notes  
**Criterios:**
- [ ] Campos visibles cuando is_patient=True
- [ ] Many2one a prestadora funciona

---

## T012 — medical_patient: Seguridad
**Criterios:** [ ] Usuario interno puede editar campos patient_*

---

## T013 — medical_doctor_prestadora: Modelo Relación
**Objetivo:** Modelo para relación médico-prestadora con plus  
**Campos:** doctor_id, prestadora_id, plus_type, plus_amount, currency_id, active, date_from, date_to  
**Constraint:** unique(doctor_id, prestadora_id)  
**Criterios:**
- [ ] Modelo existe
- [ ] Constraint único funciona
- [ ] Domain filtra solo médicos

---

## T014 — medical_core: Modelo Specialty
**Objetivo:** Modelo medical.specialty  
**Campos:** name, code, active, description  
**Constraint:** name único  
**Criterios:** [ ] Modelo existe, constraint funciona

---

## T015 — medical_core: Modelo Location
**Objetivo:** Modelo medical.location  
**Campos:** name, code, active, address, capacity  
**Criterios:** [ ] Modelo existe

---

## T016 — medical_core: Modelo Agenda
**Objetivo:** Modelo medical.agenda  
**Campos:** doctor_id, day_of_week, time_from, time_to, slot_duration, location_id, active, date_from, date_to  
**Constraint:** time_to > time_from  
**Criterios:**
- [ ] Modelo existe
- [ ] Constraint de horas funciona

---

## T017 — medical_core: Modelo Agenda Block
**Objetivo:** Modelo medical.agenda.block  
**Campos:** name, doctor_id, date_from, date_to, all_day, time_from, time_to, block_type, state, notes  
**Estados:** draft, confirmed, canceled  
**Constraint:** date_to >= date_from  
**Criterios:** [ ] Modelo existe, constraint funciona

---

## T018 — medical_core: Seguridad
**Objetivo:** ir.model.access.csv para specialty, location, agenda, agenda.block  
**Permisos:** User=read, Admin=CRUD  
**Criterios:** [ ] Permisos correctos para cada modelo

---

## T019 — medical_appointment: Modelo Básico
**Objetivo:** Modelo medical.appointment  
**Campos:** name (secuencia), doctor_id, patient_id, specialty_id, location_id, prestadora_id, appointment_date, appointment_time, duration, appointment_datetime (computed), state, notes, cancellation_reason, booking_source  
**Estados:** draft, reserved, confirmed, done, no_show, canceled  
**Criterios:**
- [ ] Secuencia genera TURNO-000001
- [ ] Datetime se computa correctamente

---

## T020 — medical_appointment: Estados y Transiciones
**Objetivo:** Métodos action_reserve, action_confirm, action_done, action_no_show, action_cancel  
**Criterios:**
- [ ] draft → reserved funciona
- [ ] reserved → confirmed funciona
- [ ] Transiciones inválidas lanzan error

---

## T021 — medical_appointment: Seguridad
**Objetivo:** ir.model.access.csv  
**Permisos:** User=read, Admin=CRUD, Portal=read  
**Criterios:** [ ] Permisos correctos

---

## T022 — medical_reception: Modelo Event
**Objetivo:** Modelo medical.reception.event  
**Campos:** appointment_id, doctor_id (related), patient_id (related), state, arrival_time, start_attention_time, end_time, notes  
**Estados:** waiting, in_attention, done, no_show  
**Métodos:** action_start_attention, action_done, action_no_show  
**Criterios:**
- [ ] Transiciones funcionan
- [ ] Actualiza estado del turno asociado

---

## T023 — medical_reception: Seguridad
**Permisos:** User=read/write/create, Admin=CRUD  
**Criterios:** [ ] Usuario puede crear eventos

---

# FASE 2: VISTAS BACKEND

## T024 — medical_prestadora: Vistas
**Objetivo:** Tree, Form, Search, Menú  
**Criterios:**
- [ ] Menú visible
- [ ] CRUD funciona desde UI
- [ ] Chatter funciona

---

## T025 — medical_doctor: Form Extendido
**Objetivo:** Extender form de res.partner con campos doctor_*  
**Criterios:** [ ] Campos visibles en tab separado cuando is_doctor=True

---

## T026 — medical_patient: Form Extendido
**Objetivo:** Extender form de res.partner con campos patient_*  
**Criterios:** [ ] Campos visibles en tab separado cuando is_patient=True

---

## T027 — medical_doctor_prestadora: Vistas
**Objetivo:** Tree, Form inline  
**Criterios:** [ ] Editable desde médico y desde prestadora

---

## T028 — medical_core: Vistas Specialty + Location
**Objetivo:** Tree, Form, Search, Menú para ambos  
**Criterios:** [ ] CRUD funciona

---

## T029 — medical_core: Vistas Agenda + Block
**Objetivo:** Tree, Form, Search para agenda y bloques  
**Criterios:** [ ] CRUD funciona

---

## T030 — medical_appointment: Vistas Completas
**Objetivo:** Tree, Form con statusbar, Search con filtros  
**Criterios:**
- [ ] Botones de estado en header
- [ ] Statusbar muestra progreso
- [ ] Filtros por estado/fecha/médico

---

## T031 — medical_appointment: Vista Calendar
**Objetivo:** Vista calendario semanal  
**Criterios:**
- [ ] Turnos en fecha/hora correcta
- [ ] Colores por médico

---

## T032 — medical_appointment: Vista Kanban
**Objetivo:** Kanban agrupado por estado  
**Criterios:** [ ] Drag & drop cambia estado

---

## T033 — medical_reception: Vistas
**Objetivo:** Tree, Form, Search  
**Criterios:** [ ] CRUD funciona

---

## T034 — Todos: Menús Backend
**Objetivo:** Organizar menús en estructura coherente  
**Criterios:** [ ] Navegación clara desde menú principal

---

# FASE 3: BRIDGES EXTRANET

## T035 — extranet_admin_turnos: Estructura
**Objetivo:** Módulo bridge básico  
**Dependencias:** extranet_admin, medical_appointment  
**Criterios:** [ ] Sección "Gestión de Turnos" visible en portal admin

---

## T036 — extranet_admin_turnos: Card Turnos
**Objetivo:** Card "Gestión de Turnos" con .medical-tool-card  
**Criterios:** [ ] Card visible, hover funciona, click abre turnos

---

## T037 — extranet_admin_turnos: Card Agendas
**Objetivo:** Card "Gestión de Agendas"  
**Criterios:** [ ] Card funcional

---

## T038 — extranet_admin_turnos: Card Bloques
**Objetivo:** Card "Bloques de Agenda"  
**Criterios:** [ ] Card funcional

---

## T039 — extranet_admin_prestadora: Estructura
**Objetivo:** Módulo bridge para prestadoras  
**Dependencias:** extranet_admin, medical_prestadora  
**Criterios:** [ ] Módulo instalable

---

## T040 — extranet_admin_prestadora: Card
**Objetivo:** Card "Obras Sociales"  
**Criterios:** [ ] Card funcional

---

## T041 — extranet_doctor_appointment: Estructura
**Objetivo:** Módulo bridge para portal médico  
**Dependencias:** extranet_doctor, medical_appointment  
**Criterios:** [ ] Módulo instalable

---

## T042 — extranet_doctor_appointment: Card Mi Agenda
**Objetivo:** Card "Mi Agenda" para médicos  
**Criterios:** [ ] Médico ve solo su agenda

---

## T043 — extranet_doctor_appointment: Card Mis Bloqueos
**Objetivo:** Card "Mis Bloqueos"  
**Criterios:** [ ] Médico puede gestionar sus bloqueos

---

# FASE 4: WEB PÚBLICA

## T044 — Controller /book
**Objetivo:** Ruta pública para iniciar reserva  
**Criterios:** [ ] /book accesible sin login, lista especialidades

---

## T045 — Template Selección Especialidad
**Objetivo:** UI para elegir especialidad  
**Criterios:** [ ] Lista especialidades activas

---

## T046 — Template Selección Médico
**Objetivo:** UI para elegir médico de especialidad  
**Criterios:** [ ] Lista médicos de la especialidad

---

## T047 — Template Calendario
**Objetivo:** UI para elegir fecha/hora  
**Criterios:** [ ] Muestra slots disponibles

---

## T048 — Template Formulario Paciente
**Objetivo:** Formulario DNI, email, teléfono  
**Criterios:** [ ] Campos requeridos validados

---

## T049 — Validaciones
**Objetivo:** Validar DNI (7-8 dígitos), email, teléfono  
**Criterios:** [ ] Errores claros al usuario

---

## T050 — Creación Turno + Partner
**Objetivo:** Crear turno y res.partner si no existe  
**Criterios:**
- [ ] DNI existente → usa partner existente
- [ ] DNI nuevo → crea partner

---

## T051 — Template Confirmación
**Objetivo:** Página de éxito con datos del turno  
**Criterios:** [ ] Muestra resumen del turno

---

## T052 — Email Template Reserva
**Objetivo:** Email automático al reservar  
**Criterios:** [ ] Email enviado con datos del turno

---

## T053 — Token Confirmación
**Objetivo:** Generar token único para confirmar  
**Criterios:** [ ] Token en turno, link en email

---

## T054 — Controller /confirm/<token>
**Objetivo:** Ruta para confirmar turno  
**Criterios:** [ ] Token válido → state=confirmed

---

## T055 — Cron Recordatorios
**Objetivo:** Enviar recordatorios X días antes  
**Criterios:** [ ] Cron ejecuta, emails enviados

---

## T056 — Cron Cancelación Automática
**Objetivo:** Cancelar turnos no confirmados  
**Criterios:** [ ] Turnos pasados sin confirmar → canceled

---

## T057 — Email Template Recordatorio
**Objetivo:** Template de recordatorio  
**Criterios:** [ ] Email con link de confirmación

---

# FASE 5: RECEPCIÓN

## T058 — extranet_admin_reception: Estructura
**Objetivo:** Módulo bridge para recepción  
**Dependencias:** extranet_admin, medical_reception  
**Criterios:** [ ] Módulo instalable

---

## T059 — Card Recepción del Día
**Objetivo:** Card principal de recepción  
**Criterios:** [ ] Card visible en portal admin

---

## T060 — Vista Turnos del Día
**Objetivo:** Lista de turnos de hoy  
**Criterios:** [ ] Solo turnos confirmed de hoy

---

## T061-T064 — Controllers Recepción
**Objetivo:** Marcar llegada, iniciar atención, finalizar, no_show  
**Criterios:** [ ] Cada acción actualiza estado correctamente

---

## T065 — Métricas Tiempo Espera
**Objetivo:** Calcular tiempo de espera promedio  
**Criterios:** [ ] Métrica visible en dashboard

---

# FASE 6: PORTAL PACIENTE + ENDURECIMIENTO

## T066 — extranet_patient_appointment: Estructura
**Objetivo:** Módulo bridge para portal paciente  
**Dependencias:** extranet_patient, medical_appointment  
**Criterios:** [ ] Módulo instalable

---

## T067 — Card Mis Turnos
**Objetivo:** Card para ver turnos propios  
**Criterios:** [ ] Paciente ve solo sus turnos

---

## T068 — Vista Próximos Turnos
**Objetivo:** Lista de turnos futuros  
**Criterios:** [ ] Solo turnos del paciente logueado

---

## T069 — Vista Historial
**Objetivo:** Lista de turnos pasados  
**Criterios:** [ ] Turnos done/no_show/canceled

---

## T070 — Controller Cancelar Turno
**Objetivo:** Paciente puede cancelar su turno  
**Criterios:** [ ] Solo turnos futuros, con anticipación mínima

---

## T071 — Logs de Auditoría
**Objetivo:** Registrar acciones críticas  
**Criterios:** [ ] Logs en chatter y/o modelo dedicado

---

## T072 — Constraints Adicionales
**Objetivo:** Validaciones de negocio faltantes  
**Criterios:** [ ] No doble turno mismo horario

---

## T073 — Optimización Queries
**Objetivo:** Índices y optimizaciones  
**Criterios:** [ ] Queries principales < 100ms

---

## T074 — Tests Unitarios Básicos
**Objetivo:** Tests para flujos críticos  
**Criterios:** [ ] Tests pasan en CI

---

**Documento creado por:** Cascade AI  
**Última actualización:** Diciembre 2024
