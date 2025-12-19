# DIAGRAMAS Y FLUJOS DETALLADOS
## Sistema de Gestión de Turnos Médicos

---

## 1. DIAGRAMA DE CASOS DE USO

```
┌─────────────────────────────────────────────────────────────┐
│                  SISTEMA DE TURNOS MÉDICOS                  │
└─────────────────────────────────────────────────────────────┘

ACTORES:
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│ Administrativo│     │    Médico    │     │   Paciente   │
└──────────────┘     └──────────────┘     └──────────────┘
       │                    │                     │
       │                    │                     │
       ├─► Gestionar Turnos│                     │
       │                    │                     │
       ├─► Gestionar Agendas                     │
       │         ◄──────────┤                     │
       │                    │                     │
       ├─► Gestionar Bloques                     │
       │         ◄──────────┤                     │
       │                    │                     │
       ├─► Gestionar Prestadoras                 │
       │                    │                     │
       │                    ├─► Ver Agenda Propia│
       │                    │                     │
       │                    ├─► Confirmar Asistencia
       │                    │                     │
       │                    ├─► Marcar Estados   │
       │                    │                     │
       │                    │                     ├─► Ver Mis Turnos
       │                    │                     │
       │                    │                     ├─► Cancelar Turno
       │                    │                     │
       │                    │                     └─► Ver Historial

┌──────────────┐
│Usuario Público│
└──────────────┘
       │
       └─► Reservar Turno Web
```

---

## 2. FLUJO DETALLADO: RESERVA WEB PÚBLICA

### 2.1 Diagrama de Secuencia

```
Usuario          Web Controller      Appointment Model    Partner Model     Email Service
  │                    │                    │                  │                 │
  │──Accede a /book───►│                    │                  │                 │
  │                    │                    │                  │                 │
  │◄─Página Reserva────│                    │                  │                 │
  │                    │                    │                  │                 │
  │──Selecciona────────►│                    │                  │                 │
  │  Especialidad       │                    │                  │                 │
  │                    │                    │                  │                 │
  │◄─Lista Médicos─────│                    │                  │                 │
  │                    │                    │                  │                 │
  │──Selecciona────────►│                    │                  │                 │
  │  Médico            │                    │                  │                 │
  │                    │                    │                  │                 │
  │                    │──Buscar Agenda────►│                  │                 │
  │                    │                    │                  │                 │
  │◄─Calendario────────│◄─Disponibilidad────│                  │                 │
  │  Disponible        │                    │                  │                 │
  │                    │                    │                  │                 │
  │──Selecciona────────►│                    │                  │                 │
  │  Fecha/Hora        │                    │                  │                 │
  │                    │                    │                  │                 │
  │◄─Formulario────────│                    │                  │                 │
  │  Datos             │                    │                  │                 │
  │                    │                    │                  │                 │
  │──Completa──────────►│                    │                  │                 │
  │  Formulario        │                    │                  │                 │
  │  (DNI, Email, Tel) │                    │                  │                 │
  │                    │                    │                  │                 │
  │                    │──Validar DNI──────────────────────────►│                 │
  │                    │                    │                  │                 │
  │                    │◄─¿Existe?─────────────────────────────│                 │
  │                    │                    │                  │                 │
  │                    │  [SI NO EXISTE]    │                  │                 │
  │                    │──Crear Partner────────────────────────►│                 │
  │                    │  (is_patient=True) │                  │                 │
  │                    │                    │                  │                 │
  │                    │──Crear Turno──────►│                  │                 │
  │                    │  (state=reserved)  │                  │                 │
  │                    │                    │                  │                 │
  │                    │◄─Turno Creado──────│                  │                 │
  │                    │                    │                  │                 │
  │                    │──Enviar Email──────────────────────────────────────────►│
  │                    │  (Confirmación +   │                  │                 │
  │                    │   Invitación)      │                  │                 │
  │                    │                    │                  │                 │
  │◄─Página────────────│                    │                  │                 │
  │  Confirmación      │                    │                  │                 │
  │                    │                    │                  │                 │
```

### 2.2 Validaciones en Reserva Web

```
VALIDACIONES AL RESERVAR:

1. VALIDACIÓN DE DNI
   ├─► Formato: Solo números, 7-8 dígitos
   ├─► Unicidad: No duplicado en sistema
   └─► Obligatorio: Campo requerido

2. VALIDACIÓN DE EMAIL
   ├─► Formato: email@dominio.com
   ├─► Obligatorio: Campo requerido
   └─► Verificación: Envío de confirmación

3. VALIDACIÓN DE TELÉFONO
   ├─► Formato: Números y símbolos permitidos
   ├─► Obligatorio: Campo requerido
   └─► Longitud: Mínimo 10 dígitos

4. VALIDACIÓN DE DISPONIBILIDAD
   ├─► Fecha no pasada
   ├─► Horario dentro de agenda médica
   ├─► No hay turno existente en ese horario
   └─► No hay bloqueo de agenda

5. VALIDACIÓN DE MÉDICO
   ├─► Médico activo
   ├─► Médico con agenda configurada
   └─► Médico acepta la obra social (validación contra medical.doctor.prestadora vigente)
```

---

## 3. FLUJO DETALLADO: CONFIRMACIÓN DE TURNOS

### 3.1 Proceso de Confirmación

```
CRON JOB DIARIO (08:00 AM)
         │
         ▼
┌─────────────────────────────────────────┐
│ Buscar turnos que requieren confirmación│
│ - state = 'reserved'                    │
│ - requires_confirmation = True          │
│ - reminder_sent = False                 │
│ - fecha en X días (configurable)        │
└─────────────────────────────────────────┘
         │
         ▼
    ¿Hay turnos?
         │
    ┌────┴────┐
    │         │
   NO        SI
    │         │
   FIN        ▼
         ┌─────────────────────────────┐
         │ Para cada turno encontrado: │
         └─────────────────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │ Generar link de confirmación│
         │ /appointment/confirm/TOKEN  │
         └─────────────────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │ Enviar Email con:           │
         │ - Datos del turno           │
         │ - Link de confirmación      │
         │ - Link de cancelación       │
         └─────────────────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │ Marcar:                     │
         │ - reminder_sent = True      │
         │ - reminder_sent_date = now()│
         └─────────────────────────────┘
                    │
                    ▼
                   FIN
```

### 3.2 Proceso de Confirmación por Usuario

```
USUARIO RECIBE EMAIL
         │
         ▼
    ¿Qué hace?
         │
    ┌────┴────────────┐
    │                 │
CONFIRMAR        CANCELAR
    │                 │
    ▼                 ▼
┌─────────┐    ┌─────────────┐
│ Click   │    │ Click       │
│ Link    │    │ Cancelar    │
│ Confirmar│   └─────────────┘
└─────────┘           │
    │                 ▼
    ▼          ┌─────────────┐
┌─────────┐    │ Wizard      │
│ Validar │    │ Motivo      │
│ Token   │    └─────────────┘
└─────────┘           │
    │                 ▼
    ▼          ┌─────────────┐
┌─────────┐    │ state =     │
│ state = │    │ 'canceled'  │
│'confirmed'   └─────────────┘
└─────────┘           │
    │                 ▼
    ▼          ┌─────────────┐
┌─────────┐    │ Email       │
│ Email   │    │ Cancelación │
│ Confirmación │              │
└─────────┘    └─────────────┘
    │                 │
    └────────┬────────┘
             ▼
            FIN
```

### 3.3 Cancelación Automática

```
CRON JOB DIARIO (08:00 AM)
         │
         ▼
┌─────────────────────────────────────────┐
│ Buscar turnos sin confirmar:           │
│ - state = 'reserved'                    │
│ - requires_confirmation = True          │
│ - reminder_sent = True                  │
│ - fecha < hoy                           │
└─────────────────────────────────────────┘
         │
         ▼
    ¿Hay turnos?
         │
    ┌────┴────┐
    │         │
   NO        SI
    │         │
   FIN        ▼
         ┌─────────────────────────────┐
         │ Para cada turno:            │
         │ - state = 'canceled'        │
         │ - cancellation_reason =     │
         │   "Auto-cancelado por falta │
         │    de confirmación"         │
         └─────────────────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │ Enviar Email notificación   │
         │ de cancelación              │
         └─────────────────────────────┘
                    │
                    ▼
         ┌─────────────────────────────┐
         │ Liberar horario en agenda   │
         └─────────────────────────────┘
                    │
                    ▼
                   FIN
```

---

## 4. FLUJO DETALLADO: GESTIÓN DE AGENDA MÉDICA

### 4.1 Configuración de Agenda Semanal

```
MÉDICO/ADMIN ACCEDE A GESTIÓN DE AGENDA
         │
         ▼
┌─────────────────────────────────────────┐
│ Vista Calendario Semanal                │
│ Lun | Mar | Mié | Jue | Vie | Sáb | Dom│
└─────────────────────────────────────────┘
         │
         ▼
    ¿Qué hacer?
         │
    ┌────┴────────────┐
    │                 │
AGREGAR HORARIO   EDITAR HORARIO
    │                 │
    ▼                 ▼
┌─────────┐    ┌─────────────┐
│ Click   │    │ Click en    │
│ Día     │    │ horario     │
└─────────┘    │ existente   │
    │          └─────────────┘
    ▼                 │
┌─────────────────────┴─────────────┐
│ Formulario:                       │
│ - Día de la semana                │
│ - Hora desde (ej: 08:00)          │
│ - Hora hasta (ej: 12:00)          │
│ - Duración de turno (ej: 30 min)  │
│ - Fecha desde (opcional)          │
│ - Fecha hasta (opcional)          │
└───────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│ VALIDACIONES:                           │
│ 1. Hora hasta > Hora desde             │
│ 2. No solapamiento con otras agendas   │
│ 3. Duración turno > 0                  │
└─────────────────────────────────────────┘
         │
         ▼
    ¿Válido?
         │
    ┌────┴────┐
    │         │
   NO        SI
    │         │
    ▼         ▼
┌─────────┐ ┌─────────────┐
│ Mostrar │ │ Guardar     │
│ Errores │ │ Agenda      │
└─────────┘ └─────────────┘
    │              │
    └──────┬───────┘
           ▼
┌─────────────────────────────────────────┐
│ Actualizar Vista Calendario             │
│ Mostrar horarios configurados           │
└─────────────────────────────────────────┘
           │
           ▼
          FIN
```

### 4.2 Cálculo de Slots Disponibles

```python
# Algoritmo para calcular slots disponibles

def get_available_slots(doctor_id, date):
    """
    Obtener slots disponibles para un médico en una fecha
    """
    # 1. Obtener día de la semana
    day_of_week = str(date.weekday())
    
    # 2. Buscar agenda del médico para ese día
    agenda = search([
        ('doctor_id', '=', doctor_id),
        ('day_of_week', '=', day_of_week),
        ('active', '=', True),
        '|',
        ('date_from', '<=', date),
        ('date_from', '=', False),
        '|',
        ('date_to', '>=', date),
        ('date_to', '=', False)
    ])
    
    if not agenda:
        return []  # No hay agenda configurada
    
    # 3. Verificar bloques de agenda
    blocks = search([
        ('doctor_id', '=', doctor_id),
        ('state', '=', 'confirmed'),
        ('date_from', '<=', date),
        ('date_to', '>=', date)
    ])
    
    if blocks and blocks.all_day:
        return []  # Día completamente bloqueado
    
    # 4. Generar slots según configuración
    slots = []
    current_time = agenda.time_from
    slot_duration = agenda.slot_duration / 60.0  # Convertir a horas
    
    while current_time < agenda.time_to:
        # Verificar si el slot está bloqueado
        is_blocked = False
        for block in blocks:
            if not block.all_day:
                if block.time_from <= current_time < block.time_to:
                    is_blocked = True
                    break
        
        # Solo los turnos activos bloquean slots
        existing_appointment = search([
            ('doctor_id', '=', doctor_id),
            ('appointment_date', '=', date),
            ('appointment_time', '=', current_time),
            # Excluir también no_show y done, solo activos bloquean
            ('state', 'not in', ['canceled', 'no_show', 'done'])
        ])
        
        if not is_blocked and not existing_appointment:
            slots.append({
                'time': current_time,
                'available': True
            })
        
        current_time += slot_duration
    
    return slots
```

---

## 5. FLUJO DETALLADO: BLOQUEO DE AGENDA

### 5.1 Creación de Bloqueo

```
MÉDICO/ADMIN CREA BLOQUEO
         │
         ▼
┌─────────────────────────────────────────┐
│ Formulario Bloqueo:                     │
│ - Motivo (ej: "Vacaciones")            │
│ - Médico                                │
│ - Fecha desde                           │
│ - Fecha hasta                           │
│ - ¿Todo el día? [SI/NO]                │
│   └─► Si NO: Hora desde/hasta          │
│ - Tipo: Vacaciones/Licencia/Otro       │
└─────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│ VALIDACIONES:                           │
│ 1. Fecha hasta >= Fecha desde          │
│ 2. Si parcial: Hora hasta > Hora desde│
└─────────────────────────────────────────┘
         │
         ▼
    ¿Válido?
         │
    ┌────┴────┐
    │         │
   NO        SI
    │         │
    ▼         ▼
┌─────────┐ ┌─────────────────────────────┐
│ Mostrar │ │ Buscar turnos en período:   │
│ Errores │ │ - doctor_id = médico        │
└─────────┘ │ - date entre desde/hasta    │
    │       │ - state != canceled/done    │
    │       └─────────────────────────────┘
    │                  │
    │                  ▼
    │             ¿Hay turnos?
    │                  │
    │         ┌────────┴────────┐
    │         │                 │
    │        NO                SI
    │         │                 │
    │         ▼                 ▼
    │    ┌─────────┐    ┌─────────────────┐
    │    │ Guardar │    │ Mostrar         │
    │    │ Bloqueo │    │ advertencia:    │
    │    │ state=  │    │ "Existen X      │
    │    │ draft   │    │  turnos activos"│
    │    └─────────┘    └─────────────────┘
    │         │                 │
    │         ▼                 ▼
    │    ┌─────────┐    ┌─────────────────┐
    │    │¿Confirmar?   │ Opciones:       │
    │    └─────────┘    │ 1. Cancelar     │
    │         │         │    turnos       │
    │    ┌────┴────┐    │ 2. Reprogramar  │
    │    │         │    │    turnos       │
    │   SI        NO    │ 3. Cancelar     │
    │    │         │    │    bloqueo      │
    │    ▼         │    └─────────────────┘
    │┌─────────┐  │              │
    ││ state = │  │              │
    ││confirmed│  │              │
    │└─────────┘  │              │
    │    │        │              │
    └────┴────────┴──────────────┘
              │
              ▼
             FIN
```

---

## 6. MÁQUINA DE ESTADOS DEL TURNO

```
┌─────────────────────────────────────────────────────────────┐
│                  ESTADOS DEL TURNO                          │
└─────────────────────────────────────────────────────────────┘

ESTADO: DRAFT (Borrador)
├─► Descripción: Turno creado pero no reservado
├─► Acciones permitidas:
│   ├─► action_reserve() → RESERVED
│   └─► action_cancel() → CANCELED
└─► Visible para: Admin, Médico (propio)

ESTADO: RESERVED (Reservado)
├─► Descripción: Turno reservado, esperando confirmación
├─► Acciones permitidas:
│   ├─► action_confirm() → CONFIRMED
│   ├─► action_no_show() → NO_SHOW
│   └─► action_cancel() → CANCELED
├─► Notificaciones:
│   └─► Email de reserva al paciente
└─► Visible para: Admin, Médico, Paciente

ESTADO: CONFIRMED (Confirmado)
├─► Descripción: Turno confirmado por paciente
├─► Acciones permitidas:
│   ├─► action_no_show() → NO_SHOW
│   └─► action_cancel() → CANCELED
├─► Notificaciones:
│   ├─► Email de confirmación al paciente
│   └─► Recordatorio X días antes
└─► Visible para: Admin, Médico, Paciente

ESTADO: DONE (Finalizado)
├─► Descripción: Consulta finalizada exitosamente
├─► Acciones permitidas: Ninguna (estado final)
└─► Visible para: Admin, Médico, Paciente

ESTADO: NO_SHOW (No Asistió)
├─► Descripción: Paciente no se presentó
├─► Acciones permitidas: Ninguna (estado final)
└─► Visible para: Admin, Médico

ESTADO: CANCELED (Cancelado)
├─► Descripción: Turno cancelado
├─► Requiere: Motivo de cancelación
├─► Acciones permitidas: Ninguna (estado final)
└─► Visible para: Admin, Médico, Paciente
```

Nota: Los estados operativos de llegada y atención se gestionan en el módulo medical.reception.event.

## 6.1 MÁQUINA DE ESTADOS DE RECEPCIÓN

```
┌────────────┐     ┌───────────────┐     ┌────────────┐     ┌─────────────┐
│  waiting   │ ──► │ in_attention  │ ──► │   done     │
└────────────┘     └───────────────┘     └────────────┘
       │
       └────────────► no_show
```

Estados:
- waiting: Paciente en sala de espera.
- in_attention: Paciente en atención médica.
- done: Consulta finalizada.
- no_show: Paciente no asistió.

Este flujo de estados de recepción es operado exclusivamente desde Extranet Admin (Recepción).

---

## 7. FLUJO DE NOTIFICACIONES

```
EVENTOS QUE DISPARAN NOTIFICACIONES:

1. RESERVA DE TURNO (state → reserved)
   ├─► Destinatario: Paciente
   ├─► Contenido:
   │   ├─► Confirmación de reserva
   │   ├─► Datos del turno (fecha, hora, médico)
   │   ├─► Dirección del consultorio
   │   ├─► Link para confirmar
   │   └─► Link para cancelar
   └─► Template: email_template_appointment_reserved

2. CONFIRMACIÓN DE TURNO (state → confirmed)
   ├─► Destinatario: Paciente
   ├─► Contenido:
   │   ├─► Confirmación recibida
   │   ├─► Recordatorio de datos
   │   └─► Instrucciones pre-consulta
   └─► Template: email_template_appointment_confirmed

3. RECORDATORIO (X días antes)
   ├─► Destinatario: Paciente
   ├─► Contenido:
   │   ├─► Recordatorio de turno próximo
   │   ├─► Datos del turno
   │   ├─► Link para confirmar (si no confirmado)
   │   └─► Link para cancelar
   └─► Template: email_template_appointment_reminder

4. CANCELACIÓN (state → canceled)
   ├─► Destinatario: Paciente y Médico
   ├─► Contenido:
   │   ├─► Notificación de cancelación
   │   ├─► Motivo de cancelación
   │   └─► Link para reprogramar
   └─► Template: email_template_appointment_canceled

5. REPROGRAMACIÓN
   ├─► Destinatario: Paciente
   ├─► Contenido:
   │   ├─► Notificación de cambio
   │   ├─► Datos antiguos vs nuevos
   │   └─► Link para confirmar
   └─► Template: email_template_appointment_rescheduled
```

---

**Documento creado por**: Cascade AI  
**Última actualización**: Diciembre 2024
