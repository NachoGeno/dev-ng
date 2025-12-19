# Problemas Comunes con Vistas en Odoo 19

## Problema: Vista Search No Disponible

### Error
```
ParseError: Vista no disponible medical.prestadora.search definición en medical_prestadora/views/medical_prestadora_views.xml
```

### Causa
En Odoo 19, las vistas `search` pueden causar errores durante la instalación/actualización si:
1. El módulo tiene errores previos en caché
2. La vista search se referencia antes de ser creada
3. Hay problemas de sintaxis sutiles en el XML

### Solución
**Instalar módulos SIN vistas search inicialmente:**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- List View -->
    <record id="model_view_list" model="ir.ui.view">
        <field name="name">model.name.list</field>
        <field name="model">model.name</field>
        <field name="arch" type="xml">
            <list string="Título Lista">
                <field name="name"/>
            </list>
        </field>
    </record>

    <!-- Form View -->
    <record id="model_view_form" model="ir.ui.view">
        <field name="name">model.name.form</field>
        <field name="model">model.name</field>
        <field name="arch" type="xml">
            <form string="Título Form">
                <sheet>
                    <field name="name"/>
                </sheet>
            </form>
        </field>
    </record>

    <!-- Action SIN search_view_id -->
    <record id="model_action" model="ir.actions.act_window">
        <field name="name">Título</field>
        <field name="res_model">model.name</field>
        <field name="view_mode">list,form</field>
    </record>
</odoo>
```

**Después de instalar, agregar la vista search en una actualización:**

```xml
    <!-- Search View - Agregar DESPUÉS de instalar -->
    <record id="model_view_search" model="ir.ui.view">
        <field name="name">model.name.search</field>
        <field name="model">model.name</field>
        <field name="arch" type="xml">
            <search string="Buscar">
                <field name="name"/>
                <filter name="active" string="Activos" domain="[('active', '=', True)]"/>
            </search>
        </field>
    </record>
```

## Cambios Importantes en Odoo 19

### 1. tree → list
```xml
<!-- INCORRECTO en Odoo 19 -->
<tree>
    <field name="name"/>
</tree>

<!-- CORRECTO en Odoo 19 -->
<list string="Título">
    <field name="name"/>
</list>
```

### 2. Atributo string es OBLIGATORIO
```xml
<!-- INCORRECTO -->
<list>
    <field name="name"/>
</list>

<!-- CORRECTO -->
<list string="Lista de Registros">
    <field name="name"/>
</list>
```

### 3. IDs de vistas deben ser consistentes
```xml
<!-- Cambiar de _tree a _list -->
<record id="model_view_list" model="ir.ui.view">
    <field name="name">model.name.list</field>
    ...
</record>
```

### 4. view_mode usa list
```xml
<field name="view_mode">list,form,kanban</field>
```

## Estrategia de Instalación Segura

1. **Crear módulo mínimo:**
   - `__manifest__.py`
   - `models/` con modelo básico
   - `security/ir.model.access.csv`
   - `views/` con list y form SOLAMENTE

2. **Instalar y verificar**

3. **Agregar vistas adicionales:**
   - search
   - kanban
   - calendar
   - graph/pivot

4. **Actualizar módulo**

## Checklist Pre-Instalación

- [ ] Todas las vistas `<tree>` cambiadas a `<list>`
- [ ] Todas las vistas tienen atributo `string="..."`
- [ ] `view_mode` usa `list` en lugar de `tree`
- [ ] IDs de vistas son consistentes (_list no _tree)
- [ ] Vista search NO referenciada en primera instalación
- [ ] Icono existe en `static/description/icon.png`
- [ ] Archivo de seguridad existe y es válido

## Notas
- Odoo 19 es más estricto con la sintaxis XML
- Los errores de caché son comunes - a veces hay que desinstalar completamente
- Las vistas search son particularmente problemáticas en primera instalación
