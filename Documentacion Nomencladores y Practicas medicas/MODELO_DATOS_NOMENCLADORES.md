# Especificación de Modelos de Datos - Nomencladores

## 📊 Diagrama de Relaciones (SIMPLIFICADO)

```
┌─────────────────────────┐
│  medical.specialty      │
│  (my_center)            │
│─────────────────────────│
│ • name                  │
│ • code                  │
└───────────┬─────────────┘
            │
            │ Many2one
            │
┌───────────▼─────────────┐         ┌─────────────────────────┐
│  medical.practice       │         │  product.template       │
│  (my_center)            │         │  (Odoo core)            │
│─────────────────────────│         │─────────────────────────│
│ • code (unique)         │────────>│ • type = 'service'      │
│ • name                  │ Many2one│                         │
│ • specialty_id          │         │                         │
│ • product_tmpl_id       │         └─────────────────────────┘
│ • active                │
└───────────┬─────────────┘
            │
            │ Many2one
            │
┌───────────▼─────────────────────────────────┐
│  medical.nomenclator.practice               │
│  (medical_prestadora)                       │
│─────────────────────────────────────────────│
│ • nomenclator_id (Many2one)                 │
│ • practice_id (Many2one)                    │
│ • code (código en nomenclador)              │
│ • price                                     │
│ • currency_id                               │
│                                             │
│ CONSTRAINT: unique(nomenclator_id, code)    │
│ CONSTRAINT: unique(nomenclator_id, practice)│
└─────────────┬───────────────────────────────┘
              │
              │ Many2one
              │
┌─────────────▼───────────┐
│  medical.nomenclator    │
│  (medical_prestadora)   │
│─────────────────────────│
│ • name                  │
│ • prestadora_id         │
│ • active                │
└─────────────┬───────────┘
              │
              │ Many2one
              │
┌─────────────▼───────────┐
│  medical.prestadora     │
│  (medical_prestadora)   │
│─────────────────────────│
│ • name                  │
│ • rnos                  │
│ • type                  │
└─────────────────────────┘

Note: `product.product` se genera automáticamente si no hay variantes.
```

---

## 📝 Especificación Detallada de Modelos

### 1. `medical.practice` (my_center)

#### Descripción
Catálogo clínico maestro de prácticas médicas que ofrece el centro. No contiene información de precios ni autorizaciones, que se gestionan en el nomenclador.

#### Campos ESENCIALES

| Campo | Tipo | Requerido | Descripción | Ejemplo |
|-------|------|-----------|-------------|---------|
| `code` | Char | Sí | Código interno único | `CONS01` |
| `name` | Char | Sí | Nombre de la práctica | `Consulta Cardiología` |
| `specialty_id` | Many2one | No | Especialidad médica | `→ medical.specialty` |
| `product_tmpl_id` | Many2one | Sí | Plantilla de producto para facturación | `→ product.template` (type='service') |
| `active` | Boolean | No | Activo | `True` |

#### Campos OPCIONALES (agregar según necesidad futura)

| Campo | Tipo | Descripción | Ejemplo |
|-------|------|-------------|---------|  
| `duration` | Integer | Duración en minutos | `30` |
| `description` | Text | Descripción detallada | `Consulta con cardiólogo...` |
| `snomed_code` | Char | Código SNOMED CT | `310611001` |
| `icd10_code` | Char | Código ICD-10 | `Z00.0` |
| **`status`** | Selection | Estado clínico (no comercial) | `draft`, `active`, `retired` |

#### Selections

**kind**:
- `procedure`: Procedimiento
- `diagnostic`: Diagnóstico
- `consultation`: Consulta
- `therapy`: Terapia
- `surgery`: Cirugía
- `laboratory`: Laboratorio
- `imaging`: Imagenología
- `other`: Otro

**category**:
- `preventive`: Preventiva
- `diagnostic`: Diagnóstica
- `therapeutic`: Terapéutica
- `rehabilitative`: Rehabilitación
- `palliative`: Paliativa

**status**:
- `draft`: Borrador
- `active`: Activa
- `retired`: Retirada

#### Constraints
```python
_sql_constraints = [
    ('code_unique', 'unique(code)', 'El código de práctica debe ser único!')
]
```

#### Métodos Importantes
```python
def get_price_for_prestadora(self, prestadora_id):
    """
    Obtiene el precio según nomenclador de la obra social
    Nota: Este método delega al motor de pricing (nomenclador) y no resuelve precios directamente.
    """
    
def check_coverage(self, prestadora_id):
    """Verifica si está cubierta por la obra social"""
    
def get_active_nomenclator_practice(self, prestadora_id):
    """Obtiene la práctica del nomenclador activo"""
```

---

### 2. `medical.nomenclator` (medical_prestadora)

#### Descripción
Representa un set tarifario por prestadora/plan y vigencia. Es la fuente de verdad para precios, autorizaciones y vigencias.

#### Campos

| Campo | Tipo | Requerido | Descripción | Ejemplo |
|-------|------|-----------|-------------|---------|
| `name` | Char | Sí | Nombre del nomenclador | `OSDE 310 - Marzo 2024` |
| `code` | Char | Sí | Código único | `OSDE310-202403` |
| `prestadora_id` | Many2one | Sí | Obra social | `→ medical.prestadora` |
| `version` | Char | No | Versión | `2024.03` |
| `publisher` | Char | No | Publicador | `OSDE` |
| `date` | Date | No | Fecha de publicación | `2024-03-01` |
| `valid_from` | Date | No | Vigencia desde (fuente de verdad) | `2024-03-01` |
| `valid_to` | Date | No | Vigencia hasta (fuente de verdad) | `2024-08-31` |
| `description` | Text | No | Descripción | `Nomenclador actualizado...` |
| `status` | Selection | Sí | Estado (fuente de verdad) | `draft`, `active`, `retired` |
| `is_default` | Boolean | No | Por defecto (fallback) | `True` |
| `active` | Boolean | No | Activo (solo para archivado técnico) | `True` |
| `practice_ids` | One2many | No | Ítems tarifados | `→ medical.nomenclator.practice` |
| `practice_count` | Integer | Computed | Cantidad de prácticas | `1247` |

#### Selections

**status**:
- `draft`: Borrador
- `active`: Activo
- `retired`: Retirado

#### Reglas y Validaciones

- Solo puede existir un nomenclador válido por combinación de prestadora, plan y fecha (definida por `status` + `valid_from`/`valid_to`).
- El campo `active` se usa exclusivamente para archivado técnico y no afecta la vigencia real.
- `is_default` sirve solo como fallback cuando no se encuentra un nomenclador vigente para una fecha dada.

#### Constraints
```python
_sql_constraints = [
    ('code_unique', 'unique(code)', 'El código de nomenclador debe ser único!'),
    ('one_default_per_prestadora', 
     'unique(prestadora_id, is_default) WHERE is_default = true',
     'Solo puede haber un nomenclador por defecto por obra social!')
]
```

#### Métodos Importantes
```python
def set_as_default(self):
    """Marca este nomenclador como predeterminado"""
    
def duplicate_nomenclator(self, new_version):
    """Duplica el nomenclador con nueva versión"""
    
def is_valid_on_date(self, date):
    """Verifica si el nomenclador está vigente en una fecha"""
    
def get_practice_by_code(self, code):
    """Busca un ítem tarifado por su código en el nomenclador"""
```

---

### 3. `medical.nomenclator.practice` (medical_prestadora)

#### Descripción
Ítem tarifado que representa la práctica clínica en el contexto del nomenclador, con sus precios, autorizaciones y vigencias específicas.

#### Campos

| Campo | Tipo | Requerido | Descripción | Ejemplo |
|-------|------|-----------|-------------|---------|
| `nomenclator_id` | Many2one | Sí | Nomenclador | `→ medical.nomenclator` |
| `practice_id` | Many2one | Sí | Práctica clínica | `→ medical.practice` |
| `code` | Char | Sí | Código en nomenclador | `420101` |
| `os_description` | Text | No | Descripción según obra social | `Consulta Especialista...` |
| `base_price` | Monetary | No | Precio base (opcional, depende del convenio) | `10000.00` |
| `honorarios_especialista` | Monetary | No | Honorarios especialista (opcional) | `12000.00` |
| `honorarios_ayudante` | Monetary | No | Honorarios ayudante (opcional) | `3000.00` |
| `gastos` | Monetary | No | Gastos asociados (opcional) | `2000.00` |
| `anestesia` | Monetary | No | Costo anestesia (opcional) | `5000.00` |
| `total` | Monetary | Computed | Total calculado (snapshot, no recalcula retroactivamente) | `15000.00` |
| `currency_id` | Many2one | No | Moneda | `→ res.currency` |
| `coverage_percentage` | Float | No | % de cobertura | `100.0` |
| `copayment` | Monetary | No | Copago fijo | `0.00` |
| `requires_authorization` | Boolean | No | Requiere autorización | `False` |
| `max_quantity` | Integer | No | Cantidad máxima | `12` |
| `period_days` | Integer | No | Período en días | `365` |
| `valid_from` | Date | No | Válido desde (overridea vigencia del nomenclador) | `2024-03-01` |
| `valid_to` | Date | No | Válido hasta (overridea vigencia del nomenclador) | `2024-08-31` |
| `notes` | Text | No | Notas adicionales | `Requiere orden médica` |
| `active` | Boolean | No | Activo | `True` |

#### Campos Computados

**total**:
```python
@api.depends('base_price', 'honorarios_especialista', 'honorarios_ayudante', 
             'gastos', 'anestesia')
def _compute_total(self):
    for record in self:
        record.total = (
            (record.base_price or 0) +
            (record.honorarios_especialista or 0) +
            (record.honorarios_ayudante or 0) +
            (record.gastos or 0) +
            (record.anestesia or 0)
        )
```

#### Constraints
```python
_sql_constraints = [
    ('unique_practice_per_nomenclator',
     'unique(nomenclator_id, practice_id)',
     'Una práctica solo puede estar una vez en cada nomenclador!'),
    ('unique_code_per_nomenclator',
     'unique(nomenclator_id, code)',
     'El código debe ser único dentro del nomenclador!')
]
```

#### Métodos Importantes
```python
def calculate_patient_cost(self):
    """Calcula el costo para el paciente (copago + no cubierto)"""
    
def check_authorization_required(self):
    """Verifica si requiere autorización"""
    
def is_valid_on_date(self, date):
    """Verifica si el ítem tarifado está vigente en una fecha"""
    
def get_price_components(self):
    """Retorna diccionario con componentes de precio"""
```

---

## 🔗 Relaciones entre Modelos

### Relación 1: Practice → Nomenclator Practice
**Tipo**: One2many  
**Campo**: `nomenclator_practice_ids`  
**Uso**: Ver en qué nomencladores está un ítem tarifado para la práctica clínica

```python
# En medical.practice
nomenclator_practice_ids = fields.One2many(
    'medical.nomenclator.practice',
    'practice_id',
    string='En Nomencladores'
)
```

### Relación 2: Nomenclator → Nomenclator Practice
**Tipo**: One2many  
**Campo**: `practice_ids`  
**Uso**: Ver todos los ítems tarifados de un nomenclador

```python
# En medical.nomenclator
practice_ids = fields.One2many(
    'medical.nomenclator.practice',
    'nomenclator_id',
    string='Ítems Tarifados'
)
```

### Relación 3: Prestadora → Nomenclator
**Tipo**: One2many  
**Campo**: `nomenclator_ids`  
**Uso**: Ver todos los nomencladores de una obra social

```python
# En medical.prestadora
nomenclator_ids = fields.One2many(
    'medical.nomenclator',
    'prestadora_id',
    string='Nomencladores'
)
```

---

## 📋 Índices Recomendados

```sql
-- Búsqueda rápida de prácticas por código
CREATE INDEX idx_practice_code ON medical_practice(code);

-- Búsqueda de prácticas activas
CREATE INDEX idx_practice_active_status ON medical_practice(active, status);

-- Búsqueda de nomencladores vigentes
CREATE INDEX idx_nomenclator_dates ON medical_nomenclator(valid_from, valid_to, active);

-- Búsqueda de prácticas en nomenclador por código
CREATE INDEX idx_nom_practice_code ON medical_nomenclator_practice(nomenclator_id, code);

-- Búsqueda de prácticas por obra social
CREATE INDEX idx_nom_practice_prestadora ON medical_nomenclator_practice(nomenclator_id, practice_id);
```

---

## 🎯 Casos de Uso de Datos

### Caso 1: Buscar precio de una práctica para un paciente

```python
def get_practice_price(practice_id, prestadora_id, plan_id, date=None):
    """
    Obtiene el precio de un ítem tarifado según la obra social, plan y fecha del paciente.
    """
    if not date:
        date = fields.Date.today()
    
    # Buscar nomenclador vigente para prestadora y plan en la fecha
    nomenclator = env['medical.nomenclator'].search([
        ('prestadora_id', '=', prestadora_id),
        ('status', '=', 'active'),
        ('valid_from', '<=', date),
        '|',
        ('valid_to', '=', False),
        ('valid_to', '>=', date)
    ], limit=1, order='is_default desc, date desc')
    
    if not nomenclator:
        # No hay nomenclador vigente, no es facturable
        raise ValueError('No existe nomenclador vigente para la prestadora y fecha indicada.')
    
    # Buscar ítem tarifado en nomenclador para la práctica
    nom_practice = env['medical.nomenclator.practice'].search([
        ('nomenclator_id', '=', nomenclator.id),
        ('practice_id', '=', practice_id),
        ('active', '=', True),
        '|',
        ('valid_from', '=', False),
        ('valid_from', '<=', date),
        '|',
        ('valid_to', '=', False),
        ('valid_to', '>=', date)
    ], limit=1)
    
    if not nom_practice:
        # Ítem no está tarifado en nomenclador
        raise ValueError('La práctica no está tarifada en el nomenclador vigente.')
    
    # Calcular costos
    covered = nom_practice.total * (nom_practice.coverage_percentage / 100)
    patient_cost = nom_practice.total - covered + nom_practice.copayment
    
    return {
        'price': nom_practice.total,
        'coverage': covered,
        'copayment': patient_cost,
        'requires_auth': nom_practice.requires_authorization,
        'nomenclator': nomenclator.name,
        'code': nom_practice.code
    }
```

### Caso 2: Importar nomenclador desde CSV

```python
def import_nomenclator_from_csv(nomenclator_id, file_data, mapping):
    """
    Importa ítems tarifados al nomenclador desde archivo CSV.
    Nota: No se importan prácticas clínicas automáticamente. Se requiere mapeo explícito práctica ↔ código.
    Las importaciones generan logs de auditoría y no sobrescriben históricos.
    
    mapping = {
        'code': 'CODIGO',
        'os_description': 'DESCRIPCION',
        'total': 'TOTAL',
        'honorarios_especialista': 'HONESP',
        # ...
    }
    """
    import csv
    import io
    
    nomenclator = env['medical.nomenclator'].browse(nomenclator_id)
    
    # Leer CSV
    csv_file = io.StringIO(file_data.decode('utf-8'))
    reader = csv.DictReader(csv_file)
    
    created = 0
    errors = []
    
    for row in reader:
        try:
            # Extraer datos según mapeo
            vals = {}
            for field, column in mapping.items():
                if column in row:
                    vals[field] = row[column]
            
            # Validar existencia de práctica clínica vinculada
            practice = env['medical.practice'].search([
                ('code', '=', vals.get('code'))
            ], limit=1)
            
            if not practice:
                raise ValueError(f"Práctica clínica con código {vals.get('code')} no encontrada. Importación abortada para esta fila.")
            
            # Crear ítem tarifado en nomenclador
            env['medical.nomenclator.practice'].create({
                'nomenclator_id': nomenclator.id,
                'practice_id': practice.id,
                **vals
            })
            
            created += 1
            
        except Exception as e:
            errors.append({
                'row': row,
                'error': str(e)
            })
    
    return {
        'created': created,
        'errors': errors
    }
```

---

**Última actualización**: 22 de diciembre de 2024  
**Versión**: 1.0  
**Estado**: Modelo alineado con arquitectura sin deuda técnica
