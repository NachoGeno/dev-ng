# Arquitectura de Nomencladores y Prácticas Médicas

## 📋 Objetivo del Proyecto

Implementar un sistema completo de gestión de nomencladores médicos y prácticas siguiendo el estándar **HL7 FHIR**, que permita:

1. Gestionar el catálogo de prácticas médicas del centro
2. Cargar y mantener nomencladores de obras sociales
3. Mapear prácticas del centro con códigos de obras sociales
4. Calcular precios, coberturas y copagos automáticamente
5. Preparar base para facturación electrónica futura

---

## 🎯 Decisiones Arquitectónicas Confirmadas

### ✅ Separación de Responsabilidades
- **`my_center`**: Catálogo maestro de prácticas médicas del centro
- **`medical_prestadora`**: Nomencladores específicos por obra social

### ✅ Modelos Simplificados
- **Campos mínimos**: código, nombre/práctica, precio
- Extensión futura según necesidad
- Enfoque iterativo: empezar simple, agregar después

### ✅ Integración con Facturación
- **Enfoque híbrido**: `medical.practice` + `product.template` (tipo SERVICE)
- Cada práctica médica se vincula a un servicio (`product.template`) en Odoo con `type='service'`
- El objeto principal de integración es `product.template` (NO `product.product`)
- Facturación nativa sin manejar stock/inventario
- `medical.practice` se vincula a `product.template` con `type='service'`
- `product.product` se genera automáticamente (1:1) si no hay variantes, pero no es el objeto principal de integración

### ✅ Códigos Duplicados: Permitidos Entre Obras Sociales
- **Constraint**: `unique(nomenclator_id, code)` - único POR nomenclador
- Múltiples obras sociales pueden usar el mismo código
- Ejemplo: OSDE 310, OSDE 210 y Swiss pueden usar código "420101"
- Sin conflictos: búsqueda siempre filtrada por nomenclador específico

### ✅ Importación Masiva
- Wizard de importación desde CSV/Excel
- Soporte para múltiples formatos de nomencladores
- Validación y mapeo automático

### ✅ Autorizaciones
- Sistema externo registra número de operación
- Campo en turno/orden para almacenar número de autorización
- No se gestiona el proceso de autorización internamente

---

## 📊 Análisis de Nomencladores Reales

### Estructura Observada (Imagen 1 - Nomenclador Detallado)

```
Columnas identificadas:
- Código Nomenclador: Código único de la práctica (ej: 04100, 04200)
- Descripción: Descripción detallada de la práctica
- O.M.I.: Valor 1
- O.M.G. AT: Valor 2
- ANEST: Anestesia
- Ute: Unidades
- Q Ay: Cantidad ayudantes
- Norma: Normativa aplicable
- Unidad Arancelaria: Unidad de cálculo
- Forma de Facturación: Tipo de facturación
```

### Estructura Observada (Imagen 2 - IPSM MARZO 2024)

```
Columnas identificadas:
- CODIGO: Código de práctica (ej: 101, 202, 301)
- DESCRIPCION: Descripción de la práctica
- HONESP: Honorarios especialista
- HONAYT: Honorarios ayudante
- GASTOS: Gastos asociados
- TOTAL: Monto total de la práctica
```

### Conclusiones del Análisis

1. **Estructura variable**: Cada obra social tiene columnas diferentes
2. **Múltiples componentes de precio**: Honorarios, gastos, anestesia, ayudantes
3. **Códigos propios**: Cada obra social usa su sistema de codificación
4. **Descripciones detalladas**: Texto largo con especificaciones clínicas

---

## 🏗️ Arquitectura de Modelos (SIMPLIFICADA)

### Módulo: `my_center`

#### Modelo: `medical.practice` (Práctica Médica)
**Catálogo maestro de prácticas del centro**

```python
class MedicalPractice(models.Model):
    _name = 'medical.practice'
    _description = 'Práctica Médica'
    
    # Campos ESENCIALES
    code = fields.Char('Código', required=True)  # Ej: CONS01
    name = fields.Char('Nombre', required=True)  # Ej: Consulta Cardiología
    specialty_id = fields.Many2one('medical.specialty', 'Especialidad')
    
    # Integración con facturación (SERVICIO, no producto físico)
    product_tmpl_id = fields.Many2one(
        'product.template',
        'Servicio',
        help='Servicio facturable (type=service)'
    )
    
    active = fields.Boolean(default=True)
    
    _sql_constraints = [
        ('code_unique', 'unique(code)', 'El código debe ser único!')
    ]
    
    @api.model
    def create(self, vals):
        # Crear product.template (no product.product)
        product_tmpl = self.env['product.template'].create({
            'name': vals.get('name'),
            'default_code': vals.get('code'),
            'type': 'service',  # ← SERVICIO (sin stock)
            'detailed_type': 'service',
            'invoice_policy': 'order',
            'list_price': 0,  # NO se usa para pricing real
            'company_id': self.env.company.id,
        })
        vals['product_tmpl_id'] = product_tmpl.id
        practice = super().create(vals)
        return practice
    # Nota: el método write() debe sincronizar cambios de nombre/código hacia el product.template asociado.
    # Si se pone active=False, debe también archivar el producto relacionado.
```

**Campos futuros opcionales** (agregar según necesidad):
- `duration`: Duración en minutos
- `description`: Descripción detallada
- `snomed_code`: Código SNOMED CT

---

### Módulo: `medical_prestadora`

#### Modelo: `medical.nomenclator` (Nomenclador)
**Nomenclador de una obra social**

```python
class MedicalNomenclator(models.Model):
    _name = 'medical.nomenclator'
    _description = 'Nomenclador de Obra Social'
    
    # Campos ESENCIALES
    name = fields.Char('Nombre', required=True)  # Ej: OSDE 310 - 2024
    prestadora_id = fields.Many2one('medical.prestadora', 'Obra Social', required=True)
    practice_ids = fields.One2many('medical.nomenclator.practice', 'nomenclator_id')
    active = fields.Boolean(default=True)
    # Campos opcionales documentados:
    valid_from = fields.Date('Vigente desde')
    valid_to = fields.Date('Vigente hasta')
    plan_id = fields.Many2one('medical.plan', 'Plan')  # opcional
    state = fields.Selection([
        ('draft', 'Borrador'),
        ('active', 'Activo'),
        ('archived', 'Archivado'),
    ], default='draft')
```

**Campos futuros opcionales**:
- `version`: Versión del nomenclador
- `valid_from` / `valid_to`: Vigencia
- `plan_id`: Plan asociado (opcional)
- `state`: Estado (`draft`, `active`, `archived`)

> **Nota:** Solo debe existir UN nomenclador válido por combinación de prestadora + plan + fecha de vigencia. La validación debe considerar el rango de fechas (`valid_from`/`valid_to`), no solo el campo `active=True`.

#### Modelo: `medical.nomenclator.practice` (Práctica en Nomenclador)
**Mapeo: Práctica del centro ↔ Código de obra social**

```python
class MedicalNomenclatorPractice(models.Model):
    _name = 'medical.nomenclator.practice'
    _description = 'Práctica en Nomenclador'
    
    # Campos ESENCIALES
    nomenclator_id = fields.Many2one('medical.nomenclator', required=True, ondelete='cascade')
    practice_id = fields.Many2one('medical.practice', 'Práctica', required=True)
    code = fields.Char('Código OS', required=True,
                      help='Código de la práctica en esta obra social')
    price = fields.Monetary('Precio', required=True)
    currency_id = fields.Many2one('res.currency',
                                  default=lambda self: self.env.company.currency_id)
    # Campos opcionales documentados:
    os_description = fields.Char('Descripción original OS')  # texto original del nomenclador
    tax_ids = fields.Many2many('account.tax', string='Impuestos')  # opcional
    agreement_id = fields.Many2one('medical.agreement', 'Convenio')  # opcional
    
    # CONSTRAINTS CLAVE
    _sql_constraints = [
        # Una práctica solo puede estar UNA VEZ en cada nomenclador
        ('unique_practice_per_nomenclator',
         'unique(nomenclator_id, practice_id)',
         'Esta práctica ya existe en este nomenclador!'),
        
        # Un código solo puede usarse UNA VEZ por nomenclador
        # PERO puede repetirse en DIFERENTES nomencladores
        ('unique_code_per_nomenclator',
         'unique(nomenclator_id, code)',
         'Este código ya existe en este nomenclador!')
    ]
```

**Campos futuros opcionales**:
- `requires_authorization`: Requiere autorización
- `coverage_percentage`: % de cobertura
- `copayment`: Copago
- `os_description`: Texto original del nomenclador (para auditoría)
- `tax_ids`: Impuestos aplicables
- `agreement_id`: Convenio específico (si aplica)

> **Nota de auditoría:** Los precios nunca se editan retroactivamente; cualquier actualización debe crear una nueva versión (por vigencia). Se debe mantener histórico y trazabilidad.

---

## 🔑 Explicación de Códigos Duplicados

### ✅ Permitido: Mismo Código en Diferentes Obras Sociales

```
Código "420101" usado por múltiples obras sociales:

┌──────────────────┬──────────┬─────────────────────┬─────────┐
│ Obra Social      │ Código   │ Práctica            │ Precio  │
├──────────────────┼──────────┼─────────────────────┼─────────┤
│ OSDE 310         │ 420101   │ Consulta Cardio     │ $15,000 │ ✅
│ OSDE 210         │ 420101   │ Consulta Cardio     │ $10,000 │ ✅
│ Swiss Medical    │ 420101   │ Consulta Cardio     │ $12,000 │ ✅
│ Galeno           │ 420101   │ Consulta Cardio     │ $11,000 │ ✅
└──────────────────┴──────────┴─────────────────────┴─────────┘

✅ SIN CONFLICTO: Cada código pertenece a un nomenclador diferente
```

### ❌ NO Permitido: Mismo Código en el Mismo Nomenclador

```
┌──────────────────┬──────────┬─────────────────────┬─────────┐
│ Nomenclador      │ Código   │ Práctica            │ Precio  │
├──────────────────┼──────────┼─────────────────────┼─────────┤
│ OSDE 310         │ 420101   │ Consulta Cardio     │ $15,000 │ ✅
│ OSDE 310         │ 420101   │ Consulta Pediatría  │ $12,000 │ ❌ ERROR
└──────────────────┴──────────┴─────────────────────┴─────────┘
                    ↑ Mismo nomenclador + mismo código = CONSTRAINT VIOLATION
```

### Búsqueda Sin Ambigüedad

```python
def get_practice_price(practice_id, prestadora_id, plan_id, date):
    # 1. Buscar nomenclador válido por obra social, plan y fecha
    nomenclator = env['medical.nomenclator'].search([
        ('prestadora_id', '=', prestadora_id),
        ('plan_id', '=', plan_id),
        ('valid_from', '<=', date),
        ('valid_to', '>=', date),
        ('state', '=', 'active'),
    ], limit=1)
    if not nomenclator:
        # Fallback: buscar nomenclador activo sin plan o sin fechas
        nomenclator = env['medical.nomenclator'].search([
            ('prestadora_id', '=', prestadora_id),
            ('state', '=', 'active'),
        ], limit=1)
    if not nomenclator:
        return None
    # 2. Buscar práctica en ese nomenclador
    nom_practice = env['medical.nomenclator.practice'].search([
        ('nomenclator_id', '=', nomenclator.id),
        ('practice_id', '=', practice_id)
    ], limit=1)
    return nom_practice.price if nom_practice else None
```

**Clave**: Siempre se busca en el nomenclador válido por prestadora, plan y fecha. Si no existe, se puede definir un fallback claro. Nunca hay ambigüedad.

---

## 🧮 Motor de Pricing (Regla Única)

El precio de cada práctica médica se resuelve únicamente en función de:

> **práctica + prestadora + plan + fecha + convenio**

El sistema selecciona el nomenclador válido según la combinación de obra social, plan y fecha, y opcionalmente convenio. El precio queda **congelado** en el momento de crear la orden/turno, y solo se re-liquida si el usuario lo solicita explícitamente.

**Importante:** El motor de precios y las reglas de negocio residen en Odoo y en los modelos propios (`medical.nomenclator`, etc.). El estándar FHIR se utiliza solo como modelo conceptual y para exportación/interoperabilidad, **no** como fuente ni motor de precios.

---

## 🔄 Flujo de Trabajo

### 1. Configuración Inicial

```
┌─────────────────────────────────────────────┐
│ 1. CONFIGURAR PRÁCTICAS EN MY CENTER        │
└─────────────────────────────────────────────┘
   │
   ├─→ Crear especialidades médicas
   ├─→ Crear prácticas con códigos internos
   ├─→ Definir duración y recursos
   └─→ Establecer precio base del centro

┌─────────────────────────────────────────────┐
│ 2. CREAR NOMENCLADOR EN OBRA SOCIAL         │
└─────────────────────────────────────────────┘
   │
   ├─→ Seleccionar obra social
   ├─→ Definir nombre y versión
   ├─→ Establecer vigencia
   └─→ Marcar como activo

┌─────────────────────────────────────────────┐
│ 3. IMPORTAR PRÁCTICAS AL NOMENCLADOR        │
└─────────────────────────────────────────────┘
   │
   ├─→ Subir archivo CSV/Excel
   ├─→ Mapear columnas del archivo
   ├─→ Vincular con prácticas del centro
   └─→ Validar e importar
```

### 2. Uso en Operación

```
┌─────────────────────────────────────────────┐
│ PACIENTE SOLICITA TURNO                     │
└─────────────────────────────────────────────┘
   │
   ├─→ Seleccionar práctica médica
   ├─→ Sistema identifica obra social del paciente
   ├─→ Busca práctica en nomenclador activo
   │
   ├─→ ¿Encontrada?
   │   ├─→ SÍ: Calcula precio según nomenclador
   │   │       - Aplica cobertura
   │   │       - Calcula copago
   │   │       - Verifica si requiere autorización
   │   │
   │   └─→ NO: Usa precio base del centro
   │           - Sin cobertura
   │           - Paciente paga 100%
   │
   └─→ Genera orden/turno con montos calculados
```

### 3. Autorización (Sistema Externo)

```
┌─────────────────────────────────────────────┐
│ SI REQUIERE AUTORIZACIÓN                    │
└─────────────────────────────────────────────┘
   │
   ├─→ Usuario gestiona en sistema externo
   ├─→ Obtiene número de operación
   └─→ Registra número en el turno/orden
```

---

## 📁 Estructura de Archivos

### `my_center/models/`
```
medical_practice.py          # NUEVO - Modelo de prácticas médicas
medical_practice_category.py # NUEVO - Categorías de prácticas (opcional)
```

### `my_center/views/`
```
medical_practice_views.xml   # NUEVO - Vistas ABM de prácticas
medical_practice_menu.xml    # NUEVO - Menús
```

### `my_center/data/`
```
medical_practice_data.xml    # NUEVO - Prácticas comunes predefinidas
```

### `my_center/security/`
```
ir.model.access.csv          # ACTUALIZAR - Permisos
```

---

### `medical_prestadora/models/`
```
medical_nomenclator.py                # NUEVO - Modelo nomenclador
medical_nomenclator_practice.py       # NUEVO - Práctica en nomenclador
medical_nomenclator_price_component.py # NUEVO - Componentes de precio (opcional)
```

### `medical_prestadora/views/`
```
medical_nomenclator_views.xml          # NUEVO - Vistas ABM nomenclador
medical_nomenclator_practice_views.xml # NUEVO - Vistas de prácticas
medical_nomenclator_menu.xml           # NUEVO - Menús
```

### `medical_prestadora/wizard/`
```
nomenclator_import_wizard.py           # NUEVO - Wizard de importación
nomenclator_import_wizard_views.xml    # NUEVO - Vista del wizard
```

### `medical_prestadora/security/`
```
ir.model.access.csv                    # ACTUALIZAR - Permisos
```

---

## 🎨 Diseño de Interfaz

### Vista de Prácticas Médicas (`my_center`)

```
┌─────────────────────────────────────────────────────────────┐
│ Prácticas Médicas                                    [+ Crear]│
├─────────────────────────────────────────────────────────────┤
│ 🔍 Buscar...                    [Especialidad ▼] [Estado ▼] │
├──────┬──────────────────────────┬─────────┬─────────┬───────┤
│Código│ Nombre                   │Especial.│Duración │Precio │
├──────┼──────────────────────────┼─────────┼─────────┼───────┤
│CONS01│Consulta Cardiología      │Cardio   │30 min   │$15000 │
│CONS02│Consulta Pediatría        │Pediatría│20 min   │$12000 │
│DIAG01│Electrocardiograma        │Cardio   │15 min   │$8000  │
│LAB001│Hemograma Completo        │Lab      │10 min   │$5000  │
└──────┴──────────────────────────┴─────────┴─────────┴───────┘
```

### Vista de Nomenclador (`medical_prestadora`)

```
┌─────────────────────────────────────────────────────────────┐
│ OSDE 310 - Nomenclador Marzo 2024                           │
├─────────────────────────────────────────────────────────────┤
│ Obra Social: OSDE 310                                        │
│ Versión: 2024.03                                             │
│ Vigencia: 01/03/2024 - 31/08/2024                           │
│ Estado: ● Activo                                             │
├─────────────────────────────────────────────────────────────┤
│ 📋 Prácticas (1,247)                    [Importar] [+ Agregar]│
├──────┬────────────────────┬──────────┬──────────┬───────────┤
│Código│Práctica Centro     │Cód. OSDE │Honorarios│Total      │
├──────┼────────────────────┼──────────┼──────────┼───────────┤
│CONS01│Consulta Cardio     │420101    │$12000    │$15000     │
│CONS02│Consulta Pediatría  │420102    │$9000     │$12000     │
│DIAG01│Electrocardiograma  │310205    │$6000     │$8000      │
└──────┴────────────────────┴──────────┴──────────┴───────────┘
```

---

## 🔌 Integración con HL7 FHIR

### Mapeo a Recursos FHIR

| Modelo Odoo | Recurso FHIR | Propósito |
|-------------|--------------|-----------|
| `medical.practice` | `ActivityDefinition` | Define una actividad clínica |
| `medical.nomenclator` | `CodeSystem` | Sistema de códigos |
| `medical.nomenclator.practice` | `ChargeItemDefinition` | Define ítem facturable |

> **Nota:** FHIR se utiliza únicamente como modelo conceptual y para exportación/interoperabilidad. Todo el pricing y las reglas de negocio viven en Odoo y en los modelos propios.

### Ejemplo de Exportación FHIR

```json
{
  "resourceType": "ActivityDefinition",
  "id": "consulta-cardiologia",
  "status": "active",
  "code": {
    "coding": [
      {
        "system": "http://hospital.com/practices",
        "code": "CONS01",
        "display": "Consulta Cardiología"
      }
    ]
  },
  "timing": {
    "repeat": {
      "duration": 30,
      "durationUnit": "min"
    }
  },
  "participant": [
    {
      "type": "practitioner",
      "role": {
        "coding": [
          {
            "system": "http://snomed.info/sct",
            "code": "17561000",
            "display": "Cardiologist"
          }
        ]
      }
    }
  ]
}
```

---

## 📝 Casos de Uso

### Caso 1: Crear Nueva Práctica

```
Actor: Administrador del Centro
Precondición: Especialidades médicas configuradas

1. Navegar a My Center → Prácticas Médicas
2. Clic en [+ Crear]
3. Completar formulario:
   - Código: CONS01
   - Nombre: Consulta Cardiología
   - Especialidad: Cardiología
   - Duración: 30 minutos
   - Requiere consultorio: Sí
   - Precio base: $15,000
4. Guardar

Resultado: Práctica creada y disponible para nomencladores
```

### Caso 2: Importar Nomenclador

```
Actor: Administrador de Obras Sociales
Precondición: Nomenclador en formato CSV/Excel

1. Navegar a Obras Sociales → [OSDE 310] → Nomencladores
2. Clic en [+ Crear Nomenclador]
3. Completar:
   - Nombre: OSDE 310 - Marzo 2024
   - Versión: 2024.03
   - Vigencia: 01/03/2024 - 31/08/2024
4. Guardar
5. Clic en [Importar Prácticas]
6. Subir archivo CSV
7. Mapear columnas:
   - Columna "CODIGO" → Código en nomenclador
   - Columna "DESCRIPCION" → Descripción
   - Columna "TOTAL" → Precio total
8. Seleccionar práctica del centro para cada fila
9. Clic en [Importar]

Resultado: Nomenclador cargado con todas las prácticas
```

### Caso 3: Calcular Precio en Turno

```
Actor: Recepcionista
Precondición: Paciente con obra social OSDE 310

1. Crear nuevo turno
2. Seleccionar paciente (obra social: OSDE 310)
3. Seleccionar práctica: Consulta Cardiología
4. Sistema automáticamente:
   - Busca práctica en nomenclador activo de OSDE 310
   - Encuentra código 420101
   - Precio: $15,000
   - Cobertura: 100%
   - Copago: $0
   - Requiere autorización: No
5. Muestra al usuario: "Cubierto 100% por OSDE 310"

Resultado: Turno creado con precio correcto
```

---

## 🚀 Roadmap de Desarrollo

Ver archivo: `ROADMAP_NOMENCLADORES.md`

---

## 📚 Referencias

- **HL7 FHIR R4**: https://hl7.org/fhir/R4/
- **ActivityDefinition**: https://hl7.org/fhir/R4/activitydefinition.html
- **CodeSystem**: https://hl7.org/fhir/R4/codesystem.html
- **ChargeItemDefinition**: https://hl7.org/fhir/R4/chargeitemdefinition.html
- **SNOMED CT**: https://www.snomed.org/
- **ICD-10**: https://www.who.int/standards/classifications/classification-of-diseases

---

---

## 🏁 Conclusión / Estado

- **Diseño ajustado para evitar deuda técnica en Odoo**
- **Última actualización**: 7 de junio de 2024
- **Versión**: 1.0
- **Estado**: Diseño aprobado - Listo para desarrollo
