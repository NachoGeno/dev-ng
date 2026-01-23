# Resumen Ejecutivo - Nomencladores y Prácticas Médicas

## 🎯 Objetivo

Implementar un sistema simple y escalable para gestionar prácticas médicas, convenios y nomencladores de obras sociales, sin utilizar el módulo de productos de Odoo, manteniendo un catálogo clínico y un motor económico desacoplados.

---

## ✅ Decisiones Clave

### 1. **Modelos Simplificados**
- Campos mínimos: código, nombre/práctica, precio
- Extensión futura según necesidad
- Enfoque iterativo: empezar simple, crecer después

### 2. **Facturación sin productos**
- Las líneas de factura se generan con descripción libre y precio calculado desde el convenio, sin crear productos ni variantes.
- El módulo de productos queda desacoplado y limpio.
- No se crean productos ni siquiera como snapshot.
- Facturación nativa compatible, sin contaminación del catálogo de productos.

### 3. **Códigos Duplicados: PERMITIDOS**
- Constraint: `unique(nomenclator_id, code)` - único POR nomenclador/convenio
- Múltiples obras sociales pueden usar el mismo código
- Ejemplo: OSDE 310, OSDE 210 y Swiss pueden usar código "420101"
- Sin conflictos: búsqueda siempre filtrada por nomenclador/convenio específico

---

## 📦 Arquitectura

```
my_center/
  └── medical.practice  # catálogo clínico, sin relación con productos
      ├─ code (único)
      ├─ name
      └─ specialty_id

medical_prestadora/
  ├── medical.convenio  # motor económico y nomenclador
  │   ├─ name
  │   ├─ prestadora_id
  │   └─ practice_ids (One2many)
  │
  └── medical.convenio.practice
      ├─ convenio_id
      ├─ practice_id
      ├─ code (código de la obra social)
      └─ price
```

---

## 🔄 Flujo de Trabajo

### 1. Crear Práctica Médica

```python
# Usuario crea práctica
practice = medical.practice.create({
    'code': 'CONS01',
    'name': 'Consulta Cardiología',
    'specialty_id': cardiologia_id
})

# No se crea producto alguno
```

### 2. Importar Convenio/Nomenclador

```
CSV de OSDE 310:
  420101 | Consulta Cardio | 15000
  420102 | Consulta Pediatría | 12000
  
  ↓ Importar
  
medical.convenio.practice:
  - convenio: OSDE 310
  - practice: Consulta Cardio (CONS01)
  - code: 420101
  - price: 15000
```

### 3. Facturar Turno

```python
# Paciente con OSDE 310 solicita turno
turno.practice_id = consulta_cardio

# Sistema busca precio
convenio = buscar_convenio(osde_310)
convenio_practice = buscar_practica(convenio, consulta_cardio)

# Crear línea de factura sin product_id
invoice_line = {
    'name': f"{consulta_cardio.name} ({convenio.name})",  # Descripción libre
    'price_unit': convenio_practice.price,  # Precio resuelto desde convenio vigente
    'quantity': 1,
    # 'product_id': None  # No se asigna producto
}
```

Este enfoque es compatible con Odoo y evita contaminación del catálogo de productos.

---

## 📊 Ventajas del Diseño

| Aspecto               | Ventaja                                                    |
|-----------------------|------------------------------------------------------------|
| **Simplicidad**       | Solo 3 modelos con campos mínimos                           |
| **Facturación**       | Líneas con descripción libre y precio desde convenios      |
| **Flexibilidad**      | Códigos duplicados permitidos entre obras sociales         |
| **Escalabilidad**     | Fácil agregar campos después                                |
| **Sin Stock**         | No se utilizan productos ni variantes                       |
| **Mantenimiento**     | Menos código custom = menos bugs                            |
| **Pricing**           | Pricing auditable por vigencia y obra social                |
| **Catálogo Limpio**   | Catálogo de productos limpio y desacoplado                  |
| **Sin Deuda Técnica** | No hay deuda técnica en contabilidad ni catálogo de productos |
| **Facturación basada en contratos** | Facturación basada en convenios, no en ítems genéricos          |

---

## 🚀 Próximos Pasos

### Fase 1: Modelos Base (Semana 1)
1. Modelar catálogo clínico y motor de convenios (sin productos)
2. Crear `medical.practice`
3. Crear `medical.convenio`
4. Crear `medical.convenio.practice`
5. Vistas ABM básicas

### Fase 2: Importación (Semana 2)
1. Wizard de importación CSV/Excel
2. Mapeo de columnas
3. Validaciones

### Fase 3: Integración Turnos (Semana 3)
1. Vincular turnos con prácticas
2. Cálculo automático de precios
3. Facturación sin productos

---

## 📚 Documentación Completa

- **`ARQUITECTURA_NOMENCLADORES.md`**: Arquitectura completa y casos de uso
- **`MODELO_DATOS_NOMENCLADORES.md`**: Especificación técnica de modelos
- **`ROADMAP_NOMENCLADORES.md`**: Plan de desarrollo por fases
- **`GUIA_IMPORTACION_NOMENCLADORES.md`**: Guía de importación de CSV

---

**Última actualización**: 27 de junio de 2024  
**Versión**: 3.0  
**Estado**: Modelo contractual sin uso de productos
