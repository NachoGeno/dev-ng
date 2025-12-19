# Template para Crear Módulo Nuevo

## 📋 Checklist Pre-Creación

Antes de crear el módulo, responder:

- [ ] **Nombre del módulo**: _________________
- [ ] **Propósito**: ¿Qué problema resuelve?
- [ ] **¿Ya existe un módulo similar?**: Sí / No
- [ ] **¿Puede agregarse a módulo existente?**: Sí / No
- [ ] **Dependencias necesarias**: _________________
- [ ] **Modelos nuevos**: _________________
- [ ] **Extensiones de modelos**: _________________
- [ ] **¿Es aplicación independiente?**: Sí / No

---

## 🏗️ Estructura de Archivos

```bash
# Crear estructura básica
mkdir -p nombre_modulo/{models,views,security,static/description}
touch nombre_modulo/__init__.py
touch nombre_modulo/__manifest__.py
touch nombre_modulo/models/__init__.py
touch nombre_modulo/security/ir.model.access.csv
```

---

## 📄 Templates de Archivos

### 1. `__init__.py` (raíz)
```python
# -*- coding: utf-8 -*-
from . import models
```

### 2. `__manifest__.py`
```python
# -*- coding: utf-8 -*-
{
    'name': 'Nombre Descriptivo del Módulo',
    'version': '19.0.1.0.0',
    'category': 'Healthcare',  # o 'Tools', 'Extra Tools', etc.
    'summary': 'Resumen corto de una línea',
    'description': """
        Descripción detallada del módulo.
        
        Funcionalidades:
        - Funcionalidad 1
        - Funcionalidad 2
        - Funcionalidad 3
    """,
    'author': 'Tu Empresa',
    'website': 'https://www.tuempresa.com',
    'license': 'LGPL-3',
    'depends': [
        'base',
        # Agregar dependencias necesarias
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/nombre_modelo_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': True,  # True si es app independiente, False si es extensión
    'auto_install': False,
}
```

### 3. `models/__init__.py`
```python
# -*- coding: utf-8 -*-
from . import nombre_modelo
```

### 4. `models/nombre_modelo.py`
```python
# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class NombreModelo(models.Model):
    _name = 'prefijo.nombre.modelo'
    _description = 'Descripción del Modelo'
    _order = 'name'
    
    # Campos básicos
    name = fields.Char(
        string='Nombre',
        required=True,
        help='Texto de ayuda'
    )
    code = fields.Char(
        string='Código',
        help='Código identificador'
    )
    active = fields.Boolean(
        string='Activo',
        default=True
    )
    
    # Campos relacionales
    # partner_id = fields.Many2one(
    #     'res.partner',
    #     string='Contacto',
    #     ondelete='restrict'
    # )
    
    # Campos computados
    # display_name = fields.Char(
    #     string='Nombre Completo',
    #     compute='_compute_display_name',
    #     store=True
    # )
    
    # Métodos computados
    # @api.depends('name', 'code')
    # def _compute_display_name(self):
    #     for record in self:
    #         record.display_name = f"[{record.code}] {record.name}"
    
    # Validaciones
    # @api.constrains('code')
    # def _check_code(self):
    #     for record in self:
    #         if record.code and len(record.code) < 3:
    #             raise ValidationError('El código debe tener al menos 3 caracteres.')
    
    # Métodos de acción
    # def action_do_something(self):
    #     self.ensure_one()
    #     # Lógica aquí
    #     return True
```

### 5. `views/nombre_modelo_views.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- List View -->
    <record id="nombre_modelo_view_list" model="ir.ui.view">
        <field name="name">prefijo.nombre.modelo.list</field>
        <field name="model">prefijo.nombre.modelo</field>
        <field name="arch" type="xml">
            <list string="Título Lista">
                <field name="name"/>
                <field name="code"/>
                <field name="active" column_invisible="1"/>
            </list>
        </field>
    </record>

    <!-- Form View -->
    <record id="nombre_modelo_view_form" model="ir.ui.view">
        <field name="name">prefijo.nombre.modelo.form</field>
        <field name="model">prefijo.nombre.modelo</field>
        <field name="arch" type="xml">
            <form string="Título Form">
                <sheet>
                    <group>
                        <group>
                            <field name="name"/>
                            <field name="code"/>
                        </group>
                        <group>
                            <field name="active"/>
                        </group>
                    </group>
                </sheet>
            </form>
        </field>
    </record>

    <!-- Action -->
    <record id="nombre_modelo_action" model="ir.actions.act_window">
        <field name="name">Título Acción</field>
        <field name="res_model">prefijo.nombre.modelo</field>
        <field name="view_mode">list,form</field>
        <field name="help" type="html">
            <p class="o_view_nocontent_smiling_face">
                Crear primer registro
            </p>
        </field>
    </record>
</odoo>
```

### 6. `views/menu.xml`
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- Menú raíz (solo si es aplicación independiente) -->
    <menuitem id="menu_nombre_modulo_root"
              name="Nombre Aplicación"
              sequence="50"
              web_icon="nombre_modulo,static/description/icon.png"/>
    
    <!-- Submenú con acción -->
    <menuitem id="menu_nombre_modelo"
              name="Nombre Menú"
              parent="menu_nombre_modulo_root"
              action="nombre_modelo_action"
              sequence="10"/>
    
    <!-- Submenú Configuración -->
    <menuitem id="menu_nombre_modulo_config"
              name="Configuración"
              parent="menu_nombre_modulo_root"
              sequence="90"/>
</odoo>
```

### 7. `security/ir.model.access.csv`
```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_nombre_modelo_user,prefijo.nombre.modelo.user,model_prefijo_nombre_modelo,base.group_user,1,0,0,0
access_nombre_modelo_admin,prefijo.nombre.modelo.admin,model_prefijo_nombre_modelo,base.group_system,1,1,1,1
```

---

## 🎨 Icono

1. Copiar un icono existente o crear uno nuevo
2. Formato: PNG, 256x256px recomendado
3. Ubicación: `static/description/icon.png`

```bash
# Copiar icono de otro módulo
cp ../otro_modulo/static/description/icon.png static/description/
```

---

## 🧪 Testing Inicial

### Checklist de Instalación
- [ ] Crear estructura de carpetas
- [ ] Crear todos los archivos básicos
- [ ] Copiar icono
- [ ] Verificar permisos (755 para carpetas, 644 para archivos)
- [ ] Actualizar lista de aplicaciones en Odoo
- [ ] Instalar módulo
- [ ] Verificar que aparezca en Apps
- [ ] Verificar que aparezca menú en backend
- [ ] Crear registro de prueba
- [ ] Verificar vistas list y form

### Después de Instalación Exitosa
- [ ] Agregar vista search
- [ ] Agregar vistas adicionales (kanban, calendar, etc.)
- [ ] Agregar campos computados
- [ ] Agregar validaciones
- [ ] Agregar métodos de acción
- [ ] Actualizar módulo
- [ ] Documentar en `estructura.md`

---

## 📝 Extensión de Modelos Existentes

### Template para Extender res.partner

```python
# models/res_partner.py
# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ResPartner(models.Model):
    _inherit = 'res.partner'

    # Usar prefijo claro según el dominio
    # Ejemplos: doctor_*, patient_*, employee_*
    
    prefijo_campo1 = fields.Char('Campo 1')
    prefijo_campo2 = fields.Many2one('otro.modelo', string='Campo 2')
```

### Template para Vista de Extensión

```xml
<!-- views/res_partner_extension_views.xml -->
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="view_partner_form_extension" model="ir.ui.view">
        <field name="name">res.partner.form.extension</field>
        <field name="model">res.partner</field>
        <field name="inherit_id" ref="base.view_partner_form"/>
        <field name="arch" type="xml">
            <xpath expr="//notebook" position="inside">
                <page string="Título Pestaña" name="nombre_pestaña"
                      invisible="not campo_booleano">
                    <group>
                        <group string="Sección 1">
                            <field name="prefijo_campo1"/>
                        </group>
                        <group string="Sección 2">
                            <field name="prefijo_campo2"/>
                        </group>
                    </group>
                </page>
            </xpath>
        </field>
    </record>
</odoo>
```

---

## 🔗 Relaciones Entre Modelos

### Many2one (Muchos a Uno)
```python
# En el modelo "hijo"
parent_id = fields.Many2one(
    'modelo.padre',
    string='Padre',
    required=True,
    ondelete='restrict'  # o 'cascade', 'set null'
)
```

### One2many (Uno a Muchos)
```python
# En el modelo "padre"
child_ids = fields.One2many(
    'modelo.hijo',
    'parent_id',  # Campo Many2one en el hijo
    string='Hijos'
)
```

### Many2many (Muchos a Muchos)
```python
# En cualquiera de los dos modelos
related_ids = fields.Many2many(
    'otro.modelo',
    'tabla_relacion',  # Nombre de tabla intermedia
    'este_modelo_id',  # Columna para este modelo
    'otro_modelo_id',  # Columna para otro modelo
    string='Relacionados'
)
```

---

## 🚀 Comandos Útiles

```bash
# Actualizar módulo vía CLI
/path/to/venv/bin/python3 /path/to/odoo-bin \
  -c /path/to/odoo.conf \
  -d nombre_base_datos \
  -u nombre_modulo \
  --stop-after-init

# Verificar sintaxis Python
python3 -m py_compile models/*.py

# Verificar sintaxis XML
xmllint --noout views/*.xml

# Buscar referencias a un modelo
grep -r "nombre.modelo" ../
```

---

## 📚 Referencias

- Ver `GUIA_DESAROLLO_MODULO_ODOO_19.MD` para guía completa
- Ver `ODOO_19_VISTAS_PROBLEMAS.md` para troubleshooting
- Ver `ARQUITECTURA_MODULAR.md` para principios de diseño
- Ver `../estructura.md` para arquitectura del sistema

---

**Última actualización**: 19 de diciembre de 2025
