# 📚 MÓDULO EXTRANET - DOCUMENTACIÓN TÉCNICA

## 🎯 Propósito del Módulo

El módulo `extranet` es la **FUNDACIÓN** de todo el sistema de portales personalizados. No contiene funcionalidades específicas de ningún rol, solo la **infraestructura común** que todos los módulos hijos necesitan.

---

## 📁 Estructura del Módulo

```
extranet/
├── __init__.py                    # Importa models
├── __manifest__.py                # Configuración del módulo
├── models/
│   ├── __init__.py               # Importa res_partner
│   └── res_partner.py            # ⭐ CAMPOS BASE
└── views/
    ├── menu_root.xml             # ⭐ MENÚ RAÍZ
    ├── res_partner_views.xml     # ⭐ FORMULARIO COMÚN
    └── portal_layout.xml         # ⭐ LÓGICA DE PORTALES
```

---

## 🔧 Componentes Principales

### 1. **Configuración (`__manifest__.py`)**

#### Dependencias
```python
'depends': ['base', 'contacts', 'portal', 'l10n_ar']
```

**¿Por qué estas dependencias?**
- `base` → Core de Odoo (obligatorio)
- `contacts` → Modelo `res.partner` (contactos/usuarios)
- `portal` → Sistema de portales de Odoo
- `l10n_ar` → Localización Argentina (para DNI)

#### Archivos de Datos
```python
'data': [
    'views/menu_root.xml',           # Menú principal
    'views/res_partner_views.xml',   # Formulario
    'views/portal_layout.xml',       # Portales
]
```
**Importante:** Se cargan en este orden al instalar el módulo.

---

### 2. **Modelo Base (`models/res_partner.py`)**

#### Extensión del Modelo
```python
class ResPartner(models.Model):
    _inherit = 'res.partner'  # Extiende el modelo de contactos de Odoo
```

**¿Qué hace `_inherit`?**
- No crea un modelo nuevo
- Agrega campos al modelo existente `res.partner`
- Todos los contactos de Odoo ahora tienen estos campos

#### Campos Definidos

##### A. Flags de Rol (Marcadores)
```python
is_patient = fields.Boolean('Es Paciente', default=False)
is_doctor = fields.Boolean('Es Médico', default=False)
is_administrative = fields.Boolean('Es Administrativo', default=False)
```

**Propósito:** Marcar qué tipo de usuario es cada contacto.

**Características:**
- Un contacto puede tener **múltiples roles** simultáneamente
- Ejemplos válidos:
  - Solo paciente
  - Médico + Paciente
  - Los 3 roles a la vez

##### B. Control de Portal
```python
enable_portal_go = fields.Boolean(
    'Habilitar Portal GO', 
    default=False,
    help="Habilita la redirección a los portales personalizados"
)
```

**Propósito:** Decidir si el usuario ve el portal personalizado o el portal estándar de Odoo.

**Comportamiento:**
- `True` → Portal personalizado (Paciente/Médico/Admin)
- `False` → Portal estándar de Odoo (para proveedores, clientes normales, etc.)

#### Método Helper

```python
def get_portal_url(self):
    """Retorna la URL del portal según el rol del usuario"""
    if self.is_doctor:
        return '/my/doctor/home'
    elif self.is_administrative:
        return '/my/admin/home'
    elif self.is_patient:
        return '/my/patient/home'
    return '/my/home'
```

**Propósito:** Método reutilizable para obtener la URL correcta del portal.

**Prioridad de roles:**
1. Doctor (mayor prioridad)
2. Administrativo
3. Paciente
4. Portal estándar (si no tiene ningún rol)

---

### 3. **Menú Principal (`views/menu_root.xml`)**

```xml
<menuitem 
    id="menu_extranet_root"
    name="ExtraNet"
    sequence="10"
    web_icon="extranet,static/description/icon.png"/>
```

**Función:**
- Crea el menú principal "ExtraNet" en la barra superior de Odoo
- `id="menu_extranet_root"` → Los módulos hijos lo usan como `parent`
- `sequence="10"` → Aparece al principio (números bajos = más a la izquierda)

**Resultado visual:**
```
[ExtraNet] [Ventas] [Compras] [Inventario] ...
    ├─ Pacientes      (agregado por extranet_patient)
    ├─ Médicos        (agregado por extranet_doctor)
    └─ Administrativos (agregado por extranet_admin)
```

---

### 4. **Formulario Común (`views/res_partner_views.xml`)**

#### Configuración Base
```xml
<record id="view_partner_extranet_form" model="ir.ui.view">
    <field name="inherit_id" ref="base.view_partner_form"/>
    <field name="mode">primary</field>
    <field name="priority">50</field>
```

**¿Qué hace `mode="primary"`?**
- Crea una vista **alternativa** del formulario de contactos
- No modifica el formulario estándar de Odoo
- Los módulos hijos la usan como formulario específico

#### Modificaciones Implementadas

##### A. Agregar Checkboxes de Roles
```xml
<div name="button_box" position="before">
    <group>
        <group>
            <field name="is_patient"/>
            <field name="is_doctor"/>
            <field name="is_administrative"/>
        </group>
    </group>
</div>
```

##### B. Ocultar Campos Innecesarios
```xml
<field name="company_type" position="attributes">
    <attribute name="invisible">1</attribute>
</field>
```

**Campos ocultos:**
- `company_type` (Tipo de compañía)
- `parent_id` (Compañía padre)
- `function` (Puesto de trabajo)
- `website` (Sitio web)

##### C. Ocultar Pestañas
```xml
<page name="sales_purchases" position="attributes">
    <attribute name="invisible">1</attribute>
</page>
```

**Pestañas ocultas:**
- `sales_purchases` (Ventas y Compras)
- `accounting` (Contabilidad)
- `internal_notes` (Notas Internas)
- `geo_location` (Geolocalización)

##### D. Personalizar Campo VAT
```xml
<xpath expr="//field[@name='vat']" position="attributes">
    <attribute name="string">DNI / Identificación</attribute>
    <attribute name="placeholder">Ingrese DNI</attribute>
</xpath>
```

**Cambio:** Renombra "VAT" a "DNI / Identificación" (más apropiado para Argentina)

##### E. Agregar Pestaña "Accesos"
```xml
<notebook position="inside">
    <page string="Accesos" name="access_rights">
        <group>
            <field name="enable_portal_go"/>
        </group>
    </page>
</notebook>
```

##### F. Forzar Botones de Acción
```xml
<xpath expr="//sheet" position="before">
    <header></header>
</xpath>
```

**Propósito:** Header vacío asegura que aparezcan los botones Guardar/Descartar

---

### 5. **Lógica de Portales (`views/portal_layout.xml`)**

Este es el archivo **MÁS IMPORTANTE** para entender cómo funcionan los portales personalizados.

#### A. Template Base (Reutilizable)

```xml
<template id="portal_layout_base" name="Portal ExtraNet Base Layout">
    <t t-call="portal.portal_layout">
        <t t-set="additional_title" t-value="'Portal GO'"/>
        <div class="container mt-4">
            <t t-raw="0"/>
        </div>
    </t>
</template>
```

**Propósito:** Layout reutilizable para futuras páginas de portal.

**Uso:** Los módulos hijos pueden llamar este template para mantener consistencia visual.

#### B. Lógica de Redirección (CORE)

```xml
<template id="portal_my_home_extranet" inherit_id="portal.portal_my_home" priority="100">
```

**Configuración:**
- Hereda el template del portal home de Odoo (`/my`)
- `priority="100"` → Se ejecuta antes que otros módulos

##### Paso 1: Insertar Contenido Personalizado

```xml
<xpath expr="//div[hasclass('o_portal_docs')]" position="before">
    <t t-if="user_id.partner_id.enable_portal_go">
        <div id="extranet_portal_content">
            <!-- Médicos -->
            <t t-if="user_id.partner_id.is_doctor">
                <t t-call="extranet_doctor.portal_doctor_home"/>
            </t>
            <!-- Administrativos -->
            <t t-elif="user_id.partner_id.is_administrative">
                <t t-call="extranet_admin.portal_admin_home"/>
            </t>
            <!-- Pacientes -->
            <t t-elif="user_id.partner_id.is_patient">
                <t t-call="extranet_patient.portal_patient_home"/>
            </t>
        </div>
    </t>
</xpath>
```

**Flujo de decisión:**
1. Verifica si `enable_portal_go = True`
2. Revisa el rol del usuario (prioridad: Doctor > Admin > Paciente)
3. Llama al template correspondiente del módulo hijo
4. El contenido se inserta **antes** de los documentos estándar

##### Paso 2: Ocultar Documentos Estándar

```xml
<xpath expr="//div[hasclass('o_portal_docs')]" position="attributes">
    <attribute name="t-if">not user_id.partner_id.enable_portal_go</attribute>
</xpath>
```

**Lógica:** 
- Solo muestra documentos estándar si `enable_portal_go = False`
- Usuarios con Portal GO no ven pedidos/facturas estándar

##### Paso 3: Ocultar Footer

```xml
<xpath expr="." position="inside">
    <style>
        #footer, .o_footer, footer {
            display: none !important;
        }
    </style>
</xpath>
```

**Propósito:** Limpia la interfaz del portal personalizado

---

## 🏗️ Arquitectura y Diseño

### Separación de Responsabilidades

| Componente | Responsabilidad | Ubicación |
|------------|----------------|-----------|
| **Campos Base** | Solo definición (sin lógica de negocio) | `models/res_partner.py` |
| **Formulario** | UI común para todos los roles | `views/res_partner_views.xml` |
| **Portal Layout** | Orquestación (decide qué mostrar) | `views/portal_layout.xml` |
| **Menú Root** | Punto de entrada para submenús | `views/menu_root.xml` |

### Principios de Diseño

#### 1. **Single Responsibility Principle**
- Cada archivo tiene una responsabilidad clara
- El módulo base NO contiene lógica de negocio específica de roles

#### 2. **Open/Closed Principle**
- Abierto para extensión (módulos hijos)
- Cerrado para modificación (no se toca para agregar roles)

#### 3. **Dependency Inversion**
- El módulo base define interfaces (campos, templates)
- Los módulos hijos implementan la funcionalidad específica

---

## 🔗 Relación con Módulos Hijos

### Módulos Dependientes

```
extranet (BASE)
    ├── extranet_patient    (depende de extranet)
    ├── extranet_doctor     (depende de extranet)
    └── extranet_admin      (depende de extranet)
```

### Flujo de Datos

```
Usuario accede a /my
    ↓
portal_layout.xml verifica enable_portal_go
    ↓
Si TRUE → Verifica rol (is_doctor, is_administrative, is_patient)
    ↓
Llama template del módulo hijo correspondiente
    ↓
Módulo hijo renderiza su portal específico
```

### Puntos de Extensión

Los módulos hijos pueden:

1. **Agregar campos específicos** al modelo `res.partner`
2. **Crear sus propios menús** usando `parent="extranet.menu_extranet_root"`
3. **Definir templates de portal** que serán llamados por `portal_layout.xml`
4. **Usar el formulario común** referenciando `extranet.view_partner_extranet_form`

---

## ✅ Ventajas de esta Arquitectura

### Mantenibilidad
- ✅ Código separado por responsabilidad
- ✅ Cambios en la base afectan a todos por igual
- ✅ Fácil identificar dónde hacer modificaciones

### Escalabilidad
- ✅ Agregar nuevos roles es trivial (nuevo módulo hijo)
- ✅ No hay límite de roles simultáneos
- ✅ Cada rol puede crecer independientemente

### Reutilización
- ✅ Formulario y campos compartidos
- ✅ Layout de portal común
- ✅ Métodos helper disponibles para todos

### Testing
- ✅ Módulos independientes = tests aislados
- ✅ Fácil mockear dependencias
- ✅ CI/CD más eficiente

### Desarrollo Paralelo
- ✅ Equipos pueden trabajar en roles diferentes sin conflictos
- ✅ Despliegues independientes por módulo
- ✅ Rollback granular

---

## 🚀 Casos de Uso

### Crear un Nuevo Rol

**Ejemplo: Agregar rol "Enfermero"**

1. Crear módulo `extranet_nurse`
2. Agregar campo `is_nurse` en `models/res_partner.py`
3. Actualizar `get_portal_url()` en extranet base
4. Crear template `portal_nurse_home` en extranet_nurse
5. Actualizar `portal_layout.xml` para incluir el nuevo rol

### Usuario con Múltiples Roles

**Ejemplo: Médico que también es Paciente**

```python
partner.is_doctor = True
partner.is_patient = True
partner.enable_portal_go = True
```

**Resultado:** Ve el portal de **Médico** (por prioridad)

### Usuario Estándar (Proveedor)

```python
partner.is_patient = False
partner.is_doctor = False
partner.is_administrative = False
partner.enable_portal_go = False
```

**Resultado:** Ve el portal estándar de Odoo con pedidos/facturas

---

## 📝 Notas de Implementación

### Prioridad de Roles

La prioridad está definida en `portal_layout.xml`:
1. **Doctor** (mayor prioridad)
2. **Administrativo**
3. **Paciente** (menor prioridad)

**Razón:** Un médico administrativo debe ver herramientas médicas primero.

### Compatibilidad Odoo 19

- ✅ Usa `view_mode='list'` en lugar de `'tree'`
- ✅ Compatible con nuevo sistema de vistas
- ✅ Sigue convenciones de Odoo 19

### Seguridad

**Pendiente:** Implementar `security/ir.model.access.csv` para:
- Restringir acceso a campos sensibles
- Definir permisos por rol
- Implementar record rules

---

## 🔄 Historial de Cambios

### v19.0.1.0.0 (Refactorización)
- ✅ Separación en módulos independientes
- ✅ Eliminación de código monolítico
- ✅ Implementación de arquitectura modular
- ✅ Documentación completa

### Versión Anterior (Monolítica)
- ❌ Todo mezclado en un solo módulo
- ❌ Difícil mantenimiento
- ❌ Código duplicado

---

## 📚 Referencias

- [Odoo Documentation - Models](https://www.odoo.com/documentation/19.0/developer/reference/backend/orm.html)
- [Odoo Documentation - Views](https://www.odoo.com/documentation/19.0/developer/reference/backend/views.html)
- [Odoo Documentation - QWeb](https://www.odoo.com/documentation/19.0/developer/reference/frontend/qweb.html)

---

## 👥 Soporte

Para preguntas o problemas:
1. Revisar esta documentación
2. Consultar logs de Odoo: `/home/go/apps/develop/odoo/dev-mtg/odoo.log`
3. Verificar módulos instalados en Aplicaciones

---

**Última actualización:** Diciembre 2025  
**Versión del módulo:** 19.0.1.0.0  
**Autor:** User
