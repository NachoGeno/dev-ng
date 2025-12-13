# 📚 MÓDULO EXTRANET_ADMIN - DOCUMENTACIÓN TÉCNICA

## 🎯 Propósito del Módulo

El módulo `extranet_admin` es un **módulo hijo** que extiende `extranet` para proporcionar funcionalidades específicas para **personal administrativo**. Contiene el menú, vistas y portal personalizado para la gestión de administrativos.

---

## 📁 Estructura del Módulo

```
extranet_admin/
├── __init__.py                    # Importa models
├── __manifest__.py                # Configuración del módulo
├── models/
│   ├── __init__.py               # Importa res_partner
│   └── res_partner.py            # Extensiones específicas de administrativos
└── views/
    ├── admin_menu.xml            # Menú y acción para administrativos
    └── admin_portal.xml          # Template del portal de administrativos
```

---

## 🔧 Componentes Principales

### 1. **Configuración (`__manifest__.py`)**

```python
{
    'name': 'ExtraNet - Administrativos',
    'version': '1.0',
    'category': 'Extra Tools',
    'summary': 'Portal y gestión de administrativos',
    'depends': ['extranet'],  # ⭐ DEPENDE DEL MÓDULO BASE
    'data': [
        'views/admin_menu.xml',
        'views/admin_portal.xml',
    ],
}
```

#### Dependencias
- **`extranet`** (obligatorio) → Módulo base que proporciona:
  - Campo `is_administrative`
  - Campo `enable_portal_go`
  - Formulario común `view_partner_extranet_form`
  - Menú raíz `menu_extranet_root`
  - Lógica de redirección en `portal_layout.xml`

---

### 2. **Modelo (`models/res_partner.py`)**

```python
class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # Aquí se puede agregar lógica específica de administrativos en el futuro
    # Por ahora, solo hereda la funcionalidad base
```

#### Estado Actual
- **Vacío intencionalmente** → Preparado para futuras extensiones
- Hereda todos los campos del módulo base `extranet`

#### Futuras Extensiones Posibles

```python
# Ejemplo de campos específicos de administrativos:
class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # Información laboral
    employee_code = fields.Char('Código de Empleado')
    department_id = fields.Many2one('hr.department', string='Departamento')
    position = fields.Char('Cargo')
    
    # Permisos y accesos
    access_level = fields.Selection([
        ('basic', 'Básico'),
        ('intermediate', 'Intermedio'),
        ('advanced', 'Avanzado'),
        ('full', 'Completo'),
    ], string='Nivel de Acceso', default='basic')
    
    can_manage_appointments = fields.Boolean('Gestionar Citas', default=True)
    can_manage_patients = fields.Boolean('Gestionar Pacientes', default=True)
    can_manage_doctors = fields.Boolean('Gestionar Médicos', default=False)
    can_view_reports = fields.Boolean('Ver Reportes', default=True)
    can_manage_billing = fields.Boolean('Gestionar Facturación', default=False)
    
    # Estadísticas
    appointments_managed = fields.Integer(
        compute='_compute_appointments_managed',
        string='Citas Gestionadas'
    )
    
    patients_registered = fields.Integer(
        compute='_compute_patients_registered',
        string='Pacientes Registrados'
    )
    
    # Horarios
    shift = fields.Selection([
        ('morning', 'Mañana'),
        ('afternoon', 'Tarde'),
        ('night', 'Noche'),
        ('rotating', 'Rotativo'),
    ], string='Turno')
    
    @api.depends('appointment_ids')
    def _compute_appointments_managed(self):
        for admin in self:
            admin.appointments_managed = len(admin.appointment_ids.filtered(
                lambda a: a.created_by_id == admin.id
            ))
```

---

### 3. **Menú y Acción (`views/admin_menu.xml`)**

#### A. Acción de Ventana

```xml
<record id="action_extranet_admin" model="ir.actions.act_window">
    <field name="name">Administrativos</field>
    <field name="res_model">res.partner</field>
    <field name="view_mode">list,form</field>
    <field name="domain">[('is_administrative', '=', True)]</field>
    <field name="context" eval="{'default_is_administrative': True, ...}"/>
    <field name="view_ids" eval="[...]"/>
</record>
```

##### Configuración del Domain
```xml
<field name="domain">[('is_administrative', '=', True)]</field>
```
**Función:** Filtra solo contactos que tienen `is_administrative = True`

##### Configuración del Context
```python
{
    'default_is_administrative': True,             # Marca automáticamente como administrativo
    'default_is_company': False,                   # Siempre persona física
    'default_company_type': 'person',              # Tipo: Individuo
    'default_l10n_latam_identification_type_id': ref('l10n_ar.it_dni'),  # DNI por defecto
    'default_enable_portal_go': True               # Habilita portal personalizado
}
```

**Función:** Establece valores por defecto al crear un nuevo administrativo

#### B. Menú

```xml
<menuitem 
    id="menu_extranet_admin"
    name="Administrativos"
    action="action_extranet_admin"
    parent="extranet.menu_extranet_root"
    sequence="30"/>
```

**Configuración:**
- `parent="extranet.menu_extranet_root"` → Se cuelga del menú principal ExtraNet
- `sequence="30"` → Tercera posición en el menú

**Resultado visual:**
```
[ExtraNet]
    ├─ Pacientes
    ├─ Médicos
    └─ Administrativos  ← Este módulo
```

---

### 4. **Portal (`views/admin_portal.xml`)**

```xml
<template id="portal_admin_home" name="Portal Administrativo">
    <div class="container py-5">
        <h3>Portal Administrativo</h3>
        <div class="alert alert-info">
            Bienvenido al portal administrativo.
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
<t t-elif="user_id.partner_id.is_administrative">
    <t t-call="extranet_admin.portal_admin_home"/>
</t>
```

**Flujo:**
1. Usuario con `is_administrative=True` y `enable_portal_go=True` accede a `/my`
2. `portal_layout.xml` detecta el rol (prioridad media)
3. Llama a `extranet_admin.portal_admin_home`
4. Se renderiza el contenido del portal

#### Futuras Extensiones Posibles

```xml
<template id="portal_admin_home" name="Portal Administrativo">
    <div class="container py-5">
        <div class="row">
            <div class="col-12">
                <h1>Panel Administrativo</h1>
                <p class="text-muted">
                    <t t-esc="user.name"/> - 
                    <t t-esc="user.partner_id.position or 'Administrativo'"/>
                </p>
            </div>
        </div>
        
        <!-- Dashboard de Métricas -->
        <div class="row mt-4">
            <div class="col-md-3">
                <div class="card text-center border-primary">
                    <div class="card-body">
                        <i class="fa fa-calendar fa-2x text-primary mb-2"/>
                        <h3 class="text-primary"><t t-esc="appointments_today"/></h3>
                        <p class="text-muted mb-0">Citas Hoy</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center border-success">
                    <div class="card-body">
                        <i class="fa fa-user-plus fa-2x text-success mb-2"/>
                        <h3 class="text-success"><t t-esc="new_patients_week"/></h3>
                        <p class="text-muted mb-0">Nuevos Pacientes</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center border-warning">
                    <div class="card-body">
                        <i class="fa fa-clock fa-2x text-warning mb-2"/>
                        <h3 class="text-warning"><t t-esc="pending_confirmations"/></h3>
                        <p class="text-muted mb-0">Por Confirmar</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center border-info">
                    <div class="card-body">
                        <i class="fa fa-file-invoice fa-2x text-info mb-2"/>
                        <h3 class="text-info"><t t-esc="pending_invoices"/></h3>
                        <p class="text-muted mb-0">Facturas Pendientes</p>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Accesos Rápidos -->
        <div class="row mt-4">
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header bg-primary text-white">
                        <i class="fa fa-tasks"/> Gestión de Citas
                    </div>
                    <div class="card-body">
                        <div class="list-group list-group-flush">
                            <a href="/my/appointments/calendar" class="list-group-item list-group-item-action">
                                <i class="fa fa-calendar-alt"/> Ver Calendario
                            </a>
                            <a href="/my/appointments/new" class="list-group-item list-group-item-action">
                                <i class="fa fa-plus"/> Agendar Nueva Cita
                            </a>
                            <a href="/my/appointments/pending" class="list-group-item list-group-item-action">
                                <i class="fa fa-clock"/> Citas Pendientes
                                <span class="badge badge-warning float-right">
                                    <t t-esc="pending_confirmations"/>
                                </span>
                            </a>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header bg-success text-white">
                        <i class="fa fa-users"/> Gestión de Pacientes
                    </div>
                    <div class="card-body">
                        <div class="list-group list-group-flush">
                            <a href="/my/patients" class="list-group-item list-group-item-action">
                                <i class="fa fa-list"/> Lista de Pacientes
                            </a>
                            <a href="/my/patients/new" class="list-group-item list-group-item-action">
                                <i class="fa fa-user-plus"/> Registrar Paciente
                            </a>
                            <a href="/my/patients/search" class="list-group-item list-group-item-action">
                                <i class="fa fa-search"/> Buscar Paciente
                            </a>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Herramientas Adicionales -->
        <div class="row mt-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header bg-info text-white">
                        <i class="fa fa-tools"/> Herramientas
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-4">
                                <a href="/my/reports" class="btn btn-outline-primary btn-block">
                                    <i class="fa fa-chart-bar"/> Reportes
                                </a>
                            </div>
                            <div class="col-md-4">
                                <a href="/my/billing" class="btn btn-outline-success btn-block">
                                    <i class="fa fa-file-invoice-dollar"/> Facturación
                                </a>
                            </div>
                            <div class="col-md-4">
                                <a href="/my/doctors/schedule" class="btn btn-outline-info btn-block">
                                    <i class="fa fa-user-md"/> Horarios Médicos
                                </a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Notificaciones Recientes -->
        <div class="row mt-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header bg-warning text-dark">
                        <i class="fa fa-bell"/> Notificaciones Recientes
                    </div>
                    <div class="card-body">
                        <t t-if="notifications">
                            <div class="list-group">
                                <t t-foreach="notifications" t-as="notif">
                                    <div class="list-group-item">
                                        <div class="d-flex w-100 justify-content-between">
                                            <h6 class="mb-1"><t t-esc="notif.title"/></h6>
                                            <small><t t-esc="notif.time"/></small>
                                        </div>
                                        <p class="mb-1"><t t-esc="notif.message"/></p>
                                    </div>
                                </t>
                            </div>
                        </t>
                        <t t-else="">
                            <p class="text-muted text-center">No hay notificaciones nuevas</p>
                        </t>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>
```

---

## 🚀 Casos de Uso

### Caso 1: Crear un Nuevo Administrativo

**Desde la UI:**
1. Ir a menú **ExtraNet → Administrativos**
2. Clic en **Nuevo**
3. El formulario se abre con:
   - `is_administrative = True` ✅ (automático)
   - `enable_portal_go = True` ✅ (automático)
   - Tipo: Individuo ✅ (automático)
   - Identificación: DNI ✅ (automático)
4. Completar nombre, email, cargo, departamento, etc.
5. Guardar

**Resultado:**
- Contacto creado con rol de administrativo
- Si se le da acceso al portal → verá el portal administrativo

### Caso 2: Administrativo Accede al Portal

**Flujo:**
1. Administrativo recibe invitación al portal
2. Crea su contraseña
3. Accede a `https://tudominio.com/my`
4. El sistema verifica:
   - `enable_portal_go = True` ✅
   - `is_administrative = True` ✅
5. Renderiza `portal_admin_home`
6. Administrativo ve panel con herramientas de gestión

### Caso 3: Administrativo con Múltiples Roles

**Configuración:**
```python
partner.is_administrative = True
partner.is_patient = True
partner.enable_portal_go = True
```

**Resultado:**
- Ve el **portal administrativo** (por prioridad)
- Prioridad definida en `extranet/views/portal_layout.xml`:
  1. Doctor (mayor)
  2. **Administrativo** ← Este caso
  3. Paciente (menor)

---

## 🎨 Personalización y Extensión

### Agregar Campos Específicos

**1. Editar `models/res_partner.py`:**
```python
class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # Campos administrativos
    employee_code = fields.Char('Código de Empleado')
    access_level = fields.Selection([
        ('basic', 'Básico'),
        ('advanced', 'Avanzado'),
    ], string='Nivel de Acceso', default='basic')
    
    # Permisos
    can_manage_appointments = fields.Boolean('Gestionar Citas', default=True)
    can_manage_billing = fields.Boolean('Gestionar Facturación', default=False)
```

### Agregar Controladores para Herramientas

**1. Crear controlador (`controllers/portal.py`):**
```python
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal

class AdminPortal(CustomerPortal):
    
    @http.route(['/my/appointments/calendar'], type='http', auth='user', website=True)
    def portal_appointments_calendar(self, **kw):
        admin = request.env.user.partner_id
        
        if not admin.is_administrative:
            return request.redirect('/my')
        
        # Obtener todas las citas
        appointments = request.env['medical.appointment'].search([])
        
        values = {
            'appointments': appointments,
            'page_name': 'calendar',
        }
        return request.render('extranet_admin.portal_appointments_calendar', values)
    
    @http.route(['/my/patients/new'], type='http', auth='user', website=True)
    def portal_patient_register(self, **kw):
        admin = request.env.user.partner_id
        
        if not admin.is_administrative or not admin.can_manage_patients:
            return request.redirect('/my')
        
        values = {
            'page_name': 'patient_register',
        }
        return request.render('extranet_admin.portal_patient_register', values)
    
    @http.route(['/my/reports'], type='http', auth='user', website=True)
    def portal_reports(self, **kw):
        admin = request.env.user.partner_id
        
        if not admin.is_administrative or not admin.can_view_reports:
            return request.redirect('/my')
        
        # Generar estadísticas
        stats = {
            'total_patients': request.env['res.partner'].search_count([('is_patient', '=', True)]),
            'total_doctors': request.env['res.partner'].search_count([('is_doctor', '=', True)]),
            'appointments_today': request.env['medical.appointment'].search_count([
                ('date', '=', fields.Date.today())
            ]),
        }
        
        values = {
            'stats': stats,
            'page_name': 'reports',
        }
        return request.render('extranet_admin.portal_reports', values)
```

---

## 📊 Arquitectura de Datos

### Relaciones con Otros Modelos (Futuro)

```
res.partner (Administrativo)
    ├── medical.appointment (Citas gestionadas)
    ├── res.partner (Pacientes registrados)
    ├── hr.department (Departamento)
    ├── account.invoice (Facturas gestionadas)
    └── admin.notification (Notificaciones)
```

### Flujo de Datos

```
Usuario crea administrativo desde menú
    ↓
Se establece is_administrative = True
    ↓
Se establece enable_portal_go = True
    ↓
Se configuran permisos específicos
    ↓
Se invita al portal
    ↓
Administrativo accede a /my
    ↓
extranet detecta is_administrative = True
    ↓
Renderiza portal_admin_home con herramientas según permisos
```

---

## ✅ Ventajas de esta Arquitectura

### Flexibilidad de Permisos
- ✅ Cada administrativo puede tener permisos diferentes
- ✅ Fácil configurar acceso granular a funcionalidades
- ✅ Sistema de roles dentro del rol administrativo

### Independencia
- ✅ Puede desarrollarse sin afectar a pacientes o médicos
- ✅ Puede instalarse/desinstalarse independientemente
- ✅ Puede actualizarse sin riesgo para otros módulos

### Escalabilidad
- ✅ Fácil agregar nuevas herramientas administrativas
- ✅ Fácil integrar con módulos de facturación, reportes, etc.
- ✅ Fácil agregar niveles de acceso adicionales

---

## 🔒 Seguridad (Pendiente)

### Record Rules Recomendadas

```xml
<!-- security/ir.model.access.csv -->
<record id="rule_admin_all_patients" model="ir.rule">
    <field name="name">Administrativos: Ver todos los pacientes</field>
    <field name="model_id" ref="base.model_res_partner"/>
    <field name="domain_force">[('is_patient', '=', True)]</field>
    <field name="groups" eval="[(4, ref('base.group_portal'))]"/>
    <field name="perm_read" eval="True"/>
    <field name="perm_write" eval="True"/>
    <field name="perm_create" eval="True"/>
</record>

<record id="rule_admin_appointments" model="ir.rule">
    <field name="name">Administrativos: Gestionar todas las citas</field>
    <field name="model_id" ref="model_medical_appointment"/>
    <field name="domain_force">[(1, '=', 1)]</field>
    <field name="groups" eval="[(4, ref('base.group_portal'))]"/>
</record>

<record id="rule_admin_billing_conditional" model="ir.rule">
    <field name="name">Administrativos: Facturación según permiso</field>
    <field name="model_id" ref="account.model_account_move"/>
    <field name="domain_force">[('partner_id.is_patient', '=', True)]</field>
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
- ⬜ Agregar campos de permisos
- ⬜ Implementar sistema de niveles de acceso
- ⬜ Desarrollar herramientas de gestión de citas
- ⬜ Crear interfaz de registro de pacientes
- ⬜ Integrar con sistema de facturación
- ⬜ Implementar reportes y estadísticas
- ⬜ Crear sistema de notificaciones
- ⬜ Implementar seguridad (record rules)
- ⬜ Agregar logs de auditoría
- ⬜ Crear tests unitarios

---

## 🔄 Relación con Otros Módulos

### Módulos Hermanos
- `extranet_patient` → Módulo de pacientes (gestionados por admin)
- `extranet_doctor` → Módulo de médicos (coordinados por admin)

### Posibles Módulos Complementarios
- `extranet_appointments` → Sistema de citas (gestionado por admin)
- `extranet_billing` → Facturación (gestionado por admin con permisos)
- `extranet_reports` → Reportes administrativos
- `extranet_notifications` → Sistema de notificaciones

### Rol en el Ecosistema

El módulo administrativo actúa como **coordinador** entre pacientes y médicos:

```
extranet_admin (Coordinador)
    ├── Gestiona → extranet_patient (Pacientes)
    ├── Coordina → extranet_doctor (Médicos)
    ├── Administra → extranet_appointments (Citas)
    └── Controla → extranet_billing (Facturación)
```

---

## 📚 Referencias

- [Módulo Base: extranet](../extranet/README.md)
- [Módulo Hermano: extranet_patient](../extranet_patient/README.md)
- [Módulo Hermano: extranet_doctor](../extranet_doctor/README.md)
- [Odoo Portal Documentation](https://www.odoo.com/documentation/19.0/developer/reference/frontend/portal.html)

---

## 👥 Soporte

Para preguntas o problemas:
1. Revisar documentación del módulo base `extranet`
2. Consultar logs de Odoo
3. Verificar que el módulo `extranet` esté instalado
4. Verificar permisos configurados para el usuario administrativo

---

**Última actualización:** Diciembre 2025  
**Versión del módulo:** 1.0  
**Depende de:** extranet (19.0.1.0.0)  
**Prioridad de Portal:** MEDIA (2)
