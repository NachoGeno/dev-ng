# Arquitectura Modular - Lecciones Aprendidas

## 🎯 Objetivo
Este documento captura las lecciones aprendidas durante el desarrollo del sistema médico en Odoo 19, con énfasis en cómo evitar módulos redundantes y mantener una arquitectura limpia.

---

## ❌ Errores Comunes a Evitar

### 1. Módulos que Solo Extienden res.partner

**Problema**: Crear módulos separados solo para agregar campos a `res.partner` sin lógica adicional.

**Ejemplo INCORRECTO**:
```
medical_doctor/
├── __manifest__.py
└── models/
    └── res_partner.py  # Solo agrega campos doctor_*
```

**Solución**: Fusionar con un módulo más completo que incluya:
- Campos en res.partner
- Modelos relacionados (ej: especialidades)
- Vistas específicas
- Portal/funcionalidades adicionales

**Ejemplo CORRECTO**:
```
extranet_doctor/
├── __manifest__.py
├── models/
│   ├── res_partner.py        # Campos de médico
│   └── medical_specialty.py  # Modelo relacionado
├── views/
│   ├── res_partner_doctor_views.xml
│   ├── medical_specialty_views.xml
│   └── doctor_portal.xml
└── security/
```

---

### 2. Módulos con Responsabilidades Fragmentadas

**Problema**: Tener un modelo en un módulo y sus vistas/configuración en otro.

**Ejemplo INCORRECTO**:
```
medical_turnos_core/
└── models/
    └── medical_specialty.py  # Especialidades aquí

medical_turnos/
└── views/
    └── specialty_config.xml  # Configuración aquí
```

**Solución**: Mantener modelo, vistas y lógica juntos en el módulo más apropiado.

**Ejemplo CORRECTO**:
```
extranet_doctor/
├── models/
│   └── medical_specialty.py
└── views/
    └── medical_specialty_views.xml
```

---

### 3. Módulos con Nombres Genéricos

**Problema**: Nombres que no reflejan claramente la funcionalidad.

**Ejemplos INCORRECTOS**:
- `medical_core` → ¿Core de qué?
- `medical_appointment` → Muy genérico
- `medical_location` → ¿Qué tipo de ubicación?

**Ejemplos CORRECTOS**:
- `medical_turnos_core` → Core del sistema de turnos
- `medical_turnos` → Gestión de turnos
- `my_center` → Gestión del centro médico (sucursales + consultorios)

---

## ✅ Principios de Buena Arquitectura

### 1. Cohesión Alta
Un módulo debe contener todo lo relacionado con su responsabilidad:
- Modelos
- Vistas
- Seguridad
- Lógica de negocio
- Portal (si aplica)

### 2. Acoplamiento Bajo
Los módulos deben ser lo más independientes posible:
- Dependencias mínimas y claras
- Interfaces bien definidas (Many2one, herencia)
- No asumir existencia de otros módulos opcionales

### 3. Reutilización
Los módulos base deben ser reutilizables:
```
✅ my_center (sucursales + consultorios)
   → Usado por: medical_turnos_core, medical_reception, medical_portal

✅ extranet_doctor (médicos + especialidades)
   → Usado por: medical_turnos_core, medical_doctor_prestadora

✅ medical_prestadora (obras sociales)
   → Usado por: extranet_patient, medical_turnos, medical_doctor_prestadora
```

---

## 🔄 Proceso de Refactorización

### Cuándo Refactorizar
- Módulos con menos de 3 archivos significativos
- Módulos que solo extienden un modelo sin lógica
- Funcionalidades fragmentadas entre múltiples módulos
- Nombres confusos o no descriptivos

### Pasos para Refactorizar

#### 1. Identificar Redundancia
```bash
# Buscar módulos pequeños
find custom_addons/medical_* -name "*.py" | wc -l

# Buscar extensiones simples de res.partner
grep -r "class ResPartner" custom_addons/*/models/
```

#### 2. Planificar Fusión
- Identificar módulo destino (más completo o más apropiado)
- Listar archivos a mover
- Identificar dependencias a actualizar

#### 3. Ejecutar Fusión
```bash
# 1. Copiar modelos
cp source_module/models/model.py target_module/models/

# 2. Copiar vistas
cp source_module/views/views.xml target_module/views/

# 3. Copiar seguridad
# Agregar líneas al ir.model.access.csv del target

# 4. Actualizar __init__.py
# Agregar imports en target_module/models/__init__.py

# 5. Actualizar __manifest__.py
# Agregar archivos de datos en target_module
```

#### 4. Actualizar Referencias
```bash
# Buscar todas las referencias al módulo viejo
grep -r "source_module" custom_addons/

# Actualizar dependencias en __manifest__.py
# Actualizar imports en Python
# Actualizar referencias en XML (parent menus, etc.)
```

#### 5. Actualizar en Odoo
```bash
# Desinstalar módulo viejo
# Actualizar módulo nuevo
# Actualizar módulos dependientes
```

#### 6. Limpiar
```bash
# Eliminar módulo viejo
rm -rf custom_addons/source_module/

# Actualizar documentación
# Actualizar estructura.md
```

---

## 📊 Casos de Estudio

### Caso 1: Fusión de medical_doctor en extranet_doctor

**Antes**:
```
medical_doctor/          (4 archivos, solo campos)
extranet_doctor/         (portal sin campos específicos)
```

**Problema**: 
- Redundancia
- Campos de médico separados del portal de médicos
- Dos módulos para una sola entidad

**Después**:
```
extranet_doctor/         (módulo completo)
├── models/
│   ├── res_partner.py           # Campos de médico
│   └── medical_specialty.py     # Especialidades
├── views/
│   ├── res_partner_doctor_views.xml
│   ├── medical_specialty_views.xml
│   └── doctor_portal.xml
└── security/
```

**Beneficios**:
- Un solo módulo para gestión completa de médicos
- Más fácil de mantener
- Dependencias más claras

---

### Caso 2: Creación de my_center

**Antes**:
```
medical_turnos_core/
└── models/
    └── medical_location.py  # Solo consultorios
```

**Problema**:
- Consultorios sin contexto de sucursales
- Información del centro médico fragmentada
- No reutilizable para otros propósitos

**Después**:
```
my_center/
├── models/
│   ├── medical_branch.py   # Sucursales
│   └── medical_office.py   # Consultorios
└── views/
    ├── medical_branch_views.xml
    └── medical_office_views.xml
```

**Beneficios**:
- Información centralizada del centro médico
- Consultorios vinculados a sucursales
- Reutilizable (turnos, recepción, portal, etc.)
- Escalable (agregar equipamiento, horarios, etc.)

---

### Caso 3: Movimiento de medical.specialty

**Antes**:
```
medical_turnos_core/
└── models/
    └── medical_specialty.py  # Especialidades en módulo de turnos
```

**Problema**:
- Especialidades usadas por múltiples módulos
- Forzaba dependencia de medical_turnos_core
- No tenía sentido semántico (especialidades ≠ turnos)

**Después**:
```
extranet_doctor/
└── models/
    └── medical_specialty.py  # Especialidades con médicos
```

**Beneficios**:
- Especialidades donde corresponden (con médicos)
- Dependencia más lógica
- Reutilizable sin instalar sistema de turnos

---

## 🎓 Lecciones Clave

### 1. Pensar en Dominios, No en Funcionalidades
```
❌ medical_appointment → Funcionalidad específica
✅ medical_turnos → Dominio completo de turnos

❌ medical_location → Modelo genérico
✅ my_center → Dominio del centro médico
```

### 2. Agrupar por Entidad, No por Tipo de Archivo
```
❌ Todos los res.partner extensions en un módulo
✅ Cada extensión con su dominio (doctor, patient)
```

### 3. Evaluar Reusabilidad
Antes de crear un módulo, preguntarse:
- ¿Será usado por otros módulos?
- ¿Tiene sentido independiente?
- ¿Justifica la complejidad adicional?

### 4. Mantener Documentación Actualizada
- Actualizar `estructura.md` con cada cambio
- Documentar razones de fusiones/movimientos
- Mantener historial de cambios

---

## 📝 Checklist de Revisión de Arquitectura

### Revisar Periódicamente
- [ ] ¿Hay módulos con menos de 5 archivos significativos?
- [ ] ¿Hay módulos que solo extienden un modelo?
- [ ] ¿Hay funcionalidades fragmentadas?
- [ ] ¿Los nombres reflejan claramente la responsabilidad?
- [ ] ¿Las dependencias son mínimas y claras?
- [ ] ¿Hay duplicación de código o lógica?

### Antes de Crear Nuevo Módulo
- [ ] ¿Puede agregarse a un módulo existente?
- [ ] ¿Tiene suficiente complejidad para justificarse?
- [ ] ¿El nombre es descriptivo?
- [ ] ¿Las dependencias están claras?
- [ ] ¿Es reutilizable?

---

## 🔮 Evolución Futura

### Señales de que Necesitas Refactorizar
1. Dificultad para encontrar dónde está algo
2. Dependencias circulares o confusas
3. Módulos que "hacen de todo"
4. Módulos que "no hacen nada"
5. Nombres que no reflejan la realidad

### Mantener Arquitectura Saludable
- Revisar estructura cada 3-6 meses
- Documentar decisiones de diseño
- Refactorizar proactivamente
- Seguir principios SOLID adaptados a Odoo

---

**Última actualización**: 19 de diciembre de 2025  
**Autor**: Equipo de Desarrollo
