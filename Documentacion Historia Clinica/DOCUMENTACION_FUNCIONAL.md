# Módulo de Historia Clínica – Documentación Funcional

## 1. Objetivo General

Diseñar e implementar un módulo de **Historia Clínica Electrónica (HCE)** en Odoo que permita registrar, gestionar y auditar todo el proceso asistencial de una clínica, de forma escalable, trazable y preparada para integraciones futuras (facturación, equipos médicos, interoperabilidad).

El módulo debe servir como **núcleo clínico único**, adaptable a distintos tipos de atención sin duplicar historias ni romper la continuidad del paciente.

---

## 2. Principios de Diseño

### 2.1 Todo es un Episodio
La historia clínica se organiza en **Episodios de Atención**. Un paciente puede tener múltiples episodios a lo largo del tiempo.

### 2.2 Separación Agenda vs Acto Clínico
- **Turno** = intención / agenda (puede no concretarse)
- **Episodio** = acto asistencial real (siempre ocurrió)

### 2.3 Separación Clínica vs Administrativa
- Primero se registra lo clínico
- La facturación se apoya sobre lo clínico, no al revés

### 2.4 Datos Longitudinales vs Episódicos
- **Longitudinales**: Antecedentes, alergias, medicación crónica → pertenecen al paciente
- **Episódicos**: Evoluciones, indicaciones, diagnósticos del episodio → pertenecen al episodio

### 2.5 Trazabilidad y Auditoría
Todo registro debe tener:
- Autor (usuario que registra)
- Fecha/hora de creación
- Estado
- Posibilidad de firma
- Historial de cambios

### 2.6 Escalabilidad por Capas
El diseño debe permitir sumar módulos futuros sin reescribir la base.

---

## 3. Entidades Principales

### 3.1 Paciente (`res.partner` extendido)

Entidad **longitudinal** que representa al paciente a lo largo de toda su vida.

**Datos personales:**
- Nombre completo
- DNI / Documento
- Fecha de nacimiento
- Sexo biológico / Género
- Dirección, teléfono, email
- Contacto de emergencia

**Datos de cobertura:**
- Obra social / Prepaga principal
- Número de afiliado
- Plan
- Coberturas secundarias

**Datos clínicos longitudinales:**
- Grupo sanguíneo
- Alergias conocidas
- Enfermedades crónicas
- Medicación crónica actual

**Relaciones:**
- Múltiples episodios
- Múltiples turnos
- Antecedentes

---

### 3.2 Antecedentes del Paciente

Registros **longitudinales** que no pertenecen a un episodio específico.

**Tipos de antecedentes:**

| Tipo | Descripción | Ejemplo |
|------|-------------|---------|
| Personales patológicos | Enfermedades previas | Diabetes, HTA, asma |
| Quirúrgicos | Cirugías previas | Apendicectomía 2015 |
| Familiares | Enfermedades en familia | Padre con IAM |
| Gineco-obstétricos | Solo mujeres | G2P1A1, FUM |
| Hábitos | Consumos | Tabaco 10 cig/día |
| Alergias | Reacciones adversas | Penicilina - anafilaxia |
| Vacunas | Inmunizaciones | COVID-19, Antigripal |

**Atributos:**
- Paciente
- Tipo de antecedente
- Descripción
- Fecha (aproximada o exacta)
- Activo (sí/no)
- Notas adicionales

---

### 3.3 Episodio de Atención

Entidad **central** del sistema. Representa un proceso asistencial concreto.

**Atributos principales:**
- Paciente
- Tipo de episodio
- Fecha/hora de inicio
- Fecha/hora de cierre
- Profesional responsable
- Servicio / Especialidad
- Estado
- Origen (turno, admisión, demanda espontánea)
- Diagnóstico principal (CIE-10)
- Diagnósticos secundarios

**Estados del episodio:**

```
[Borrador] → [En Curso] → [Esperando Firma] → [Firmado] → [Cerrado]
                ↓
            [Anulado]
```

| Estado | Descripción | Editable |
|--------|-------------|----------|
| Borrador | Recién creado, sin contenido | ✅ |
| En Curso | Atención en progreso | ✅ |
| Esperando Firma | Contenido completo, pendiente firma | ❌ (solo firma) |
| Firmado | Firmado por profesional | ❌ |
| Cerrado | Proceso administrativo completo | ❌ |
| Anulado | Episodio cancelado | ❌ |

---

### 3.4 Tipo de Episodio

Define el **comportamiento** y **estructura** del episodio.

**Tipos contemplados:**

| Tipo | Descripción | Duración típica |
|------|-------------|-----------------|
| Consulta ambulatoria | Consulta médica programada | Minutos |
| Guardia / Urgencia | Atención de emergencia | Horas |
| Internación | Hospitalización | Días |
| Procedimiento | Estudio o práctica puntual | Minutos/Horas |
| Cirugía | Intervención quirúrgica | Horas |

**El tipo de episodio determina:**
- Secciones/pestañas visibles
- Campos obligatorios
- Workflow de estados
- Permisos por rol
- Reglas de firma
- Plantilla de documentación

---

### 3.5 Profesional de Salud (`res.partner` extendido)

**Atributos específicos:**
- Matrícula nacional
- Matrícula provincial
- Especialidades habilitadas
- Firma digitalizada (imagen)
- Certificado de firma digital (futuro)

---

## 4. Eventos Clínicos

Los eventos clínicos son **registros** que ocurren dentro de un episodio.

### 4.1 Tipos de Eventos

| Evento | Descripción | Autor típico |
|--------|-------------|--------------|
| Evolución médica | Nota de evolución del médico | Médico |
| Evolución enfermería | Registro de enfermería | Enfermero |
| Diagnóstico | Diagnóstico con código CIE-10 | Médico |
| Signos vitales | TA, FC, FR, Temp, SatO2 | Enfermero |
| Indicación médica | Medicación, dieta, cuidados | Médico |
| Administración medicación | Registro de dosis dada | Enfermero |
| Orden médica | Solicitud de estudio/práctica | Médico |
| Resultado/Informe | Resultado de estudio | Médico informante |
| Procedimiento | Registro de práctica realizada | Médico/Técnico |
| Consentimiento | Consentimiento informado firmado | Paciente |
| Nota de ingreso | Anamnesis y examen físico inicial | Médico |
| Epicrisis | Resumen de alta | Médico |

### 4.2 Atributos Comunes de Eventos

Todos los eventos comparten:
- Episodio asociado
- Fecha/hora de registro
- Autor (usuario)
- Estado (borrador, confirmado, firmado, anulado)
- Firma (si aplica)
- Contenido/Descripción

---

## 5. Órdenes Médicas

Las órdenes médicas son eventos clínicos formales que solicitan estudios o prácticas.

### 5.1 Tipos de Órdenes

- Laboratorio
- Imágenes (Rx, Eco, TC, RM)
- Interconsulta
- Procedimiento
- Medicación (receta)

### 5.2 Estados de la Orden

```
[Borrador] → [Solicitada] → [Programada] → [Realizada] → [Informada]
                  ↓              ↓              ↓
              [Anulada]      [Anulada]      [Anulada]
```

### 5.3 Atributos de la Orden

- Episodio origen
- Tipo de orden
- Prácticas solicitadas (nomenclador)
- Diagnóstico presuntivo
- Urgencia (normal, urgente, emergencia)
- Profesional solicitante
- Profesional ejecutor (si aplica)
- Turno asociado (si aplica)
- Resultado/Informe
- Archivos adjuntos

---

## 6. Turnos y su Impacto Clínico

### 6.1 Concepto

Un **turno** no es una historia clínica, pero puede **generar o vincularse** a eventos clínicos.

### 6.2 Escenarios Contemplados

| Escenario | Turno | Episodio |
|-----------|-------|----------|
| Consulta médica | Turno de consulta | Se crea episodio tipo Consulta al atender |
| Paciente no asiste | Turno marcado "No Show" | No se genera episodio |
| Estudio con orden previa | Turno vinculado a orden | Resultado se registra en episodio original |
| Estudio sin orden (demanda) | Turno de estudio | Se crea episodio tipo Procedimiento |
| Prácticas seriadas | Múltiples turnos | Un único episodio, múltiples registros |

### 6.3 Relación Turno ↔ Episodio

```
Turno (medical.appointment)
    ├── episode_id → Episodio generado (opcional)
    └── order_id → Orden médica asociada (opcional)

Episodio (medical.episode)
    ├── appointment_ids → Turnos asociados
    └── origin_type → 'appointment', 'admission', 'spontaneous'
```

---

## 7. Internación

La internación se modela como un **Episodio tipo Internación**.

### 7.1 Componentes

- **Nota de ingreso**: Anamnesis, examen físico, diagnóstico presuntivo
- **Evoluciones médicas**: Diarias o por evento
- **Indicaciones médicas**: Medicación, dieta, cuidados, estudios
- **Registros de enfermería**: Signos vitales, administración, cuidados
- **Órdenes y resultados**: Laboratorio, imágenes, interconsultas
- **Epicrisis / Alta**: Resumen de internación

### 7.2 Ubicación del Paciente

- Cama asignada
- Servicio / Sector
- Historial de movimientos (traslados)

---

## 8. Diagnósticos y Codificación

### 8.1 Estándar CIE-10

Todos los diagnósticos deben usar codificación **CIE-10** (o CIE-11 en el futuro).

**Modelo de diagnóstico:**
- Código CIE-10
- Descripción
- Tipo (principal, secundario, complicación)
- Certeza (presuntivo, confirmado)
- Fecha de diagnóstico
- Episodio asociado

### 8.2 Importancia

- Estadísticas epidemiológicas
- Facturación a obras sociales
- Interoperabilidad con otros sistemas
- Reportes legales

---

## 9. Firma y Bloqueo

### 9.1 Niveles de Firma

1. **Firma interna**: Usuario + permisos + timestamp
2. **Firma digital**: Certificado digital (futura implementación)

### 9.2 Comportamiento al Firmar

- El registro queda **bloqueado**
- No se puede editar, solo **enmendar**
- La enmienda es un nuevo registro que referencia al original
- Se registra quién firmó y cuándo

---

## 10. Seguridad y Permisos

### 10.1 Roles Contemplados

| Rol | Permisos |
|-----|----------|
| Recepción | Crear episodios, ver datos básicos, NO editar clínica |
| Médico | Registrar y firmar contenido médico propio |
| Enfermería | Registrar actos de enfermería |
| Técnico | Registrar procedimientos técnicos |
| Administración | Acceso a facturación, NO a contenido clínico |
| Auditoría médica | Solo lectura + reportes |
| Administrador | Acceso total |

### 10.2 Reglas de Acceso

- Un médico solo puede firmar sus propios registros
- Los registros firmados no pueden modificarse
- El contenido clínico solo es visible para roles clínicos
- Auditoría completa de accesos (quién vio qué)

---

## 11. Integraciones Futuras

El diseño contempla integración con:

| Sistema | Propósito |
|---------|-----------|
| RIS/PACS | Órdenes de imágenes y visualización |
| LIS | Órdenes de laboratorio y resultados |
| Firma digital | Certificados y validación legal |
| Portal paciente | Acceso a su historia |
| Facturación | Prestaciones realizadas |
| Nomencladores | Prácticas y medicamentos |

**Cada orden/evento debe poder almacenar:**
- Referencia externa (ID del sistema destino)
- Estado de integración (pendiente, enviado, recibido, error)
- Mensajes de error

---

## 12. Alcance de la Primera Implementación

### ✅ Incluye (Fase 1)

- Modelo de Paciente extendido
- Antecedentes del paciente
- Episodio de atención
- Tipos de episodio configurables
- Eventos clínicos básicos (evolución, signos vitales, indicaciones)
- Diagnósticos con CIE-10
- Órdenes médicas básicas
- Integración con turnos existentes
- Firma interna
- Permisos por rol

### ❌ Excluye (Fases futuras)

- Facturación automática
- Integración con equipos (RIS/PACS/LIS)
- Portal paciente
- Firma digital con certificado
- Receta electrónica
- Módulo de internación completo

---

## 13. Modelos Odoo Propuestos

```
medical.episode              # Episodio de atención
medical.episode.type         # Tipo de episodio (configuración)
medical.clinical.event       # Evento clínico base (abstracto)
medical.evolution            # Evolución médica
medical.vital.signs          # Signos vitales
medical.diagnosis            # Diagnóstico
medical.indication           # Indicación médica
medical.order                # Orden médica
medical.order.line           # Líneas de la orden (prácticas)
medical.antecedent           # Antecedentes del paciente
medical.antecedent.type      # Tipos de antecedentes
medical.allergy              # Alergias
medical.chronic.medication   # Medicación crónica
medical.cie10                # Catálogo CIE-10
```

---

*Este documento sirve como base funcional para desarrollo, validación con profesionales de la salud y planificación de fases futuras.*
