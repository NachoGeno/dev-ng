# Manual de Usuario — Historia Clínica Electrónica (HCE)

**Módulo:** `medical_clinical_record`  
**Versión:** 19.0.3.0.0  
**Autor:** Grupo Orange SRL

---

## Índice

1. [Acceso al módulo](#1-acceso-al-módulo)
2. [Estructura del menú](#2-estructura-del-menú)
3. [Roles y permisos](#3-roles-y-permisos)
4. [Ficha del Paciente — Pestaña Historia Clínica](#4-ficha-del-paciente--pestaña-historia-clínica)
   - 4.1 Datos clínicos
   - 4.2 Alergias
   - 4.3 Antecedentes
   - 4.4 Medicación crónica
5. [Episodios de Atención](#5-episodios-de-atención)
   - 5.1 Crear un episodio
   - 5.2 Workflow de estados
   - 5.3 Evoluciones médicas
   - 5.4 Signos vitales
   - 5.5 Diagnósticos
   - 5.6 Indicaciones médicas
6. [Configuración](#6-configuración)
   - 6.1 Catálogo CIE-10
   - 6.2 Tipos de episodio
   - 6.3 Tipos de antecedentes

---

## 1. Acceso al módulo

Desde la pantalla principal de Odoo, haga clic en el ícono **"Historia Clínica"** en el menú de aplicaciones.

El módulo es visible para todos los usuarios internos del sistema.

---

## 2. Estructura del menú

```
Historia Clínica
├── Episodios                    → Lista de episodios de atención
└── Configuración
    ├── Catálogo CIE-10          → Códigos de diagnóstico
    ├── Tipos de Episodio        → Consulta, Guardia, Internación, etc.
    └── Tipos de Antecedentes    → Personal, Quirúrgico, Familiar, etc.
```

---

## 3. Roles y permisos

El módulo define 5 grupos de seguridad con permisos diferenciados:

| Grupo | Lectura | Crear/Editar | Eliminar | Descripción |
|-------|---------|-------------|----------|-------------|
| **Todos los usuarios internos** | ✅ | ❌ | ❌ | Pueden ver datos clínicos |
| **HCE / Recepción** | ✅ | ❌ | ❌ | Datos básicos del paciente |
| **HCE / Enfermería** | ✅ | ✅ Signos vitales | ❌ | Registra signos vitales y actos de enfermería |
| **HCE / Médico** | ✅ | ✅ Todo clínico | ❌ | Crea episodios, evoluciones, diagnósticos, indicaciones |
| **HCE / Administrador Clínico** | ✅ | ✅ | ✅ | Acceso total, configuración del módulo |

### Asignar un grupo a un usuario

1. Ir a **Ajustes → Usuarios y Compañías → Usuarios**
2. Seleccionar el usuario
3. En la pestaña de permisos, buscar los grupos "HCE / ..." y asignar el correspondiente

---

## 4. Ficha del Paciente — Pestaña Historia Clínica

La pestaña **"Historia Clínica"** aparece automáticamente en la ficha de cualquier contacto marcado como paciente (`is_patient = True`).

Para acceder: **ExtraNet → Pacientes** → seleccionar un paciente → pestaña **"Historia Clínica"**.

### 4.1 Datos clínicos

| Campo | Descripción |
|-------|-------------|
| **Sexo Biológico** | Masculino / Femenino / Otro |
| **Género Autopercibido** | Texto libre |
| **Edad** | Calculada automáticamente desde la fecha de nacimiento |

### 4.2 Alergias

Sección de lista editable inline. Cada alergia tiene:

| Campo | Descripción |
|-------|-------------|
| **Alérgeno** | Nombre de la sustancia (obligatorio) |
| **Tipo de Reacción** | Cutánea, Respiratoria, Gastrointestinal, Cardiovascular, Anafilaxia, Otra |
| **Severidad** | Leve / Moderada / Grave (obligatorio) |
| **Confirmada** | Checkbox — indica si la alergia fue confirmada por estudios |
| **Activa** | Checkbox — desmarcar para archivar sin eliminar |
| **Notas** | Observaciones adicionales |

**Para agregar una alergia:** Haga clic en "Agregar línea" dentro de la sección Alergias y complete los campos directamente en la tabla.

### 4.3 Antecedentes

Sección de lista editable inline. Cada antecedente tiene:

| Campo | Descripción |
|-------|-------------|
| **Tipo** | Seleccionar del catálogo (Personal Patológico, Quirúrgico, Familiar, Gineco-obstétrico, Hábito, Alergia, Vacuna) |
| **Descripción** | Detalle del antecedente (obligatorio) |
| **Fecha** | Fecha aproximada del antecedente |
| **Activo** | Checkbox |
| **Notas** | Observaciones adicionales |

### 4.4 Medicación crónica

Sección de lista editable inline. Cada medicación tiene:

| Campo | Descripción |
|-------|-------------|
| **Medicamento** | Nombre del fármaco (obligatorio) |
| **Dosis** | Ej: "500mg" |
| **Frecuencia** | Ej: "Cada 8 horas" |
| **Fecha Inicio** | Cuándo comenzó la medicación |
| **Fecha Fin** | Cuándo terminó (vacío = vigente) |
| **Prescriptor** | Nombre del médico que la indicó |
| **Activo** | Checkbox |

---

## 5. Episodios de Atención

Un **episodio** representa un encuentro clínico entre un paciente y un profesional de salud. Es el contenedor principal de toda la información clínica generada durante una atención.

### 5.1 Crear un episodio

1. Ir a **Historia Clínica → Episodios**
2. Clic en **"Nuevo"**
3. Completar los campos obligatorios:

| Campo | Descripción |
|-------|-------------|
| **Paciente** | Seleccionar paciente |
| **Tipo de Episodio** | Consulta Ambulatoria, Guardia, Internación, Procedimiento, Cirugía |
| **Profesional Responsable** | Médico a cargo |
| **Especialidad** | Se autocompleta desde el médico seleccionado |
| **Fecha/Hora Inicio** | Se autocompleta con la fecha/hora actual |
| **Origen** | Turno / Admisión / Demanda Espontánea |
| **Motivo de Consulta** | Texto libre describiendo el motivo |

4. Clic en **"Guardar"**

> **Nota:** El número de episodio (EP-000001) se genera automáticamente.

### 5.2 Workflow de estados

El episodio sigue un flujo de trabajo con los siguientes estados:

```
Borrador → En Curso → Esperando Firma → Firmado → Cerrado
                                                      ↑
                                              (cualquier estado)
                                                      ↓
                                                   Anulado → Borrador
```

| Acción | Botón | Estado anterior | Estado nuevo |
|--------|-------|----------------|--------------|
| Iniciar atención | **"Iniciar Atención"** | Borrador | En Curso |
| Enviar a firma | **"Enviar a Firma"** | En Curso | Esperando Firma |
| Firmar | **"Firmar"** | Esperando Firma | Firmado |
| Cerrar | **"Cerrar Episodio"** | Firmado | Cerrado |
| Anular | **"Anular"** | Cualquiera (excepto Cerrado) | Anulado |
| Reabrir | **"Volver a Borrador"** | Anulado | Borrador |

**Importante:**
- Un episodio **cerrado no puede anularse**.
- La **firma** registra automáticamente quién firmó y cuándo.
- El **cierre** registra automáticamente la fecha/hora de cierre.

### 5.3 Evoluciones médicas

Las evoluciones son registros narrativos de la atención. Se encuentran en la pestaña **"Evoluciones"** del episodio.

> Esta pestaña solo aparece si el tipo de episodio tiene habilitada la sección "Evoluciones".

**Para crear una evolución:**
1. Dentro del episodio, ir a la pestaña **"Evoluciones"**
2. Clic en una línea de la lista → se abre el formulario de evolución
3. Completar:

| Campo | Descripción |
|-------|-------------|
| **Tipo** | Médica / Enfermería |
| **Contenido** | Editor de texto enriquecido para escribir la evolución |
| **Fecha/Hora** | Se autocompleta |
| **Autor** | Se autocompleta con el usuario actual |

4. Workflow de la evolución: **Borrador → Confirmar → Firmar**
5. Una evolución **firmada no puede anularse**.

### 5.4 Signos vitales

Se registran en la pestaña **"Signos Vitales"** del episodio, directamente en una tabla editable.

| Campo | Unidad | Descripción |
|-------|--------|-------------|
| **TA Sistólica** | mmHg | Presión arterial sistólica |
| **TA Diastólica** | mmHg | Presión arterial diastólica |
| **Frec. Cardíaca** | lpm | Latidos por minuto |
| **Frec. Respiratoria** | rpm | Respiraciones por minuto |
| **Temperatura** | °C | Temperatura corporal |
| **Saturación O2** | % | Oximetría de pulso |
| **Peso** | kg | Peso del paciente |
| **Talla** | cm | Altura del paciente |
| **IMC** | — | Calculado automáticamente (Peso / Talla²) |
| **Glucemia** | mg/dl | Nivel de glucosa en sangre |
| **Dolor** | 0-10 | Escala visual analógica |

**Para registrar signos vitales:** Clic en "Agregar línea" y complete directamente en la tabla.

> El personal de **Enfermería** puede registrar signos vitales sin necesidad de ser médico.

### 5.5 Diagnósticos

Se registran en la pestaña **"Diagnósticos"** del episodio.

| Campo | Descripción |
|-------|-------------|
| **Código CIE-10** | Seleccionar del catálogo (se puede buscar por código o descripción) |
| **Tipo** | Principal / Secundario / Complicación |
| **Certeza** | Presuntivo / Confirmado |
| **Fecha** | Fecha del diagnóstico |
| **Notas** | Observaciones |

**Regla:** Solo puede haber **un diagnóstico principal** por episodio. Si intenta agregar un segundo diagnóstico principal, el sistema mostrará un error.

### 5.6 Indicaciones médicas

Se registran en la pestaña **"Indicaciones"** del episodio.

| Campo | Descripción |
|-------|-------------|
| **Tipo** | Medicación / Dieta / Cuidados / Estudios / Otro |
| **Descripción** | Detalle de la indicación (obligatorio) |
| **Fecha/Hora** | Cuándo se indica |
| **Vigente Hasta** | Hasta cuándo es válida la indicación |
| **Estado** | Activa / Suspendida / Cumplida |

---

## 6. Configuración

Acceder desde **Historia Clínica → Configuración**.

### 6.1 Catálogo CIE-10

Catálogo de códigos de diagnóstico según la Clasificación Internacional de Enfermedades, 10ª revisión.

- El sistema viene con **30 códigos frecuentes** precargados.
- Se pueden agregar más códigos según necesidad.
- Cada código tiene: **Código**, **Descripción**, **Capítulo** y **Categoría**.
- Los códigos se pueden desactivar sin eliminarlos.

### 6.2 Tipos de episodio

Definen qué secciones están habilitadas para cada tipo de atención.

| Tipo | Evoluciones | Signos Vitales | Diagnósticos | Indicaciones | Enfermería | Firma |
|------|:-----------:|:--------------:|:------------:|:------------:|:----------:|:-----:|
| Consulta Ambulatoria | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| Guardia / Urgencia | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Internación | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Procedimiento | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ |
| Cirugía | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

Se pueden crear nuevos tipos o modificar los existentes.

### 6.3 Tipos de antecedentes

Categorías para clasificar los antecedentes del paciente:

| Código | Nombre | Categoría |
|--------|--------|-----------|
| PERS | Personales Patológicos | Personal Patológico |
| QUIR | Quirúrgicos | Quirúrgico |
| FAM | Familiares | Familiar |
| GINE | Gineco-obstétricos | Gineco-obstétrico |
| HAB | Hábitos | Hábito |
| ALER | Alergias | Alergia |
| VAC | Vacunas | Vacuna |

Se pueden agregar nuevos tipos según necesidad.

---

## Flujo de trabajo típico

### Consulta ambulatoria

1. **Recepción** confirma el turno del paciente
2. **Enfermería** registra signos vitales (peso, talla, TA, FC, temperatura)
3. **Médico** crea el episodio desde Historia Clínica → Episodios → Nuevo
4. **Médico** inicia la atención (botón "Iniciar Atención")
5. **Médico** registra:
   - Motivo de consulta
   - Evolución médica (pestaña Evoluciones)
   - Diagnósticos CIE-10 (pestaña Diagnósticos)
   - Indicaciones (pestaña Indicaciones)
6. **Médico** envía a firma (botón "Enviar a Firma")
7. **Médico** firma el episodio (botón "Firmar")
8. **Médico** cierra el episodio (botón "Cerrar Episodio")

### Guardia / Urgencia

1. **Recepción** crea el episodio con origen "Demanda Espontánea"
2. **Enfermería** registra signos vitales y triage
3. **Médico** atiende, registra evoluciones y diagnósticos
4. Se pueden agregar múltiples evoluciones durante la estadía
5. Al alta, el médico firma y cierra el episodio

---

## Preguntas frecuentes

**¿Puedo editar un episodio cerrado?**  
No. Una vez cerrado, el episodio queda como registro histórico inmutable.

**¿Puedo eliminar una evolución firmada?**  
No. Las evoluciones firmadas no pueden anularse ni eliminarse, garantizando la integridad del registro clínico.

**¿Cómo busco episodios de un paciente específico?**  
En la lista de Episodios, use el campo de búsqueda y escriba el nombre del paciente. También puede filtrar por "En Curso", "Esperando Firma" o "Mis Episodios".

**¿Quién puede registrar signos vitales?**  
Los usuarios con grupo "HCE / Enfermería" o "HCE / Médico".

**¿Cómo agrego más códigos CIE-10?**  
Vaya a Configuración → Catálogo CIE-10 → Nuevo. Complete código, descripción, capítulo y categoría.

---

*Documento generado para la versión 19.0.3.0.0 del módulo Historia Clínica Electrónica.*
