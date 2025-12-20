# Turnos Médicos - Sistema Completo de Gestión

**Versión**: 19.0.2.0.0  
**Odoo**: 19.0  
**Tipo**: Aplicación

---

## 📋 Descripción

Sistema completo de gestión de turnos médicos para instituciones de salud. Incluye gestión de agendas, bloqueos, turnos médicos, confirmaciones, recordatorios y reserva web pública.

---

## ✨ Características Principales

### 1. **Gestión de Agendas Médicas**
- Configuración de horarios de atención por médico
- Selección múltiple de días mediante checkboxes
- Franjas horarias flexibles (hora desde/hasta)
- Duración de turnos configurable
- Vigencia con fecha desde/hasta
- Vistas: Lista (predeterminada), Calendario, Formulario

### 2. **Bloqueos de Agenda**
- Vacaciones, licencias, congresos, personal
- Bloqueos de día completo o parcial
- Estados: borrador, confirmado, cancelado
- Validación de turnos existentes antes de confirmar

### 3. **Turnos Médicos**
- Estados completos: draft, reserved, confirmed, done, no_show, canceled
- Confirmación y recordatorios automáticos
- Reserva web pública en `/turnos/agendas`
- Portal de pacientes en `/my/turnos`
- Integración con obras sociales
- Vistas: Lista, Formulario, Calendario, Kanban

### 4. **Generación Masiva de Turnos**
- Wizard independiente para crear múltiples turnos
- Selección de médico, días, horarios y duración
- Estimación automática de turnos a crear
- Evita duplicados
- Reporte detallado (creados, omitidos, errores)

---

## 📦 Modelos

### `medical.agenda`
Agendas médicas - Franjas horarias de atención

**Campos principales:**
- `doctor_id`: Médico (Many2one res.partner)
- `monday`, `tuesday`, ..., `sunday`: Días de atención (Boolean)
- `time_from`, `time_to`: Rango horario (Float)
- `slot_duration`: Duración de turno en minutos (Integer)
- `location_id`: Consultorio (Many2one medical.office)
- `date_from`: Válido desde (Date, requerido)
- `date_to`: Válido hasta (Date, opcional)
- `days_display`: Días seleccionados (Char, computado)

**Validaciones:**
- Al menos un día debe estar seleccionado
- Hora hasta > Hora desde
- Duración de turno > 0
- Fecha desde es obligatoria

### `medical.agenda.block`
Bloqueos de agenda - Vacaciones, licencias, etc.

**Campos principales:**
- `name`: Motivo (Char)
- `doctor_id`: Médico (Many2one res.partner)
- `date_from`, `date_to`: Período (Date)
- `all_day`: Todo el día (Boolean)
- `time_from`, `time_to`: Horario parcial (Float)
- `block_type`: Tipo (Selection)
- `state`: Estado (Selection)

### `medical.appointment`
Turnos médicos con pacientes

**Campos principales:**
- `name`: Número de turno (Char)
- `doctor_id`: Médico (Many2one res.partner)
- `patient_id`: Paciente (Many2one res.partner)
- `appointment_date`: Fecha (Date)
- `appointment_time`: Hora (Float)
- `duration`: Duración en minutos (Integer)
- `appointment_datetime`: Fecha y hora combinada (Datetime, computado)
- `specialty_id`: Especialidad (Many2one medical.specialty)
- `prestadora_id`: Obra social (Many2one medical.prestadora)
- `location_id`: Consultorio (Many2one medical.office)
- `state`: Estado (Selection)

**Estados:**
- `draft`: Borrador
- `reserved`: Reservado
- `confirmed`: Confirmado
- `done`: Finalizado
- `no_show`: No asistió
- `canceled`: Cancelado

### `medical.agenda.generate.wizard`
Wizard para generación masiva de turnos

**Campos principales:**
- `doctor_id`: Médico (Many2one res.partner)
- `location_id`: Consultorio (Many2one medical.office)
- `monday`, `tuesday`, ..., `sunday`: Días (Boolean)
- `time_from`, `time_to`: Rango horario (Float)
- `slot_duration`: Duración de turno (Integer)
- `date_from`, `date_to`: Período (Date)
- `estimated_slots`: Turnos estimados (Integer, computado)

---

## 🔧 Instalación

### Dependencias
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

### Pasos
1. Copiar el módulo a `/custom_addons/`
2. Actualizar lista de aplicaciones
3. Instalar "Turnos Médicos"

---

## 📖 Uso

### Crear Agenda Médica

1. **Turnos Médicos → Agendas → Agendas Médicas → Nuevo**
2. Completar:
   - Médico
   - Días de atención (checkboxes)
   - Horario (desde - hasta)
   - Duración de turno
   - Válido desde (obligatorio)
3. Guardar

### Generar Turnos Masivos

1. **Turnos Médicos → Turnos → Todos los Turnos**
2. Clic en **"Generar Turnos Masivos"**
3. Completar wizard:
   - Médico y consultorio
   - Días de atención
   - Horario y duración
   - Período de generación
4. Verificar estimación
5. Clic en **"Generar Turnos"**

### Crear Bloqueo de Agenda

1. **Turnos Médicos → Agendas → Bloqueos → Nuevo**
2. Completar:
   - Motivo
   - Médico
   - Fechas
   - Todo el día o parcial
   - Tipo de bloqueo
3. Guardar (estado: borrador)
4. Confirmar cuando esté listo

---

## 🎯 Casos de Uso

### Caso 1: Médico con Horario Regular
**Escenario**: Dr. Pérez atiende Lunes, Miércoles y Viernes de 9 a 18hs, turnos de 30 minutos.

**Solución**:
1. Crear agenda con días seleccionados
2. Usar wizard para generar turnos del mes
3. Resultado: ~72 turnos disponibles

### Caso 2: Vacaciones
**Escenario**: Dra. García de vacaciones del 1 al 15 de enero.

**Solución**:
1. Crear bloqueo tipo "Vacaciones"
2. Período: 1/1 - 15/1
3. Todo el día: Sí
4. Sistema valida turnos existentes
5. Confirmar bloqueo

### Caso 3: Paciente con Terapia Recurrente
**Escenario**: Paciente necesita terapia todos los martes a las 10:00 por 3 meses.

**Solución**:
1. Usar wizard de generación masiva
2. Seleccionar solo martes
3. Horario: 10:00 - 10:30
4. Período: 3 meses
5. Asignar paciente a los turnos generados

### Caso 4: Reserva Web por Paciente
**Escenario**: Paciente quiere reservar turno con cardiólogo desde su casa.

**Solución**:
1. Paciente ingresa a `/turnos/agendas`
2. Selecciona "Cardiología"
3. Elige médico de su preferencia
4. Selecciona fecha y horario disponible
5. Confirma reserva
6. Recibe email de confirmación
7. Puede ver/cancelar en `/my/turnos`

---

## 🔄 Flujo de Trabajo

### Flujo de Turno Completo

```
1. CREACIÓN
   ├─► Backend: Admin crea turno (draft)
   ├─► Web: Paciente reserva en /turnos/agendas (reserved)
   └─► Portal: Paciente ve en /my/turnos

2. CONFIRMACIÓN
   ├─► Email automático con link de confirmación
   ├─► Paciente confirma (confirmed)
   └─► Recordatorio X días antes

3. ATENCIÓN
   ├─► Recepción: Paciente llega (waiting)
   ├─► Médico: Paciente en atención (in_attention)
   └─► Finalización (done)

4. ESTADOS FINALES
   ├─► done: Consulta finalizada
   ├─► no_show: Paciente no asistió
   └─► canceled: Turno cancelado (desde backend o portal)
```

---

## 🎨 Vistas

### Agendas
- **Lista** (predeterminada): Listado de todas las agendas
- **Calendario**: Vista mensual con agendas por médico
- **Formulario**: Edición detallada

### Turnos
- **Lista**: Listado de turnos con filtros
- **Calendario**: Vista semanal/mensual de turnos
- **Kanban**: Tarjetas agrupadas por estado
- **Formulario**: Detalle completo del turno

### Bloqueos
- **Lista**: Listado de bloqueos
- **Formulario**: Detalle del bloqueo

---

## 🔐 Seguridad

### Permisos
- `access_medical_agenda_user`: Usuarios pueden ver/editar agendas
- `access_medical_agenda_admin`: Administradores acceso completo
- `access_medical_agenda_block_user`: Usuarios pueden gestionar bloqueos
- `access_medical_appointment_user`: Usuarios pueden gestionar turnos
- `access_medical_appointment_portal`: Portal puede ver turnos (solo lectura)

---

## 🌐 Portal Web de Reserva de Turnos

### Acceso Público
**URL**: `/turnos/agendas`

Sistema de reserva online para pacientes con flujo de 5 pasos:

1. **Seleccionar Especialidad** - 55 especialidades médicas disponibles
2. **Seleccionar Médico** - Filtrado por especialidad
3. **Seleccionar Fecha** - Calendario con validación
4. **Ver Turnos Disponibles** - Horarios en tiempo real
5. **Confirmar Reserva** - Email automático de confirmación

### Portal del Paciente
**URL**: `/my/turnos`

Funcionalidades para pacientes autenticados:
- Ver todos sus turnos programados
- Detalle completo de cada turno
- Cancelar turnos reservados o confirmados
- Recibir notificaciones por email

### APIs JSON Disponibles
- `/appointment/search` - Buscar turnos disponibles
- `/appointment/doctors` - Médicos por especialidad
- `/appointment/reserve` - Reservar turno (requiere autenticación)

### Módulo Requerido
Para habilitar la reserva web, instalar el módulo complementario:
- **medical_appointment_portal** (versión 19.0.1.1.0+)

---

## 🚀 Mejoras Recientes (v2.0.0)

### Arquitectura
- ✅ Unificación de módulos (eliminado `medical_turnos_core`)
- ✅ Arquitectura simplificada
- ✅ Sin dependencias circulares

### Agendas
- ✅ Días de semana con checkboxes (antes: selección única)
- ✅ Campo "Válido desde" obligatorio
- ✅ Vista lista como predeterminada
- ✅ Botón crear en vista calendario

### Wizard de Generación
- ✅ Movido de agendas a turnos
- ✅ Funciona independientemente (sin requerir agenda)
- ✅ Estimación automática de turnos
- ✅ Reporte detallado de resultados
- ✅ Opciones para omitir fines de semana y feriados

### Turnos
- ✅ Vista calendario mejorada
- ✅ Vista kanban con template actualizado para Odoo 19
- ✅ Método `create` compatible con API de Odoo 19

### Portal Web (medical_appointment_portal)
- ✅ Reserva pública en `/turnos/agendas`
- ✅ Portal de pacientes en `/my/turnos`
- ✅ Búsqueda por especialidad y médico
- ✅ Confirmación automática por email
- ✅ Cancelación desde portal
- ✅ Integración con 55 especialidades médicas

---

## 📝 Notas Técnicas

### Odoo 19 Compatibility
- Método `create` usa `@api.model_create_multi`
- Template kanban usa `t-name="card"` (no `kanban-box`)
- Campo `appointment_datetime` es editable para calendario

### Cálculo de Slots Disponibles
Los slots se calculan dinámicamente basándose en:
1. Agenda del médico para el día específico
2. Bloqueos de agenda confirmados
3. Turnos existentes activos

### Generación Masiva
El wizard genera turnos individuales en estado `draft` para cada slot horario en los días seleccionados, evitando duplicados.

---

## 🐛 Troubleshooting

### Los turnos no aparecen en el calendario
**Solución**: Verificar que `appointment_datetime` esté calculado. Regenerar turnos si es necesario.

### Error al generar turnos masivos
**Solución**: Verificar que todos los campos requeridos estén completos y que las validaciones pasen.

### Agenda no aparece en calendario
**Solución**: Verificar que el campo "Válido desde" esté completado (es obligatorio).

---

## 📞 Soporte

Para reportar bugs o solicitar funcionalidades, contactar al equipo de desarrollo.

---

## 📄 Licencia

LGPL-3

---

**Desarrollado por**: Tu Empresa  
**Última actualización**: Diciembre 2024  
**Versión**: 2.0.0 (Arquitectura Unificada + Portal Web)

---

## 🔗 Enlaces Rápidos

- **Reservar Turno (Público)**: `/turnos/agendas`
- **Mis Turnos (Portal)**: `/my/turnos`
- **Backend Turnos**: Turnos Médicos → Turnos → Todos los Turnos
- **Backend Agendas**: Turnos Médicos → Agendas → Agendas Médicas
- **Generar Turnos Masivos**: Turnos Médicos → Turnos → Generar Turnos Masivos
