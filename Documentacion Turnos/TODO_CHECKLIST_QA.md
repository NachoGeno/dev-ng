# TODO CHECKLIST QA - Sistema de Turnos Médicos
## Pruebas Manuales por Módulo y Flujo

**Versión:** 1.0 | **Fecha:** Diciembre 2024

---

# 1. CHECKLIST POR MÓDULO

## 1.1 medical_prestadora

### Instalación
- [ ] Módulo aparece en lista de aplicaciones
- [ ] Se instala sin errores en log
- [ ] Menú "Obras Sociales" visible

### CRUD Backend
- [ ] **Crear:** Nueva prestadora con todos los campos
- [ ] **Leer:** Lista muestra registros correctamente
- [ ] **Actualizar:** Editar y guardar cambios
- [ ] **Eliminar:** Solo admin puede eliminar

### Validaciones
- [ ] Código único: duplicar código → error
- [ ] Campos requeridos: guardar sin nombre → error

### Chatter
- [ ] Tracking de cambios funciona
- [ ] Mensajes se registran

---

## 1.2 medical_doctor

### Instalación
- [ ] Módulo se instala sin errores
- [ ] No conflictos con extranet existente

### Campos en res.partner
- [ ] Crear contacto con is_doctor=True
- [ ] Campos doctor_* visibles
- [ ] Campos doctor_* editables
- [ ] Datos persisten al guardar

### Integración
- [ ] Selector de médico filtra solo is_doctor=True

---

## 1.3 medical_patient

### Instalación
- [ ] Módulo se instala sin errores

### Campos en res.partner
- [ ] Crear contacto con is_patient=True
- [ ] Campos patient_* visibles
- [ ] Many2one a prestadora funciona
- [ ] Selection grupo sanguíneo funciona

### Validaciones (cuando se implementen)
- [ ] DNI formato: solo números 7-8 dígitos
- [ ] DNI único: duplicar → error
- [ ] Email formato válido

---

## 1.4 medical_doctor_prestadora

### CRUD
- [ ] Crear relación médico-prestadora
- [ ] Editar plus_type y plus_amount
- [ ] Constraint único: duplicar relación → error

### Filtros
- [ ] Domain doctor_id muestra solo médicos
- [ ] Domain prestadora_id muestra solo activas

---

## 1.5 medical_core

### Specialty
- [ ] CRUD completo funciona
- [ ] Nombre único: duplicar → error

### Location
- [ ] CRUD completo funciona

### Agenda
- [ ] Crear agenda para médico
- [ ] Constraint: hora_fin > hora_inicio
- [ ] Selection día de semana funciona

### Agenda Block
- [ ] Crear bloqueo
- [ ] Constraint: fecha_fin >= fecha_inicio
- [ ] Estados draft/confirmed/canceled funcionan

---

## 1.6 medical_appointment

### Secuencia
- [ ] Primer turno = TURNO-000001
- [ ] Segundo turno = TURNO-000002

### CRUD
- [ ] Crear turno con todos los campos
- [ ] Datetime se computa correctamente
- [ ] Campos related funcionan

### Estados
- [ ] draft → reserved (action_reserve)
- [ ] reserved → confirmed (action_confirm)
- [ ] confirmed → done (action_done)
- [ ] reserved/confirmed → no_show (action_no_show)
- [ ] cualquiera excepto done → canceled (action_cancel)
- [ ] Transición inválida → UserError

### Vistas
- [ ] Tree muestra columnas correctas
- [ ] Form con statusbar funciona
- [ ] Calendar muestra turnos en fecha/hora
- [ ] Kanban agrupa por estado
- [ ] Search filtra correctamente

---

## 1.7 medical_reception

### CRUD
- [ ] Crear evento de recepción
- [ ] Campos related funcionan

### Estados
- [ ] waiting → in_attention (action_start_attention)
- [ ] in_attention → done (action_done)
- [ ] waiting → no_show (action_no_show)
- [ ] Actualiza estado del turno asociado

### Tiempos
- [ ] arrival_time se registra al crear
- [ ] start_attention_time se registra al iniciar
- [ ] end_time se registra al finalizar

---

# 2. CHECKLIST BRIDGES EXTRANET

## 2.1 extranet_admin_turnos

### Instalación
- [ ] Módulo se instala sin errores
- [ ] Hereda correctamente de extranet_admin

### UI Portal Admin
- [ ] Sección "Gestión de Turnos" visible
- [ ] Card "Gestión de Turnos" presente
- [ ] Card "Gestión de Agendas" presente
- [ ] Card "Bloques de Agenda" presente

### Interacción
- [ ] Hover effect en cards funciona
- [ ] Click en card abre vista correcta
- [ ] Estilo .medical-tool-card aplicado

---

## 2.2 extranet_admin_prestadora

### UI Portal Admin
- [ ] Card "Obras Sociales" visible
- [ ] Click abre gestión de prestadoras

---

## 2.3 extranet_admin_reception

### UI Portal Admin
- [ ] Card "Recepción del Día" visible
- [ ] Click abre vista de recepción

### Funcionalidad
- [ ] Lista solo turnos de hoy
- [ ] Botón "Llegó" funciona
- [ ] Botón "Iniciar Atención" funciona
- [ ] Botón "Finalizar" funciona
- [ ] Botón "No Asistió" funciona

---

## 2.4 extranet_doctor_appointment

### UI Portal Médico
- [ ] Card "Mi Agenda" visible
- [ ] Card "Mis Bloqueos" visible

### Seguridad
- [ ] Médico ve solo sus turnos
- [ ] Médico ve solo sus bloqueos
- [ ] No puede ver turnos de otros médicos

---

## 2.5 extranet_patient_appointment

### UI Portal Paciente
- [ ] Card "Mis Turnos" visible

### Funcionalidad
- [ ] Lista solo turnos propios
- [ ] Puede ver próximos turnos
- [ ] Puede ver historial
- [ ] Puede cancelar turno futuro

### Seguridad
- [ ] No puede ver turnos de otros pacientes
- [ ] No puede cancelar turno pasado

---

# 3. CHECKLIST FLUJO RESERVA WEB

## 3.1 Acceso Público

### Ruta /book
- [ ] Accesible sin login
- [ ] Muestra lista de especialidades
- [ ] Especialidades inactivas no aparecen

---

## 3.2 Selección Especialidad

### UI
- [ ] Cards/botones para cada especialidad
- [ ] Click navega a /book/specialty/{id}

---

## 3.3 Selección Médico

### UI
- [ ] Lista médicos de la especialidad
- [ ] Muestra nombre y datos relevantes
- [ ] Click navega a /book/doctor/{id}

---

## 3.4 Calendario Disponibilidad

### UI
- [ ] Muestra calendario semanal/mensual
- [ ] Slots disponibles clickeables
- [ ] Slots ocupados deshabilitados
- [ ] Bloques de agenda respetados

### Lógica
- [ ] No muestra fechas pasadas
- [ ] Respeta agenda del médico
- [ ] Respeta bloques de agenda
- [ ] Respeta turnos existentes

---

## 3.5 Formulario Paciente

### Campos
- [ ] DNI (requerido)
- [ ] Nombre (requerido)
- [ ] Email (requerido)
- [ ] Teléfono (requerido)
- [ ] Obra social (opcional)

### Validaciones Frontend
- [ ] DNI: solo números
- [ ] Email: formato válido
- [ ] Teléfono: mínimo 10 dígitos

### Validaciones Backend
- [ ] DNI existente → usa partner existente
- [ ] DNI nuevo → crea partner con is_patient=True
- [ ] Email duplicado con otro DNI → warning/error

---

## 3.6 Confirmación Reserva

### Creación
- [ ] Turno creado con state=reserved
- [ ] booking_source=web
- [ ] Token de confirmación generado

### UI
- [ ] Página de éxito muestra resumen
- [ ] Datos del turno visibles
- [ ] Instrucciones claras

### Email
- [ ] Email enviado al paciente
- [ ] Contiene datos del turno
- [ ] Contiene link de confirmación
- [ ] Contiene link de cancelación

---

## 3.7 Confirmación por Token

### Ruta /confirm/{token}
- [ ] Token válido → state=confirmed
- [ ] Token inválido → error amigable
- [ ] Token ya usado → mensaje apropiado
- [ ] Turno ya cancelado → mensaje apropiado

### Email
- [ ] Email de confirmación enviado

---

## 3.8 Cancelación por Token

### Ruta /cancel/{token}
- [ ] Token válido → formulario motivo
- [ ] Enviar → state=canceled
- [ ] cancellation_reason guardado

---

# 4. CHECKLIST FLUJO CONFIRMACIÓN AUTOMÁTICA

## 4.1 Cron Recordatorios

### Configuración
- [ ] Cron activo en Configuración → Técnico → Crons
- [ ] Intervalo correcto (diario)

### Ejecución
- [ ] Busca turnos reserved sin reminder_sent
- [ ] Filtra por días de anticipación
- [ ] Envía email de recordatorio
- [ ] Marca reminder_sent=True
- [ ] Registra reminder_sent_date

### Email
- [ ] Contiene datos del turno
- [ ] Contiene link de confirmación
- [ ] Contiene link de cancelación

---

## 4.2 Cron Cancelación Automática

### Ejecución
- [ ] Busca turnos reserved con reminder_sent=True
- [ ] Filtra turnos con fecha pasada
- [ ] Cambia state a canceled
- [ ] Registra motivo automático

### Email
- [ ] Notifica al paciente de cancelación

---

# 5. CHECKLIST FLUJO RECEPCIÓN

## 5.1 Inicio del Día

### Vista
- [ ] Lista turnos confirmed de hoy
- [ ] Ordenados por hora
- [ ] Muestra paciente, médico, hora

---

## 5.2 Llegada Paciente

### Acción
- [ ] Botón "Llegó" visible para turnos confirmed
- [ ] Click crea medical.reception.event
- [ ] state=waiting
- [ ] arrival_time registrado

### UI
- [ ] Turno aparece en "En Espera"
- [ ] Hora de llegada visible

---

## 5.3 Inicio Atención

### Acción
- [ ] Botón "Iniciar Atención" visible para waiting
- [ ] Click cambia state a in_attention
- [ ] start_attention_time registrado

### UI
- [ ] Turno aparece en "En Atención"
- [ ] Tiempo de espera calculado

---

## 5.4 Fin Atención

### Acción
- [ ] Botón "Finalizar" visible para in_attention
- [ ] Click cambia state a done
- [ ] end_time registrado
- [ ] Turno asociado pasa a done

### UI
- [ ] Turno desaparece de lista activa
- [ ] Aparece en historial del día

---

## 5.5 No Asistió

### Acción
- [ ] Botón "No Asistió" visible para waiting
- [ ] Click cambia state a no_show
- [ ] Turno asociado pasa a no_show

---

# 6. CHECKLIST FLUJO PORTAL MÉDICO

## 6.1 Acceso

### Autenticación
- [ ] Login como usuario médico
- [ ] Redirige a portal médico
- [ ] Cards de turnos visibles

---

## 6.2 Mi Agenda

### Vista
- [ ] Solo turnos propios
- [ ] Calendario o lista según preferencia
- [ ] Filtros por fecha funcionan

---

## 6.3 Mis Bloqueos

### CRUD
- [ ] Crear nuevo bloqueo
- [ ] Editar bloqueo existente
- [ ] Cancelar bloqueo

### Validaciones
- [ ] No puede crear bloqueo en pasado
- [ ] Warning si hay turnos en período

---

## 6.4 Turnos del Día

### Vista
- [ ] Lista turnos de hoy
- [ ] Muestra estado actual
- [ ] Datos del paciente visibles

---

# 7. CHECKLIST FLUJO PORTAL PACIENTE

## 7.1 Acceso

### Autenticación
- [ ] Login como usuario paciente
- [ ] Redirige a portal paciente
- [ ] Card "Mis Turnos" visible

---

## 7.2 Próximos Turnos

### Vista
- [ ] Solo turnos propios futuros
- [ ] Ordenados por fecha
- [ ] Muestra médico, especialidad, fecha, hora

---

## 7.3 Historial

### Vista
- [ ] Turnos pasados (done, no_show, canceled)
- [ ] Ordenados por fecha desc

---

## 7.4 Cancelar Turno

### Acción
- [ ] Botón visible solo para turnos futuros
- [ ] Respeta anticipación mínima (si configurada)
- [ ] Solicita motivo
- [ ] Cambia state a canceled

---

# 8. CHECKLIST SEGURIDAD

## 8.1 Permisos Backend

### Usuarios Internos
- [ ] Pueden leer todos los modelos
- [ ] Solo admin puede eliminar

### Portal Users
- [ ] NO pueden acceder a backend
- [ ] Solo lectura vía controllers

---

## 8.2 Controllers Portal

### Validaciones
- [ ] Verifican usuario autenticado
- [ ] Verifican propiedad del recurso
- [ ] Usan sudo() solo donde necesario
- [ ] Validan datos de entrada

---

## 8.3 Record Rules

### Médicos
- [ ] Solo ven sus turnos
- [ ] Solo ven sus agendas
- [ ] Solo ven sus bloqueos

### Pacientes
- [ ] Solo ven sus turnos

---

# 9. CHECKLIST PERFORMANCE

## 9.1 Queries

### Índices
- [ ] appointment_date indexado
- [ ] doctor_id indexado
- [ ] patient_id indexado
- [ ] state indexado

### Tiempos
- [ ] Lista turnos < 100ms
- [ ] Calendario < 200ms
- [ ] Búsqueda < 100ms

---

## 9.2 Carga

### Volumen
- [ ] 1000 turnos: UI responde bien
- [ ] 10000 turnos: paginación funciona

---

# 10. CHECKLIST ROLLBACK

## Por Módulo

### medical_prestadora
```sql
DROP TABLE IF EXISTS medical_prestadora CASCADE;
```

### medical_doctor_prestadora
```sql
DROP TABLE IF EXISTS medical_doctor_prestadora CASCADE;
```

### medical_core
```sql
DROP TABLE IF EXISTS medical_specialty CASCADE;
DROP TABLE IF EXISTS medical_location CASCADE;
DROP TABLE IF EXISTS medical_agenda CASCADE;
DROP TABLE IF EXISTS medical_agenda_block CASCADE;
```

### medical_appointment
```sql
DROP TABLE IF EXISTS medical_appointment CASCADE;
DELETE FROM ir_sequence WHERE code = 'medical.appointment';
```

### medical_reception
```sql
DROP TABLE IF EXISTS medical_reception_event CASCADE;
```

---

**Documento creado por:** Cascade AI  
**Última actualización:** Diciembre 2024
