# Guía para Crear un Módulo Básico en Odoo 19

Esta guía describe los pasos esenciales y la estructura necesaria para crear un nuevo módulo en Odoo 19 desde cero, con mejores prácticas aprendidas del desarrollo real.

## 🎯 Principios de Diseño

### Modularidad y Separación de Responsabilidades
- **Un módulo, una responsabilidad**: Cada módulo debe tener un propósito claro y específico
- **Evitar redundancia**: No crear módulos que solo extiendan `res.partner` sin lógica adicional
- **Reutilización**: Los módulos base deben ser independientes y reutilizables
- **Nombres descriptivos**: Usar nombres que reflejen claramente la funcionalidad

### Ejemplos de Buena Arquitectura
✅ **CORRECTO**: 
- `extranet_doctor` - Gestión completa de médicos (campos + especialidades + portal)
- `my_center` - Gestión del centro médico (sucursales + consultorios)

❌ **INCORRECTO**:
- `medical_doctor` - Solo campos en res.partner (redundante, fusionar con extranet_doctor)
- `medical_location` - Solo consultorios (mejor en my_center con sucursales)

## 1. Estructura de Directorios

La estructura mínima recomendada es:

```text
nombre_del_modulo/
├── __init__.py             # Inicializador del módulo (Python)
├── __manifest__.py         # Metadatos del módulo
├── models/                 # Modelos de datos (Python)
│   ├── __init__.py
│   └── models.py
├── views/                  # Vistas y menús (XML)
│   └── menu_views.xml
└── static/                 # Archivos estáticos (CSS, JS, Imágenes)
    └── description/
        └── icon.png        # Icono del módulo (se muestra en Apps y Dashboard)
```

## 2. Archivo `__manifest__.py`

Este archivo es crucial. Define el módulo ante Odoo.

```python
# -*- coding: utf-8 -*-
{
    'name': 'Nombre del Módulo',      # Nombre visible
    'version': '19.0.1.0.0',          # Versión Odoo.Major.Minor.Patch
    'category': 'Tools',              # Categoría en Apps
    'summary': 'Resumen corto',
    'description': """
        Descripción larga y detallada del módulo.
    """,
    'author': 'Tu Nombre',
    'depends': ['base', 'contacts'],  # Dependencias (base es obligatoria, contacts para res.partner)
    'data': [
        'views/menu_views.xml',       # Archivos XML a cargar (orden importa)
    ],
    'images': [],                     # Screenshots para la tienda (opcional)
    'installable': True,
    'application': True,              # True si es una App completa, False si es librería/extensión
    'auto_install': False,
    'license': 'LGPL-3',
}
```

## 3. Archivo `__init__.py`

Si el módulo no tiene modelos Python, puede estar vacío. Si tiene modelos:

```python
# -*- coding: utf-8 -*-
from . import models
# from . import controllers
```

## 4. Vistas y Menús (`views/menu_views.xml`)

Para que el menú aparezca, **debe tener una Acción asociada**.

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- 1. Definir Acciones (ir.actions.act_window) -->
    <record id="action_mi_modulo_view" model="ir.actions.act_window">
        <field name="name">Mi Vista</field>
        <field name="res_model">res.partner</field> <!-- Modelo a mostrar -->
        <field name="view_mode">list,form</field>
    </record>

    <!-- 2. Menú Principal (Top Level) -->
    <!-- web_icon define el icono en el Dashboard principal -->
    <menuitem id="menu_mi_modulo_root"
              name="Mi Módulo"
              web_icon="nombre_del_modulo,static/description/icon.png"
              sequence="10"/>

    <!-- 3. Submenús -->
    <menuitem id="menu_mi_submodulo"
              name="Submenú"
              parent="menu_mi_modulo_root"
              action="action_mi_modulo_view"
              sequence="10"/>
</odoo>
```

## 5. Icono del Módulo

1.  **Ubicación**: `static/description/icon.png`
2.  **Formato**: PNG
3.  **Permisos**: Asegurarse que el usuario de Odoo pueda leerlo.
    *   Carpetas: `chmod 755`
    *   Archivos: `chmod 644`
4.  **Uso**:
    *   **Apps Kanban**: Odoo lo busca automáticamente en esa ruta.
    *   **Dashboard**: Se referencia en el `menuitem` principal con `web_icon`.

## 6. Pasos para Desplegar

1.  Crear la carpeta del módulo en `custom_addons`.
2.  Crear los archivos `__init__.py` y `__manifest__.py`.
3.  Crear la carpeta `static/description/` y copiar el `icon.png`.
4.  Crear `views/menu_views.xml` con las acciones y menús.
5.  Reiniciar o Actualizar la lista de aplicaciones en Odoo (Modo Desarrollador -> Actualizar lista de aplicaciones).
6.  Instalar el módulo.

## Notas Importantes

*   **Dependencias**: Si usas modelos de otros módulos (ej. `res.partner`), añádelos en `depends`.
*   **Acciones**: Un menú sin atributo `action` no se mostrará a menos que sea un menú padre con hijos visibles.
*   **Seguridad**: Si creas nuevos modelos, necesitas un archivo `security/ir.model.access.csv`.

---

## 🚀 Mejores Prácticas de Desarrollo

### 1. Planificación Antes de Codificar
- Revisar si ya existe un módulo que pueda extenderse
- Evaluar si la funcionalidad justifica un módulo separado
- Diseñar las relaciones entre modelos antes de implementar

### 2. Nomenclatura Consistente
```
Prefijos:
- medical_*     → Funcionalidades específicas del dominio médico
- extranet_*    → Extensiones del portal de usuarios externos
- my_*          → Módulos de gestión interna del centro

Sufijos:
- *_core        → Módulos base de funcionalidades complejas
- *_portal      → Módulos de portal/frontend

Ejemplos:
✅ medical_turnos_core    (base del sistema de turnos)
✅ extranet_doctor        (extensión portal para médicos)
✅ my_center              (gestión del centro médico)
```

### 3. Estructura de Campos en res.partner
Cuando extiendas `res.partner`, usa prefijos claros:
```python
# Para médicos
doctor_specialty = fields.Char('Especialidad Médica')
doctor_license_number = fields.Char('Matrícula Profesional')

# Para pacientes  
patient_dni = fields.Char('DNI')
patient_blood_type = fields.Selection(...)
```

### 4. Organización de Vistas
```
views/
├── menu.xml                    # Menús principales
├── model_name_views.xml        # Vistas del modelo (list, form)
└── res_partner_extension.xml   # Extensiones de modelos existentes
```

### 5. Gestión de Dependencias
```python
# Orden de dependencias (de más general a más específico)
'depends': [
    'base',              # Siempre primero
    'mail',              # Si usas chatter
    'portal',            # Si es módulo portal
    'my_center',         # Módulos base propios
    'extranet_doctor',   # Extensiones
]
```

### 6. Migración y Refactorización
Cuando identifiques módulos redundantes:
1. Crear el módulo consolidado
2. Copiar modelos y vistas
3. Actualizar dependencias en otros módulos
4. Actualizar referencias en código (Many2one, etc.)
5. Eliminar archivos viejos
6. Actualizar módulos en Odoo
7. Eliminar módulo obsoleto

---

## 📋 Checklist de Creación de Módulo

### Antes de Crear
- [ ] ¿Ya existe un módulo que pueda extenderse?
- [ ] ¿La funcionalidad justifica un módulo separado?
- [ ] ¿El nombre es descriptivo y sigue convenciones?
- [ ] ¿Las dependencias están claras?

### Durante la Creación
- [ ] Estructura de carpetas completa
- [ ] `__manifest__.py` con metadata correcta
- [ ] Modelos con nombres claros y campos bien documentados
- [ ] Vistas list y form (NO search en primera instalación)
- [ ] Archivo de seguridad `ir.model.access.csv`
- [ ] Icono en `static/description/icon.png`
- [ ] Menús con acciones asociadas

### Después de Crear
- [ ] Instalar y verificar funcionamiento básico
- [ ] Agregar vistas adicionales (search, kanban, etc.)
- [ ] Documentar en `estructura.md`
- [ ] Actualizar dependencias en módulos relacionados

---

## 🔄 Orden de Instalación Recomendado

Para evitar errores de dependencias:
1. Módulos base sin dependencias (`base`, `my_center`)
2. Módulos de portal (`extranet`)
3. Extensiones de portal (`extranet_doctor`, `extranet_patient`)
4. Módulos de gestión (`medical_prestadora`)
5. Módulos relacionales (`medical_doctor_prestadora`)
6. Módulos core de funcionalidades (`medical_turnos_core`)
7. Módulos de gestión específicos (`medical_turnos`, `medical_reception`)

---

## 🐛 Troubleshooting Común

### Error: "module not found"
- Verificar que el módulo esté en `custom_addons`
- Actualizar lista de aplicaciones (Modo Desarrollador)
- Verificar permisos de archivos

### Error: "field does not exist"
- Actualizar el módulo que define el campo
- Verificar que la dependencia esté en `__manifest__.py`

### Error: "access denied"
- Revisar `security/ir.model.access.csv`
- Verificar que el archivo esté en `data` del manifest

### Módulo no aparece en Apps
- Verificar `'installable': True` en manifest
- Verificar que no haya errores de sintaxis en Python/XML
- Revisar logs de Odoo

---

## 📚 Recursos Adicionales

- Ver `estructura.md` para arquitectura completa del sistema
- Ver `ODOO_19_VISTAS_PROBLEMAS.md` para problemas con vistas
- Consultar documentación oficial de Odoo 19

