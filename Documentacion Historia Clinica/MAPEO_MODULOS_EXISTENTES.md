# Mapeo de Módulos Existentes para Historia Clínica

Este documento identifica todos los modelos y campos existentes que el módulo de Historia Clínica (`medical_clinical_record`) debe vincular.

---

## Resumen de Dependencias

```
medical_clinical_record
    ├── extranet              → is_patient, is_doctor flags
    ├── extranet_patient      → datos clínicos del paciente
    ├── extranet_doctor       → datos del profesional
    ├── medical_turnos        → turnos (medical.appointment)
    ├── medical_prestadora    → obras sociales
    └── my_center             → especialidades, consultorios, modalidades
```

---

## 1. Módulo `extranet` - Flags de Rol

**Modelo:** `res.partner` (extensión)

| Campo | Tipo | Descripción | Uso en HCE |
|-------|------|-------------|------------|
| `is_patient` | Boolean | Marca si es paciente | Filtrar pacientes |
| `is_doctor` | Boolean | Marca si es médico | Filtrar profesionales |
| `is_administrative` | Boolean | Marca si es administrativo | Permisos |
| `enable_portal_go` | Boolean | Habilita portal personalizado | Portal paciente |

---

## 2. Módulo `extranet_patient` - Datos del Paciente

**Modelo:** `res.partner` (extensión)

| Campo | Tipo | Descripción | Uso en HCE |
|-------|------|-------------|------------|
| `patient_birth_date` | Date | Fecha de nacimiento | Calcular edad, datos demográficos |
| `patient_prestadora_id` | Many2one → `medical.prestadora` | Obra social principal | Cobertura del episodio |
| `patient_prestadora_plan` | Char | Plan de la obra social | Cobertura |
| `patient_prestadora_number` | Char | Número de afiliado | Identificación |
| `patient_emergency_contact` | Char | Nombre contacto emergencia | Datos del paciente |
| `patient_emergency_phone` | Char | Teléfono emergencia | Datos del paciente |
| `patient_blood_type` | Selection | Grupo sanguíneo (A+, A-, B+, etc.) | **YA EXISTE** - Usar directamente |
| `patient_allergies` | Text | Alergias (texto libre) | **MIGRAR** a modelo estructurado |

### ⚠️ Campos a agregar en `extranet_patient`:
El módulo de HCE necesitará agregar o el módulo `extranet_patient` debería tener:
- `patient_sex` → Sexo biológico (M/F/Otro)
- `patient_gender` → Género autopercibido (opcional)

### ⚠️ Campos a migrar:
- `patient_allergies` (Text) → Migrar a modelo `medical.allergy` estructurado

---

## 3. Módulo `extranet_doctor` - Datos del Profesional

**Modelo:** `res.partner` (extensión)

| Campo | Tipo | Descripción | Uso en HCE |
|-------|------|-------------|------------|
| `specialty_ids` | Many2many → `medical.specialty` | Especialidades del médico | Filtrar por especialidad |
| `doctor_license_number` | Char | Matrícula profesional | **ÚNICO** - Debería separarse en nacional/provincial |
| `doctor_phone` | Char | Teléfono profesional | Contacto |
| `doctor_email` | Char | Email profesional | Contacto |
| `doctor_prestadora_ids` | One2many → `doctor.prestadora.rel` | Obras sociales que atiende | Filtrar turnos |

### ⚠️ Campos a agregar en `extranet_doctor`:
- `doctor_license_national` → Matrícula nacional
- `doctor_license_provincial` → Matrícula provincial
- `doctor_signature_image` → Imagen de firma digitalizada
- `doctor_digital_certificate` → Certificado firma digital (futuro)

---

## 4. Módulo `medical_turnos` - Sistema de Turnos

**Modelo:** `medical.appointment`

| Campo | Tipo | Descripción | Uso en HCE |
|-------|------|-------------|------------|
| `name` | Char | Número de turno | Referencia |
| `agenda_type` | Selection | Tipo (consulta, imágenes, otro) | Determinar tipo de episodio |
| `doctor_id` | Many2one → `res.partner` | Médico | Profesional del episodio |
| `patient_id` | Many2one → `res.partner` | Paciente | Paciente del episodio |
| `specialty_id` | Many2one → `medical.specialty` | Especialidad | Especialidad del episodio |
| `modality_id` | Many2one → `medical.modality` | Modalidad/Equipo | Para estudios |
| `location_id` | Many2one → `medical.office` | Consultorio | Ubicación |
| `prestadora_id` | Many2one → `medical.prestadora` | Obra social | Cobertura |
| `appointment_date` | Date | Fecha | Fecha del episodio |
| `appointment_time` | Float | Hora | Hora del episodio |
| `state` | Selection | Estado del turno | Workflow |

### ⚠️ Campos a agregar en `medical.appointment`:
```python
episode_id = fields.Many2one('medical.episode', string='Episodio Generado')
order_id = fields.Many2one('medical.order', string='Orden Médica Asociada')
```

---

## 5. Módulo `medical_prestadora` - Obras Sociales

**Modelo:** `medical.prestadora`

| Campo | Tipo | Descripción | Uso en HCE |
|-------|------|-------------|------------|
| `name` | Char | Nombre de la obra social | Mostrar en episodio |
| `rnos` | Char | Registro Nacional | Identificación oficial |
| `code` | Char | Código interno | Referencia |
| `sigla` | Char | Sigla/Abreviatura | Display corto |
| `tipo_cobertura` | Selection | Tipo (OS, Prepaga, etc.) | Clasificación |

**Uso:** Vincular episodios con la cobertura del paciente para futura facturación.

---

## 6. Módulo `my_center` - Infraestructura

### 6.1 Especialidades (`medical.specialty`)

| Campo | Tipo | Descripción | Uso en HCE |
|-------|------|-------------|------------|
| `name` | Char | Nombre especialidad | Clasificar episodios |
| `code` | Char | Código | Referencia |
| `active` | Boolean | Activo | Filtrar |

### 6.2 Consultorios (`medical.office`)

| Campo | Tipo | Descripción | Uso en HCE |
|-------|------|-------------|------------|
| `name` | Char | Nombre consultorio | Ubicación del episodio |
| `branch_id` | Many2one → `medical.branch` | Sucursal | Ubicación |
| `floor` | Char | Piso | Ubicación detallada |
| `available_for_appointments` | Boolean | Disponible | Filtrar |

### 6.3 Modalidades/Equipos (`medical.modality`)

| Campo | Tipo | Descripción | Uso en HCE |
|-------|------|-------------|------------|
| `name` | Char | Nombre equipo | Para órdenes de imágenes |
| `modality_type_id` | Many2one → `medical.modality.type` | Tipo (TC, RM, etc.) | Clasificar órdenes |
| `branch_id` | Many2one → `medical.branch` | Sucursal | Ubicación |
| `location_id` | Many2one → `medical.office` | Sala | Ubicación |

### 6.4 Sucursales (`medical.branch`)

| Campo | Tipo | Descripción | Uso en HCE |
|-------|------|-------------|------------|
| `name` | Char | Nombre sucursal | Ubicación general |
| `address` | Char | Dirección | Datos de ubicación |

### 6.5 Feriados (`medical.holiday`)

| Campo | Tipo | Descripción | Uso en HCE |
|-------|------|-------------|------------|
| `name` | Char | Nombre del feriado | Informativo |
| `date` | Date | Fecha | Validaciones de agenda |

---

## 7. Campos que NO existen y hay que crear

### En el módulo de Historia Clínica:

| Modelo Nuevo | Descripción |
|--------------|-------------|
| `medical.episode` | Episodio de atención |
| `medical.episode.type` | Tipos de episodio |
| `medical.evolution` | Evoluciones médicas |
| `medical.vital.signs` | Signos vitales |
| `medical.diagnosis` | Diagnósticos |
| `medical.indication` | Indicaciones médicas |
| `medical.order` | Órdenes médicas |
| `medical.order.line` | Líneas de orden |
| `medical.antecedent` | Antecedentes del paciente |
| `medical.antecedent.type` | Tipos de antecedentes |
| `medical.allergy` | Alergias (estructurado) |
| `medical.chronic.medication` | Medicación crónica |
| `medical.cie10` | Catálogo CIE-10 |

### Extensiones a módulos existentes:

| Módulo | Modelo | Campos a agregar |
|--------|--------|------------------|
| `extranet_patient` | `res.partner` | `patient_sex`, `patient_gender` |
| `extranet_doctor` | `res.partner` | `doctor_license_national`, `doctor_license_provincial`, `doctor_signature_image` |
| `medical_turnos` | `medical.appointment` | `episode_id`, `order_id` |

---

## 8. Diagrama de Relaciones

```
                    ┌─────────────────┐
                    │   res.partner   │
                    │   (Paciente)    │
                    └────────┬────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
         ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ medical.allergy │ │medical.antecedent│ │medical.chronic. │
│                 │ │                 │ │   medication    │
└─────────────────┘ └─────────────────┘ └─────────────────┘
                             │
                             │ (longitudinal)
                             │
                    ┌────────┴────────┐
                    │ medical.episode │◄────── medical.appointment
                    │                 │        (turno origen)
                    └────────┬────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
         ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│medical.evolution│ │medical.diagnosis│ │ medical.order   │
│                 │ │                 │ │                 │
└─────────────────┘ └─────────────────┘ └────────┬────────┘
                             │                   │
                             ▼                   ▼
                    ┌─────────────────┐ ┌─────────────────┐
                    │  medical.cie10  │ │medical.order.line│
                    │                 │ │                 │
                    └─────────────────┘ └─────────────────┘
```

---

## 9. Decisiones de Diseño

### 9.1 ¿Extender `extranet_patient` o crear módulo separado?

**Recomendación:** Crear módulo `medical_clinical_record` separado que:
- Dependa de `extranet_patient` y `extranet_doctor`
- Agregue campos adicionales mediante herencia
- Contenga todos los modelos clínicos nuevos

**Razón:** Mantener separación de responsabilidades y permitir instalación independiente.

### 9.2 ¿Migrar `patient_allergies` (Text) a modelo estructurado?

**Recomendación:** Sí, crear `medical.allergy` y:
- Mantener campo `patient_allergies` como legacy/notas
- Nuevo campo `allergy_ids` One2many para alergias estructuradas
- Wizard de migración opcional

### 9.3 ¿Dónde agregar `episode_id` en turnos?

**Recomendación:** En el módulo `medical_clinical_record`:
```python
class MedicalAppointment(models.Model):
    _inherit = 'medical.appointment'
    
    episode_id = fields.Many2one('medical.episode', string='Episodio Generado')
    order_id = fields.Many2one('medical.order', string='Orden Asociada')
```

---

## 10. Checklist de Integración

### Antes de empezar:
- [ ] Verificar que `extranet` está instalado
- [ ] Verificar que `extranet_patient` está instalado
- [ ] Verificar que `extranet_doctor` está instalado
- [ ] Verificar que `medical_turnos` está instalado
- [ ] Verificar que `medical_prestadora` está instalado
- [ ] Verificar que `my_center` está instalado

### Durante el desarrollo:
- [ ] Agregar dependencias en `__manifest__.py`
- [ ] Heredar modelos existentes correctamente
- [ ] Mantener compatibilidad con datos existentes
- [ ] No romper funcionalidad de módulos base

---

*Documento de referencia para el desarrollo del módulo de Historia Clínica*
