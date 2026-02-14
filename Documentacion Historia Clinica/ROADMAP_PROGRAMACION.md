# Roadmap de Programación - Módulo Historia Clínica

## Resumen Ejecutivo

Este roadmap define las fases de desarrollo del módulo de Historia Clínica Electrónica (HCE) para Odoo 19. El desarrollo se divide en **4 fases** con entregas incrementales.

**Tiempo estimado total:** 8-12 semanas  
**Módulo principal:** `medical_clinical_record`

---

## Fase 1: Fundamentos (Semanas 1-2)

### Objetivo
Crear la estructura base del módulo y los modelos fundamentales.

### Tareas

#### 1.1 Estructura del Módulo
- [ ] Crear módulo `medical_clinical_record`
- [ ] Definir `__manifest__.py` con dependencias
- [ ] Crear estructura de carpetas (models, views, security, data, wizard)
- [ ] Definir permisos base en `ir.model.access.csv`
- [ ] Crear grupos de seguridad (médico, enfermería, recepción, auditoría)

#### 1.2 Catálogo CIE-10
- [ ] Crear modelo `medical.cie10` (código, descripción, capítulo, activo)
- [ ] Crear vista lista y búsqueda
- [ ] Importar datos CIE-10 (archivo CSV/XML con códigos principales)
- [ ] Crear wizard de importación masiva (opcional)

#### 1.3 Tipos de Episodio
- [ ] Crear modelo `medical.episode.type`
  - Nombre
  - Código
  - Descripción
  - Secciones habilitadas (checkboxes)
  - Campos obligatorios
  - Requiere firma
  - Activo
- [ ] Crear vistas (form, list)
- [ ] Cargar datos iniciales (Consulta, Guardia, Internación, Procedimiento)

#### 1.4 Tipos de Antecedentes
- [ ] Crear modelo `medical.antecedent.type`
  - Nombre
  - Código
  - Categoría (personal, familiar, quirúrgico, hábito, gineco)
  - Activo
- [ ] Cargar datos iniciales

### Entregables Fase 1
- Módulo instalable con estructura base
- Catálogo CIE-10 funcional
- Configuración de tipos de episodio
- Grupos de seguridad definidos

---

## Fase 2: Paciente y Antecedentes (Semanas 3-4)

### Objetivo
Extender el modelo de paciente y crear el sistema de antecedentes longitudinales.

### Tareas

#### 2.1 Extensión del Paciente
- [ ] Extender `res.partner` con campos clínicos:
  - Grupo sanguíneo (selection)
  - Fecha de nacimiento (si no existe)
  - Sexo biológico
  - Contacto de emergencia (Many2one a res.partner)
  - Teléfono emergencia
- [ ] Crear vista específica para pacientes clínicos
- [ ] Agregar pestaña "Historia Clínica" en ficha de paciente

#### 2.2 Antecedentes del Paciente
- [ ] Crear modelo `medical.antecedent`
  - Paciente (Many2one)
  - Tipo de antecedente (Many2one)
  - Descripción
  - Fecha (aproximada)
  - Activo
  - Notas
  - Registrado por (Many2one res.users)
  - Fecha registro
- [ ] Crear vistas (form inline, list)
- [ ] Agregar One2many en ficha de paciente
- [ ] Filtros por tipo de antecedente

#### 2.3 Alergias
- [ ] Crear modelo `medical.allergy`
  - Paciente
  - Alérgeno (texto o Many2one a catálogo)
  - Tipo de reacción
  - Severidad (leve, moderada, grave)
  - Confirmada (boolean)
  - Activa
  - Notas
- [ ] Vista con alerta visual en ficha de paciente
- [ ] Banner de alergias en episodios

#### 2.4 Medicación Crónica
- [ ] Crear modelo `medical.chronic.medication`
  - Paciente
  - Medicamento (texto o Many2one)
  - Dosis
  - Frecuencia
  - Fecha inicio
  - Fecha fin (opcional)
  - Activo
  - Prescriptor
- [ ] Vista en ficha de paciente

### Entregables Fase 2
- Ficha de paciente con datos clínicos
- Sistema de antecedentes completo
- Gestión de alergias con alertas
- Medicación crónica del paciente

---

## Fase 3: Episodios y Eventos Clínicos (Semanas 5-8)

### Objetivo
Implementar el modelo central de episodios y los eventos clínicos básicos.

### Tareas

#### 3.1 Modelo de Episodio
- [ ] Crear modelo `medical.episode`
  - Número (secuencia)
  - Paciente (Many2one)
  - Tipo de episodio (Many2one)
  - Fecha/hora inicio
  - Fecha/hora cierre
  - Profesional responsable (Many2one res.partner)
  - Especialidad (Many2one)
  - Estado (selection con workflow)
  - Origen (turno, admisión, espontáneo)
  - Turno origen (Many2one medical.appointment)
  - Diagnóstico principal (Many2one medical.cie10)
  - Diagnósticos secundarios (Many2many)
  - Motivo de consulta
  - Notas
- [ ] Implementar workflow de estados
- [ ] Crear secuencia para numeración
- [ ] Vistas: form, list, kanban, calendar

#### 3.2 Integración con Turnos
- [ ] Agregar campo `episode_id` en `medical.appointment`
- [ ] Botón "Iniciar Atención" en turno → crea episodio
- [ ] Vincular episodio con turno automáticamente
- [ ] Mostrar episodios en ficha de paciente

#### 3.3 Evoluciones Médicas
- [ ] Crear modelo `medical.evolution`
  - Episodio (Many2one)
  - Fecha/hora
  - Autor (Many2one res.users)
  - Tipo (médica, enfermería)
  - Contenido (Html o Text)
  - Estado (borrador, confirmado, firmado)
  - Firmado por
  - Fecha firma
- [ ] Vista inline en episodio
- [ ] Botón de firma
- [ ] Bloqueo post-firma

#### 3.4 Signos Vitales
- [ ] Crear modelo `medical.vital.signs`
  - Episodio
  - Fecha/hora
  - Tensión arterial sistólica
  - Tensión arterial diastólica
  - Frecuencia cardíaca
  - Frecuencia respiratoria
  - Temperatura
  - Saturación O2
  - Peso
  - Talla
  - IMC (computado)
  - Glucemia
  - Dolor (escala 0-10)
  - Autor
- [ ] Vista inline en episodio
- [ ] Gráficos de evolución (opcional)

#### 3.5 Diagnósticos del Episodio
- [ ] Crear modelo `medical.diagnosis`
  - Episodio
  - Código CIE-10 (Many2one)
  - Tipo (principal, secundario, complicación)
  - Certeza (presuntivo, confirmado)
  - Fecha diagnóstico
  - Notas
  - Autor
- [ ] Vista inline en episodio
- [ ] Validación: solo un diagnóstico principal

#### 3.6 Indicaciones Médicas
- [ ] Crear modelo `medical.indication`
  - Episodio
  - Tipo (medicación, dieta, cuidados, estudios, otro)
  - Descripción
  - Fecha/hora
  - Vigente hasta
  - Estado (activa, suspendida, cumplida)
  - Autor
- [ ] Vista inline en episodio
- [ ] Filtro por indicaciones activas

### Entregables Fase 3
- Episodios funcionales con workflow
- Integración turno → episodio
- Evoluciones con firma
- Signos vitales
- Diagnósticos CIE-10
- Indicaciones médicas

---

## Fase 4: Órdenes Médicas y Cierre (Semanas 9-12)

### Objetivo
Implementar órdenes médicas, firma completa y permisos finales.

### Tareas

#### 4.1 Órdenes Médicas
- [ ] Crear modelo `medical.order`
  - Número (secuencia)
  - Episodio origen
  - Tipo (laboratorio, imágenes, interconsulta, procedimiento)
  - Diagnóstico presuntivo
  - Urgencia (normal, urgente, emergencia)
  - Estado (borrador, solicitada, programada, realizada, informada, anulada)
  - Profesional solicitante
  - Profesional ejecutor
  - Turno asociado (Many2one)
  - Fecha solicitud
  - Fecha realización
  - Resultado/Informe (Html)
  - Archivos adjuntos
- [ ] Crear modelo `medical.order.line`
  - Orden
  - Práctica (Many2one a nomenclador)
  - Cantidad
  - Notas
- [ ] Vistas: form, list
- [ ] Workflow de estados
- [ ] Botón "Programar Turno" (crea turno vinculado)

#### 4.2 Sistema de Firma
- [ ] Implementar firma interna completa
- [ ] Registrar usuario + timestamp
- [ ] Bloquear edición post-firma
- [ ] Crear modelo `medical.signature.log` para auditoría
- [ ] Implementar enmiendas (nuevo registro referenciando original)

#### 4.3 Permisos y Seguridad
- [ ] Definir record rules por grupo
- [ ] Médico: solo sus episodios y evoluciones
- [ ] Enfermería: solo registros de enfermería
- [ ] Recepción: crear episodios, no ver contenido clínico
- [ ] Auditoría: solo lectura
- [ ] Implementar log de accesos

#### 4.4 Reportes
- [ ] Reporte de episodio (PDF)
- [ ] Resumen de historia clínica del paciente
- [ ] Listado de órdenes pendientes
- [ ] Estadísticas por diagnóstico

#### 4.5 Vistas y UX
- [ ] Dashboard de episodios del día
- [ ] Vista de paciente con resumen clínico
- [ ] Alertas de alergias en todos los formularios
- [ ] Búsqueda rápida de pacientes

#### 4.6 Documentación
- [ ] README.md del módulo
- [ ] Documentación de uso
- [ ] Guía de configuración inicial

### Entregables Fase 4
- Órdenes médicas completas
- Sistema de firma funcional
- Permisos por rol implementados
- Reportes básicos
- Módulo listo para producción

---

## Dependencias entre Módulos

```
medical_clinical_record
    ├── depends: base, mail, portal
    ├── depends: extranet_patient (paciente)
    ├── depends: extranet_doctor (profesional)
    ├── depends: medical_turnos (turnos)
    └── depends: my_center (consultorios, especialidades)
```

---

## Checklist Pre-Desarrollo

- [ ] Validar documentación funcional con usuarios clave
- [ ] Definir nomenclador de prácticas a usar
- [ ] Obtener archivo CIE-10 para importación
- [ ] Definir plantillas de evolución por especialidad
- [ ] Confirmar flujo de trabajo con médicos y enfermería

---

## Notas Técnicas

### Convenciones de Código
- Prefijo de modelos: `medical.`
- Nombres en inglés, labels en español
- Usar `mail.thread` para trazabilidad
- Campos computados para datos derivados
- Constraints para validaciones de negocio

### Testing
- Tests unitarios para workflows
- Tests de permisos por rol
- Tests de integración con turnos

### Performance
- Índices en campos de búsqueda frecuente
- Paginación en listas largas
- Lazy loading de contenido clínico

---

## Próximos Pasos

1. **Revisar este roadmap** con el equipo
2. **Validar prioridades** con usuarios finales
3. **Comenzar Fase 1** con estructura del módulo
4. **Reuniones semanales** de seguimiento

---

*Documento vivo - Actualizar según avance del proyecto*
