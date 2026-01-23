# Roadmap de Desarrollo - Nomencladores y Prácticas Médicas

## 🎯 Objetivo
Desarrollo incremental del sistema de nomencladores y prácticas médicas con entregas funcionales en cada fase.

---

## 📅 Fase 1: Fundamentos (Semana 1-2)

### Sprint 1.1: Modelo de Prácticas Médicas
**Módulo**: `my_center`

#### Tareas
- [ ] Crear modelo `medical.practice`
  - [ ] Catálogo clínico puro, sin precios ni impacto contable
  - [ ] No existe relación con productos ni servicios comerciales
  - [ ] Campos básicos (code, name, description)
  - [ ] Relación con especialidades
  - [ ] Campos de duración y recursos
  - [ ] Constraints y validaciones
- [ ] Crear vistas ABM
  - [ ] Vista de lista (tree)
  - [ ] Vista de formulario (form)
  - [ ] Vista de búsqueda (search)
- [ ] Agregar menús
- [ ] Configurar permisos (security)
- [ ] Crear datos demo (5-10 prácticas comunes)

#### Entregable
✅ ABM completo de prácticas médicas funcionando

---

### Sprint 1.2: Modelo de Nomencladores
**Módulo**: `medical_prestadora`

#### Tareas
- [ ] Crear modelo `medical.nomenclator`
  - [ ] Campos básicos (name, version, dates)
  - [ ] Relación con prestadora
  - [ ] Estados (draft/active/retired)
  - [ ] Validaciones de vigencia
- [ ] Crear modelo `medical.nomenclator.practice`
  - [ ] Relación con nomenclator y practice
  - [ ] Campos de precio (flexibles)
  - [ ] Campos de cobertura
  - [ ] Validaciones
- [ ] Crear vistas ABM
  - [ ] Vista de nomenclador (form/tree)
  - [ ] Vista de prácticas en nomenclador (one2many)
- [ ] Agregar menús
- [ ] Configurar permisos

#### Entregable
✅ ABM completo de nomencladores con carga manual de prácticas

---

## 📅 Fase 2: Importación Masiva (Semana 3)

### Sprint 2.1: Wizard de Importación Base

#### Tareas
- [ ] Crear wizard `nomenclator.import.wizard`
  - [ ] Campo para subir archivo (binary)
  - [ ] Selector de tipo de archivo (CSV/Excel)
  - [ ] Selector de nomenclador destino
- [ ] Implementar parser de CSV
  - [ ] Lectura de archivo
  - [ ] Detección de encoding
  - [ ] Separador de columnas
- [ ] Implementar parser de Excel
  - [ ] Soporte para .xlsx
  - [ ] Lectura de hojas
- [ ] Vista del wizard
- [ ] Validaciones básicas

#### Entregable
✅ Wizard que lee archivos CSV/Excel

---

### Sprint 2.2: Mapeo de Columnas

#### Tareas
- [ ] Agregar paso de mapeo al wizard
  - [ ] Detectar columnas del archivo
  - [ ] Selector de mapeo por columna
  - [ ] Preview de datos
- [ ] Implementar mapeo flexible
  - [ ] Código de práctica
  - [ ] Descripción
  - [ ] Componentes de precio (múltiples)
  - [ ] Campos opcionales
- [ ] Validación de mapeo
- [ ] Guardar configuración de mapeo

#### Entregable
✅ Wizard con mapeo de columnas funcionando

---

### Sprint 2.3: Importación y Validación

#### Tareas
- [ ] Implementar proceso de importación
  - [ ] Crear/actualizar ítems tarifados en nomenclador (no prácticas clínicas), sin creación de productos
  - [ ] Validación/mapeo explícito contra `medical.practice` obligatorio
  - [ ] Vincular con prácticas del centro
  - [ ] Manejo de errores
- [ ] Validaciones durante importación
  - [ ] Códigos duplicados
  - [ ] Precios inválidos
  - [ ] Prácticas no encontradas
- [ ] Reporte de importación
  - [ ] Resumen de registros procesados
  - [ ] Lista de errores
  - [ ] Lista de advertencias
- [ ] Log de auditoría por importación (sin sobrescritura de históricos)
- [ ] Modo de actualización
  - [ ] Actualizar existentes
  - [ ] Opción de sobrescribir

#### Entregable
✅ Importación masiva completa y funcional

---

## 📅 Fase 3: Integración con Turnos (Semana 4)

### Sprint 3.1: Cálculo de Precios

#### Tareas
- [ ] Extender modelo de turnos
  - [ ] Campo `practice_id`
  - [ ] Campo `nomenclator_practice_id`
  - [ ] Campos de precio calculado (precio se congela como snapshot contractual al crear turno/orden)
  - [ ] Campo de autorización
- [ ] Implementar lógica de búsqueda
  - [ ] Buscar práctica en nomenclador activo
  - [ ] Error controlado / no facturable si no existe ítem tarifado
  - [ ] Cálculo de cobertura
  - [ ] Cálculo de copago
  - [ ] Pricing basado en combinación práctica + prestadora + plan + fecha, resuelto desde convenio + vigencia, sin generación de `product_id`
- [ ] Actualizar vistas de turno
  - [ ] Selector de práctica
  - [ ] Mostrar información de cobertura
  - [ ] Campo para número de autorización

#### Entregable
✅ Turnos con cálculo automático de precios

---

### Sprint 3.2: Validaciones y Alertas

#### Tareas
- [ ] Implementar validaciones
  - [ ] Práctica requiere autorización
  - [ ] Nomenclador vigente
  - [ ] Obra social activa
- [ ] Agregar alertas visuales
  - [ ] Requiere autorización (warning)
  - [ ] Sin cobertura (info)
  - [ ] Nomenclador vencido (danger)
- [ ] Reportes básicos
  - [ ] Prácticas más solicitadas
  - [ ] Cobertura por obra social
  - [ ] Prácticas sin mapeo

#### Entregable
✅ Sistema de validaciones y alertas funcionando

---

## 📅 Fase 4: Mejoras y Optimizaciones (Semana 5)

### Sprint 4.1: Versionado de Nomencladores

#### Tareas
- [ ] Implementar sistema de versiones
  - [ ] Versionado por nomenclador (no por práctica)
  - [ ] Basado en vigencias (`valid_from` / `valid_to`)
  - [ ] Duplicar nomenclador
  - [ ] Mantener histórico
  - [ ] Activar/desactivar versiones
- [ ] Migración de datos
  - [ ] Copiar prácticas a nueva versión
  - [ ] Actualizar precios masivamente
- [ ] Comparación de versiones
  - [ ] Vista de diferencias
  - [ ] Reporte de cambios

#### Entregable
✅ Versionado de nomencladores funcionando

---

### Sprint 4.2: Búsqueda y Filtros Avanzados

#### Tareas
- [ ] Mejorar búsqueda de prácticas
  - [ ] Búsqueda por código
  - [ ] Búsqueda por descripción
  - [ ] Búsqueda por especialidad
  - [ ] Búsqueda full-text
- [ ] Filtros avanzados
  - [ ] Por rango de precio
  - [ ] Por duración
  - [ ] Por recursos requeridos
  - [ ] Por estado
- [ ] Favoritos y recientes
  - [ ] Marcar prácticas favoritas
  - [ ] Historial de prácticas usadas

#### Entregable
✅ Búsqueda y filtros optimizados

---

### Sprint 4.3: Códigos Estándar (SNOMED, ICD-10)

#### Tareas
- [ ] Agregar campos de códigos estándar
  - [ ] SNOMED CT
  - [ ] ICD-10
  - [ ] LOINC
- [ ] Importar catálogos estándar
  - [ ] SNOMED CT (subset argentino)
  - [ ] ICD-10
- [ ] Búsqueda por códigos estándar
- [ ] Validación de códigos

#### Entregable
✅ Soporte para códigos estándar internacionales

---

## 📅 Fase 5: Preparación para Facturación (Semana 6)

### Sprint 5.1: Estructura de Facturación

#### Tareas
- [ ] Diseñar modelo de facturación
  - [ ] Líneas de factura descriptivas sin `product_id`
  - [ ] `name` = descripción práctica + convenio
  - [ ] `price_unit` = valor resuelto desde el nomenclador
- [ ] Integrar con nomencladores
  - [ ] Usar precios exclusivamente del nomenclador vigente
  - [ ] Aplicar reglas de cobertura
  - [ ] Generar detalle de factura
- [ ] Vistas de facturación
  - [ ] Vista de factura
  - [ ] Detalle de prácticas
  - [ ] Resumen de coberturas
- [ ] Aclarar que el módulo de productos queda fuera del dominio médico

#### Entregable
✅ Base para facturación preparada

---

### Sprint 5.2: Exportación FHIR

#### Tareas
- [ ] Implementar exportación a FHIR
  - [ ] ActivityDefinition para prácticas
  - [ ] CodeSystem para nomencladores
  - [ ] ChargeItemDefinition para precios
- [ ] Endpoint REST para FHIR
  - [ ] GET /fhir/ActivityDefinition
  - [ ] GET /fhir/CodeSystem
- [ ] Documentación de API
- [ ] Aclarar que la exportación FHIR es solo para interoperabilidad/reporting, no motor de pricing ni reglas de negocio

#### Entregable
✅ API FHIR funcional

---

## 📅 Fase 6: Testing y Documentación (Semana 7)

### Sprint 6.1: Testing

#### Tareas
- [ ] Tests unitarios
  - [ ] Modelos
  - [ ] Cálculos de precios
  - [ ] Validaciones
- [ ] Tests de integración
  - [ ] Importación de nomencladores
  - [ ] Flujo completo de turno
- [ ] Tests de performance
  - [ ] Búsqueda de prácticas
  - [ ] Cálculo de precios
- [ ] Datos de prueba
  - [ ] Nomencladores completos
  - [ ] Casos de uso reales

#### Entregable
✅ Suite de tests completa

---

### Sprint 6.2: Documentación

#### Tareas
- [ ] Manual de usuario
  - [ ] Gestión de prácticas
  - [ ] Carga de nomencladores
  - [ ] Uso en turnos
- [ ] Manual técnico
  - [ ] Arquitectura
  - [ ] Modelos de datos
  - [ ] API FHIR
- [ ] Videos tutoriales
  - [ ] Importación de nomencladores
  - [ ] Configuración de prácticas
- [ ] FAQ

#### Entregable
✅ Documentación completa

---

## 📊 Métricas de Éxito

### KPIs por Fase

| Fase | Métrica | Objetivo |
|------|---------|----------|
| Fase 1 | Prácticas creadas | 50+ |
| Fase 2 | Nomencladores importados | 3+ obras sociales |
| Fase 3 | Turnos con precio automático | 95%+ |
| Fase 4 | Tiempo de búsqueda | < 1 segundo |
| Fase 5 | Cobertura de facturación | 100% de casos |
| Fase 6 | Cobertura de tests | 80%+ |

---

## 🚨 Riesgos y Mitigaciones

### Riesgo 1: Variabilidad de Nomencladores
**Impacto**: Alto  
**Probabilidad**: Alta  
**Mitigación**: Mapeo flexible de columnas en wizard de importación

### Riesgo 2: Performance en Búsqueda
**Impacto**: Medio  
**Probabilidad**: Media  
**Mitigación**: Índices en base de datos, caché de búsquedas frecuentes

### Riesgo 3: Cambios Frecuentes en Nomencladores
**Impacto**: Alto  
**Probabilidad**: Alta  
**Mitigación**: Sistema de versionado, importación incremental

### Riesgo 4: Complejidad de Facturación
**Impacto**: Alto  
**Probabilidad**: Media  
**Mitigación**: Diseño modular, desarrollo incremental

### Riesgo 5: Inconsistencias por solapamiento de vigencias
**Impacto**: Alto  
**Probabilidad**: Media  
**Mitigación**: Validaciones duras + constraints

### Riesgo 6: Uso indebido de productos para prácticas médicas
**Impacto**: Alto  
**Probabilidad**: Media  
**Mitigación**: Decisión arquitectónica documentada y validaciones que impiden `product_id` en facturación médica

---

## 📋 Checklist de Inicio

Antes de comenzar el desarrollo:

- [ ] Revisar y aprobar arquitectura
- [ ] Confirmar estructura de nomencladores reales
- [ ] Obtener archivos de ejemplo de obras sociales
- [ ] Definir prioridad de obras sociales a soportar
- [ ] Configurar entorno de desarrollo
- [ ] Crear repositorio/branch para el desarrollo
- [ ] Definir convenciones de código
- [ ] Configurar herramientas de testing
- [ ] Definir reglas de vigencia y fallback de nomencladores
- [ ] Confirmar que no se utilizarán productos ni servicios de Odoo en prácticas/nomencladores

---

## 🎯 Próximo Paso

**Iniciar Fase 1 - Sprint 1.1: Modelo de Prácticas Médicas**

Comando para crear branch:
```bash
git checkout -b feature/nomencladores-practicas-medicas
```

---

**Última actualización**: 27 de junio de 2024  
**Versión**: 2.0  
**Estado**: Roadmap alineado con modelo contractual sin productos
