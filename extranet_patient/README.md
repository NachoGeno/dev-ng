# 📚 MÓDULO EXTRANET_PATIENT - DOCUMENTACIÓN TÉCNICA

## 🎯 Propósito del Módulo

El módulo `extranet_patient` es un **módulo hijo** que extiende `extranet` para proporcionar funcionalidades específicas para **pacientes**. Contiene el menú, vistas y portal personalizado para la gestión de pacientes.

---

## 📁 Estructura del Módulo

```
extranet_patient/
├── __init__.py                    # Importa models
├── __manifest__.py                # Configuración del módulo
├── models/
│   ├── __init__.py               # Importa res_partner
│   └── res_partner.py            # Extensiones específicas de pacientes
└── views/
    ├── patient_menu.xml          # Menú y acción para pacientes
    └── patient_portal.xml        # Template del portal de pacientes
```

---

## 🔧 Componentes Principales

### 1. **Configuración (`__manifest__.py`)**

```python
{
    'name': 'ExtraNet - Pacientes',
    'version': '1.0',
    'category': 'Extra Tools',
    'summary': 'Portal y gestión de pacientes',
    'depends': ['extranet'],  # ⭐ DEPENDE DEL MÓDULO BASE
    'data': [
        'views/patient_menu.xml',
        'views/patient_portal.xml',
    ],
}
```

#### Dependencias
- **`extranet`** (obligatorio) → Módulo base que proporciona:
  - Campo `is_patient`
  - Campo `enable_portal_go`
  - Formulario común `view_partner_extranet_form`
  - Menú raíz `menu_extranet_root`
  - Lógica de redirección en `portal_layout.xml`

#### Características
- `'application': False` → No es una aplicación independiente, es un módulo complementario
- `'auto_install': False` → Se instala manualmente cuando se necesita

---

### 2. **Modelo (`models/res_partner.py`)**

```python
class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # Aquí se puede agregar lógica específica de pacientes en el futuro
    # Por ahora, solo hereda la funcionalidad base
```

#### Estado Actual
- **Vacío intencionalmente** → Preparado para futuras extensiones
- Hereda todos los campos del módulo base `extranet`

#### Futuras Extensiones Posibles

```python
# Ejemplo de campos específicos de pacientes:
class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # Información médica
    blood_type = fields.Selection([
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    ], string='Tipo de Sangre')
    
    allergies = fields.Text('Alergias')
    chronic_conditions = fields.Text('Condiciones Crónicas')
    
    # Relaciones
    medical_history_ids = fields.One2many(
        'medical.history', 'patient_id', 
        string='Historial Médico'
    )
    
    appointment_ids = fields.One2many(
        'medical.appointment', 'patient_id',
        string='Citas Médicas'
    )
    
    # Computed fields
    next_appointment = fields.Many2one(
        'medical.appointment',
        compute='_compute_next_appointment',
        string='Próxima Cita'
    )
```

---

### 3. **Menú y Acción (`views/patient_menu.xml`)**

#### A. Acción de Ventana

```xml
<record id="action_extranet_patients" model="ir.actions.act_window">
    <field name="name">Pacientes</field>
    <field name="res_model">res.partner</field>
    <field name="view_mode">list,form</field>
    <field name="domain">[('is_patient', '=', True)]</field>
    <field name="context" eval="{'default_is_patient': True, ...}"/>
    <field name="view_ids" eval="[...]"/>
</record>
```

##### Configuración del Domain
```xml
<field name="domain">[('is_patient', '=', True)]</field>
```
**Función:** Filtra solo contactos que tienen `is_patient = True`

##### Configuración del Context
```python
{
    'default_is_patient': True,                    # Marca automáticamente como paciente
    'default_is_company': False,                   # Siempre persona física
    'default_company_type': 'person',              # Tipo: Individuo
    'default_l10n_latam_identification_type_id': ref('l10n_ar.it_dni'),  # DNI por defecto
    'default_enable_portal_go': True               # Habilita portal personalizado
}
```

**Función:** Establece valores por defecto al crear un nuevo paciente

##### Configuración de Vistas
```python
'view_ids': [
    (5, 0, 0),  # Limpiar vistas existentes
    (0, 0, {'view_mode': 'list', 'view_id': ref('base.view_partner_tree')}),
    (0, 0, {'view_mode': 'form', 'view_id': ref('extranet.view_partner_extranet_form')}),
]
```

**Función:**
- Vista lista: Usa la vista estándar de Odoo
- Vista formulario: Usa el formulario personalizado de `extranet`

#### B. Menú

```xml
<menuitem 
    id="menu_extranet_patients"
    name="Pacientes"
    action="action_extranet_patients"
    parent="extranet.menu_extranet_root"
    sequence="10"/>
```

**Configuración:**
- `parent="extranet.menu_extranet_root"` → Se cuelga del menú principal ExtraNet
- `sequence="10"` → Primera posición en el menú

**Resultado visual:**
```
[ExtraNet]
    ├─ Pacientes      ← Este módulo
    ├─ Médicos
    └─ Administrativos
```

---

### 4. **Portal (`views/patient_portal.xml`)**

```xml
<template id="portal_patient_home" name="Portal Paciente">
    <div class="container py-5">
        <h3>Portal Paciente</h3>
        <div class="alert alert-info">
            Bienvenido al portal de pacientes.
        </div>
    </div>
</template>
```

#### Estado Actual
- **Básico intencionalmente** → Preparado para desarrollo futuro
- Muestra mensaje de bienvenida simple

#### ¿Cómo se Llama este Template?

El template es llamado desde `extranet/views/portal_layout.xml`:

```xml
<t t-if="user_id.partner_id.is_patient">
    <t t-call="extranet_patient.portal_patient_home"/>
</t>
```

**Flujo:**
1. Usuario con `is_patient=True` y `enable_portal_go=True` accede a `/my`
2. `portal_layout.xml` detecta el rol
3. Llama a `extranet_patient.portal_patient_home`
4. Se renderiza el contenido del portal

#### Futuras Extensiones Posibles

```xml
<template id="portal_patient_home" name="Portal Paciente">
    <div class="container py-5">
        <div class="row">
            <div class="col-12">
                <h1>Bienvenido, <t t-esc="user.name"/></h1>
            </div>
        </div>
        
        <!-- Próxima Cita -->
        <div class="row mt-4">
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header bg-primary text-white">
                        <i class="fa fa-calendar"/> Próxima Cita
                    </div>
                    <div class="card-body">
                        <t t-if="next_appointment">
                            <p><strong>Fecha:</strong> <t t-esc="next_appointment.date"/></p>
                            <p><strong>Médico:</strong> <t t-esc="next_appointment.doctor_id.name"/></p>
                        </t>
                        <t t-else="">
                            <p class="text-muted">No tienes citas programadas</p>
                        </t>
                    </div>
                </div>
            </div>
            
            <!-- Historial Médico -->
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header bg-info text-white">
                        <i class="fa fa-file-medical"/> Historial Médico
                    </div>
                    <div class="card-body">
                        <a href="/my/medical-history" class="btn btn-primary">
                            Ver Historial Completo
                        </a>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Acciones Rápidas -->
        <div class="row mt-4">
            <div class="col-12">
                <h3>Acciones Rápidas</h3>
                <div class="list-group">
                    <a href="/my/appointments/new" class="list-group-item list-group-item-action">
                        <i class="fa fa-plus"/> Solicitar Nueva Cita
                    </a>
                    <a href="/my/prescriptions" class="list-group-item list-group-item-action">
                        <i class="fa fa-prescription"/> Ver Recetas
                    </a>
                    <a href="/my/lab-results" class="list-group-item list-group-item-action">
                        <i class="fa fa-flask"/> Resultados de Laboratorio
                    </a>
                </div>
            </div>
        </div>
    </div>
</template>
```

---

## 🔗 Integración con el Módulo Base

### Campos Heredados de `extranet`

El módulo `extranet_patient` tiene acceso automático a:

```python
# Desde extranet/models/res_partner.py
partner.is_patient          # Boolean
partner.is_doctor           # Boolean
partner.is_administrative   # Boolean
partner.enable_portal_go    # Boolean
partner.get_portal_url()    # Método
```

### Vistas Heredadas de `extranet`

```xml
<!-- Formulario común -->
ref('extranet.view_partner_extranet_form')

<!-- Menú raíz -->
parent="extranet.menu_extranet_root"
```

### Lógica de Portal Heredada

El módulo base (`extranet`) se encarga de:
- ✅ Detectar si `enable_portal_go = True`
- ✅ Verificar si `is_patient = True`
- ✅ Llamar al template `portal_patient_home`
- ✅ Ocultar documentos estándar de Odoo

---

## 🚀 Casos de Uso

### Caso 1: Crear un Nuevo Paciente

**Desde la UI:**
1. Ir a menú **ExtraNet → Pacientes**
2. Clic en **Nuevo**
3. El formulario se abre con:
   - `is_patient = True` ✅ (automático)
   - `enable_portal_go = True` ✅ (automático)
   - Tipo: Individuo ✅ (automático)
   - Identificación: DNI ✅ (automático)
4. Completar nombre, email, etc.
5. Guardar

**Resultado:**
- Contacto creado con rol de paciente
- Si se le da acceso al portal → verá el portal de pacientes

### Caso 2: Paciente Accede al Portal

**Flujo:**
1. Paciente recibe invitación al portal
2. Crea su contraseña
3. Accede a `https://tudominio.com/my`
4. El sistema verifica:
   - `enable_portal_go = True` ✅
   - `is_patient = True` ✅
5. Renderiza `portal_patient_home`
6. Paciente ve su portal personalizado

### Caso 3: Paciente que también es Médico

**Configuración:**
```python
partner.is_patient = True
partner.is_doctor = True
partner.enable_portal_go = True
```

**Resultado:**
- Ve el **portal de médico** (por prioridad)
- Prioridad definida en `extranet/views/portal_layout.xml`:
  1. Doctor (mayor)
  2. Administrativo
  3. Paciente (menor)

---

## 🎨 Personalización y Extensión

### Agregar Campos Específicos

**1. Editar `models/res_partner.py`:**
```python
class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # Campo específico de pacientes
    patient_code = fields.Char('Código de Paciente', readonly=True)
    
    @api.model
    def create(self, vals):
        if vals.get('is_patient'):
            vals['patient_code'] = self.env['ir.sequence'].next_by_code('patient.code')
        return super().create(vals)
```

**2. Actualizar vista (crear nuevo archivo `patient_form.xml`):**
```xml
<record id="view_partner_patient_form" model="ir.ui.view">
    <field name="name">res.partner.patient.form</field>
    <field name="model">res.partner</field>
    <field name="inherit_id" ref="extranet.view_partner_extranet_form"/>
    <field name="arch" type="xml">
        <field name="is_patient" position="after">
            <field name="patient_code"/>
        </field>
    </field>
</record>
```

### Agregar Páginas al Portal

**1. Crear nuevo template:**
```xml
<template id="portal_patient_appointments" name="Mis Citas">
    <t t-call="extranet.portal_layout_base">
        <div class="container">
            <h2>Mis Citas Médicas</h2>
            <table class="table">
                <thead>
                    <tr>
                        <th>Fecha</th>
                        <th>Médico</th>
                        <th>Estado</th>
                    </tr>
                </thead>
                <tbody>
                    <t t-foreach="appointments" t-as="appointment">
                        <tr>
                            <td><t t-esc="appointment.date"/></td>
                            <td><t t-esc="appointment.doctor_id.name"/></td>
                            <td><t t-esc="appointment.state"/></td>
                        </tr>
                    </t>
                </tbody>
            </table>
        </div>
    </t>
</template>
```

**2. Crear controlador (nuevo archivo `controllers/portal.py`):**
```python
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal

class PatientPortal(CustomerPortal):
    
    @http.route(['/my/appointments'], type='http', auth='user', website=True)
    def portal_my_appointments(self, **kw):
        partner = request.env.user.partner_id
        appointments = request.env['medical.appointment'].search([
            ('patient_id', '=', partner.id)
        ])
        
        values = {
            'appointments': appointments,
        }
        return request.render('extranet_patient.portal_patient_appointments', values)
```

---

## 📊 Arquitectura de Datos

### Relaciones con Otros Modelos (Futuro)

```
res.partner (Paciente)
    ├── medical.appointment (Citas)
    ├── medical.history (Historial)
    ├── medical.prescription (Recetas)
    └── lab.result (Resultados de Lab)
```

### Flujo de Datos

```
Usuario crea paciente desde menú
    ↓
Se establece is_patient = True
    ↓
Se establece enable_portal_go = True
    ↓
Se invita al portal
    ↓
Paciente accede a /my
    ↓
extranet detecta is_patient = True
    ↓
Renderiza portal_patient_home
```

---

## ✅ Ventajas de esta Arquitectura

### Independencia
- ✅ Puede desarrollarse sin afectar a médicos o administrativos
- ✅ Puede instalarse/desinstalarse independientemente
- ✅ Puede actualizarse sin riesgo para otros módulos

### Escalabilidad
- ✅ Fácil agregar nuevos campos específicos de pacientes
- ✅ Fácil agregar nuevas páginas al portal
- ✅ Fácil integrar con otros módulos (citas, recetas, etc.)

### Mantenibilidad
- ✅ Todo el código de pacientes está en un solo lugar
- ✅ Fácil encontrar y modificar funcionalidades
- ✅ Tests aislados por módulo

---

## 🔒 Seguridad (Pendiente)

### Record Rules Recomendadas

```xml
<!-- security/ir.model.access.csv -->
<record id="rule_patient_own_data" model="ir.rule">
    <field name="name">Pacientes: Solo sus propios datos</field>
    <field name="model_id" ref="base.model_res_partner"/>
    <field name="domain_force">[('id', '=', user.partner_id.id)]</field>
    <field name="groups" eval="[(4, ref('base.group_portal'))]"/>
</record>
```

---

## 📝 Checklist de Desarrollo

### Estado Actual
- ✅ Módulo base instalado
- ✅ Menú creado
- ✅ Acción configurada
- ✅ Portal básico funcionando
- ✅ Integración con extranet completa

### Pendiente (Desarrollo Futuro)
- ⬜ Agregar campos específicos de pacientes
- ⬜ Crear modelos relacionados (citas, historial, etc.)
- ⬜ Desarrollar portal completo con funcionalidades
- ⬜ Implementar seguridad (record rules)
- ⬜ Agregar reportes
- ⬜ Crear tests unitarios

---

## 🔄 Relación con Otros Módulos

### Módulos Hermanos
- `extranet_doctor` → Módulo de médicos
- `extranet_admin` → Módulo de administrativos

### Posibles Módulos Complementarios
- `extranet_appointments` → Sistema de citas (usa pacientes y médicos)
- `extranet_prescriptions` → Recetas médicas
- `extranet_lab` → Resultados de laboratorio
- `extranet_billing` → Facturación de pacientes

---

## 📚 Referencias

- [Módulo Base: extranet](../extranet/README.md)
- [Odoo Portal Documentation](https://www.odoo.com/documentation/19.0/developer/reference/frontend/portal.html)
- [Odoo Views Documentation](https://www.odoo.com/documentation/19.0/developer/reference/backend/views.html)

---

## 👥 Soporte

Para preguntas o problemas:
1. Revisar documentación del módulo base `extranet`
2. Consultar logs de Odoo
3. Verificar que el módulo `extranet` esté instalado

---

**Última actualización:** Diciembre 2025  
**Versión del módulo:** 1.0  
**Depende de:** extranet (19.0.1.0.0)
