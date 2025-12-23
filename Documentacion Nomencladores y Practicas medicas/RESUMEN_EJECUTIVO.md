# Resumen Ejecutivo - Nomencladores y Prácticas Médicas

## 🎯 Objetivo

Implementar un sistema simple y escalable para gestionar prácticas médicas y nomencladores de obras sociales, con integración nativa a facturación de Odoo.

---

## ✅ Decisiones Clave

### 1. **Modelos Simplificados**
- Campos mínimos: código, nombre/práctica, precio
- Extensión futura según necesidad
- Enfoque iterativo: empezar simple, crecer después

### 2. **Integración con Facturación**
- **Enfoque híbrido**: `medical.practice` + `product.template` (tipo SERVICE)
- `medical.practice` se vincula a `product.template` con `type='service'`, que funciona como catálogo clínico (no pricing)
- `product.product` se genera automáticamente (1:1) si no hay variantes y no es la entidad principal
- Facturación nativa sin código custom complejo
- El precio real se define y resuelve desde el nomenclador vigente, no desde `list_price` en `product.template`

### 3. **Códigos Duplicados: PERMITIDOS**
- Constraint: `unique(nomenclator_id, code)` - único POR nomenclador
- Múltiples obras sociales pueden usar el mismo código
- Ejemplo: OSDE 310, OSDE 210 y Swiss pueden usar código "420101"
- Sin conflictos: búsqueda siempre filtrada por nomenclador específico

---

## 📦 Arquitectura

```
my_center/
  └── medical.practice  # catálogo clínico, no pricing
      ├─ code (único)
      ├─ name
      ├─ specialty_id
      └─ product_tmpl_id → product.template (type='service')

medical_prestadora/
  ├── medical.nomenclator
  │   ├─ name
  │   ├─ prestadora_id
  │   └─ practice_ids (One2many)
  │
  └── medical.nomenclator.practice
      ├─ nomenclator_id
      ├─ practice_id
      ├─ code (código de la obra social)
      └─ price
```

---

## 🔑 Ejemplo de Códigos Duplicados

### ✅ PERMITIDO: Mismo código en diferentes obras sociales

```
┌──────────────────┬──────────┬─────────────────────┬─────────┐
│ Obra Social      │ Código   │ Práctica            │ Precio  │
├──────────────────┼──────────┼─────────────────────┼─────────┤
│ OSDE 310         │ 420101   │ Consulta Cardio     │ $15,000 │ ✅
│ OSDE 210         │ 420101   │ Consulta Cardio     │ $10,000 │ ✅
│ Swiss Medical    │ 420101   │ Consulta Cardio     │ $12,000 │ ✅
└──────────────────┴──────────┴─────────────────────┴─────────┘

Constraint: unique(nomenclator_id, code)
Cada código es único DENTRO de su nomenclador
```

### ❌ NO PERMITIDO: Mismo código en el mismo nomenclador

```
┌──────────────────┬──────────┬─────────────────────┬─────────┐
│ Nomenclador      │ Código   │ Práctica            │ Precio  │
├──────────────────┼──────────┼─────────────────────┼─────────┤
│ OSDE 310         │ 420101   │ Consulta Cardio     │ $15,000 │ ✅
│ OSDE 310         │ 420101   │ Consulta Pediatría  │ $12,000 │ ❌
└──────────────────┴──────────┴─────────────────────┴─────────┘
                    ↑ ERROR: Código duplicado en mismo nomenclador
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

# Sistema auto-crea product.template tipo service (catálogo clínico)
product_tmpl = product.template.create({
    'name': 'Consulta Cardiología',
    'type': 'service',  # ← SIN STOCK
    'company_id': practice.company_id.id,
    # El precio no se define aquí, se resuelve desde el nomenclador
})

practice.product_tmpl_id = product_tmpl.id
```

### 2. Importar Nomenclador

```
CSV de OSDE 310:
  420101 | Consulta Cardio | 15000
  420102 | Consulta Pediatría | 12000
  
  ↓ Importar
  
medical.nomenclator.practice:
  - nomenclator: OSDE 310
  - practice: Consulta Cardio (CONS01)
  - code: 420101
  - price: 15000
```

### 3. Facturar Turno

```python
# Paciente con OSDE 310 solicita turno
turno.practice_id = consulta_cardio

# Sistema busca precio
nomenclator = buscar_nomenclator(osde_310)
nom_practice = buscar_practica(nomenclator, consulta_cardio)

# Crear línea de factura
invoice_line = {
    'product_id': consulta_cardio.product_tmpl_id.product_variant_id.id,  # ← product.product generado automáticamente
    'price_unit': nom_practice.price,  # Precio resuelto desde nomenclador vigente
    'quantity': 1
}
```

---

## 📊 Ventajas del Diseño

| Aspecto | Ventaja |
|---------|---------|
| **Simplicidad** | Solo 3 modelos con campos mínimos |
| **Facturación** | Integración nativa vía `product.template` y variantes automáticas |
| **Flexibilidad** | Códigos duplicados permitidos entre OS |
| **Escalabilidad** | Fácil agregar campos después |
| **Sin Stock** | `type='service'` - no maneja inventario |
| **Mantenimiento** | Menos código custom = menos bugs |
| **Pricing** | Pricing auditable por vigencia y obra social |

---

## 🚀 Próximos Pasos

### Fase 1: Modelos Base (Semana 1)
1. Crear `medical.practice` en `my_center`
2. Auto-crear `product.template` tipo service
3. Crear `medical.nomenclator` en `medical_prestadora`
4. Crear `medical.nomenclator.practice`
5. Vistas ABM básicas

### Fase 2: Importación (Semana 2)
1. Wizard de importación CSV/Excel
2. Mapeo de columnas
3. Validaciones

### Fase 3: Integración Turnos (Semana 3)
1. Vincular turnos con prácticas
2. Cálculo automático de precios
3. Facturación

---

## 📚 Documentación Completa

- **`ARQUITECTURA_NOMENCLADORES.md`**: Arquitectura completa y casos de uso
- **`MODELO_DATOS_NOMENCLADORES.md`**: Especificación técnica de modelos
- **`ROADMAP_NOMENCLADORES.md`**: Plan de desarrollo por fases
- **`GUIA_IMPORTACION_NOMENCLADORES.md`**: Guía de importación de CSV

---

**Última actualización**: 12 de junio de 2024  
**Versión**: 2.0 (Simplificada)  
**Estado**: ✅ Modelo alineado con arquitectura sin deuda técnica
