# 📚 MÓDULO EXTRANET_DOCTOR - DOCUMENTACIÓN TÉCNICA

## 🎯 Propósito del Módulo

El módulo `extranet_doctor` es un **módulo hijo** que extiende `extranet` para proporcionar funcionalidades específicas para **médicos**. Contiene el menú, vistas y portal personalizado para la gestión de médicos.

---

## 📁 Estructura del Módulo

```
extranet_doctor/
├── __init__.py                    # Importa models
├── __manifest__.py                # Configuración del módulo
├── models/
│   ├── __init__.py               # Importa res_partner
│   └── res_partner.py            # Extensiones específicas de médicos
└── views/
    ├── doctor_menu.xml           # Menú y acción para médicos
    └── doctor_portal.xml         # Template del portal de médicos
```

---

## 🔧 Componentes Principales

### 1. **Configuración (`__manifest__.py`)**

```python
{
    'name': 'ExtraNet - Médicos',
    'version': '1.0',
    'category': 'Extra Tools',
    'summary': 'Portal y gestión de médicos',
    'depends': ['extranet'],  # ⭐ DEPENDE DEL MÓDULO BASE
    'data': [
        'views/doctor_menu.xml',
        'views/doctor_portal.xml',
    ],
}
```

#### Dependencias
- **`extranet`** (obligatorio) → Módulo base que proporciona:
  - Campo `is_doctor`
  - Campo `enable_portal_go`
  - Formulario común `view_partner_extranet_form`
  - Menú raíz `menu_extranet_root`
  - Lógica de redirección en `portal_layout.xml`

---

### 2. **Modelo (`models/res_partner.py`)**

```python
class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # Aquí se puede agregar lógica específica de médicos en el futuro
    # Por ahora, solo hereda la funcionalidad base
```

#### Estado Actual
- **Vacío intencionalmente** → Preparado para futuras extensiones
- Hereda todos los campos del módulo base `extranet`

#### Futuras Extensiones Posibles

```python
# Ejemplo de campos específicos de médicos:
class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # Información profesional
    medical_license = fields.Char('Matrícula Médica', required=True)
    specialties = fields.Many2many(
        'medical.specialty', 
        string='Especialidades'
    )
    
    # Disponibilidad
    consultation_duration = fields.Integer(
        'Duración Consulta (minutos)', 
        default=30
    )
    
    working_hours_ids = fields.One2many(
        'doctor.working.hours', 'doctor_id',
        string='Horarios de Atención'
    )
    
    # Relaciones
    appointment_ids = fields.One2many(
        'medical.appointment', 'doctor_id',
        string='Citas Médicas'
    )
    
    patient_ids = fields.Many2many(
        'res.partner',
        'doctor_patient_rel',
        'doctor_id', 'patient_id',
        domain=[('is_patient', '=', True)],
        string='Pacientes'
    )
    
    # Estadísticas
    total_patients = fields.Integer(
        compute='_compute_total_patients',
        string='Total Pacientes'
    )
    
    appointments_today = fields.Integer(
        compute='_compute_appointments_today',
        string='Citas Hoy'
    )
    
    @api.depends('patient_ids')
    def _compute_total_patients(self):
        for doctor in self:
            doctor.total_patients = len(doctor.patient_ids)
    
    @api.depends('appointment_ids')
    def _compute_appointments_today(self):
        today = fields.Date.today()
        for doctor in self:
            doctor.appointments_today = len(doctor.appointment_ids.filtered(
                lambda a: a.date.date() == today and a.state != 'cancelled'
            ))
```

---

### 3. **Menú y Acción (`views/doctor_menu.xml`)**

#### A. Acción de Ventana

```xml
<record id="action_extranet_doctors" model="ir.actions.act_window">
    <field name="name">Médicos</field>
    <field name="res_model">res.partner</field>
    <field name="view_mode">list,form</field>
    <field name="domain">[('is_doctor', '=', True)]</field>
    <field name="context" eval="{'default_is_doctor': True, ...}"/>
    <field name="view_ids" eval="[...]"/>
</record>
```

##### Configuración del Domain
```xml
<field name="domain">[('is_doctor', '=', True)]</field>
```
**Función:** Filtra solo contactos que tienen `is_doctor = True`

##### Configuración del Context
```python
{
    'default_is_doctor': True,                     # Marca automáticamente como médico
    'default_is_company': False,                   # Siempre persona física
    'default_company_type': 'person',              # Tipo: Individuo
    'default_l10n_latam_identification_type_id': ref('l10n_ar.it_dni'),  # DNI por defecto
    'default_enable_portal_go': True               # Habilita portal personalizado
}
```

**Función:** Establece valores por defecto al crear un nuevo médico

#### B. Menú

```xml
<menuitem 
    id="menu_extranet_doctors"
    name="Médicos"
    action="action_extranet_doctors"
    parent="extranet.menu_extranet_root"
    sequence="20"/>
```

**Configuración:**
- `parent="extranet.menu_extranet_root"` → Se cuelga del menú principal ExtraNet
- `sequence="20"` → Segunda posición en el menú

**Resultado visual:**
```
[ExtraNet]
    ├─ Pacientes
    ├─ Médicos        ← Este módulo
    └─ Administrativos
```

---

### 4. **Portal (`views/doctor_portal.xml`)**

```xml
<template id="portal_doctor_home" name="Portal Médico">
    <div class="container py-5">
        <h3>Portal Médico</h3>
        <div class="alert alert-info">
            Bienvenido al portal médico.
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
<t t-if="user_id.partner_id.is_doctor">
    <t t-call="extranet_doctor.portal_doctor_home"/>
</t>
```

**Flujo:**
1. Usuario con `is_doctor=True` y `enable_portal_go=True` accede a `/my`
2. `portal_layout.xml` detecta el rol (prioridad más alta)
3. Llama a `extranet_doctor.portal_doctor_home`
4. Se renderiza el contenido del portal

#### Futuras Extensiones Posibles

```xml
<template id="portal_doctor_home" name="Portal Médico">
    <div class="container py-5">
        <div class="row">
            <div class="col-12">
                <h1>Dr./Dra. <t t-esc="user.name"/></h1>
                <p class="text-muted">Matrícula: <t t-esc="user.partner_id.medical_license"/></p>
            </div>
        </div>
        
        <!-- Dashboard de Estadísticas -->
        <div class="row mt-4">
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <h2 class="text-primary"><t t-esc="appointments_today"/></h2>
                        <p class="text-muted">Citas Hoy</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <h2 class="text-success"><t t-esc="total_patients"/></h2>
                        <p class="text-muted">Total Pacientes</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <h2 class="text-warning"><t t-esc="pending_appointments"/></h2>
                        <p class="text-muted">Pendientes</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <h2 class="text-info"><t t-esc="completed_today"/></h2>
                        <p class="text-muted">Completadas Hoy</p>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Agenda del Día -->
        <div class="row mt-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header bg-primary text-white">
                        <i class="fa fa-calendar"/> Agenda de Hoy
                    </div>
                    <div class="card-body">
                        <table class="table">
                            <thead>
                                <tr>
                                    <th>Hora</th>
                                    <th>Paciente</th>
                                    <th>Motivo</th>
                                    <th>Estado</th>
                                    <th>Acciones</th>
                                </tr>
                            </thead>
                            <tbody>
                                <t t-foreach="today_appointments" t-as="appointment">
                                    <tr>
                                        <td><t t-esc="appointment.time"/></td>
                                        <td><t t-esc="appointment.patient_id.name"/></td>
                                        <td><t t-esc="appointment.reason"/></td>
                                        <td>
                                            <span t-attf-class="badge badge-{{appointment.state_class}}">
                                                <t t-esc="appointment.state_label"/>
                                            </span>
                                        </td>
                                        <td>
                                            <a t-attf-href="/my/appointments/{{appointment.id}}" 
                                               class="btn btn-sm btn-primary">
                                                Ver
                                            </a>
                                        </td>
                                    </tr>
                                </t>
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Acciones Rápidas -->
        <div class="row mt-4">
            <div class="col-12">
                <h3>Acciones Rápidas</h3>
                <div class="list-group">
                    <a href="/my/patients" class="list-group-item list-group-item-action">
                        <i class="fa fa-users"/> Ver Mis Pacientes
                    </a>
                    <a href="/my/appointments" class="list-group-item list-group-item-action">
                        <i class="fa fa-calendar"/> Gestionar Agenda
                    </a>
                    <a href="/my/prescriptions/new" class="list-group-item list-group-item-action">
                        <i class="fa fa-prescription"/> Crear Receta
                    </a>
                    <a href="/my/medical-records" class="list-group-item list-group-item-action">
                        <i class="fa fa-file-medical"/> Historiales Médicos
                    </a>
                </div>
            </div>
        </div>
    </div>
</template>
```

---

## 🚀 Casos de Uso

### Caso 1: Crear un Nuevo Médico

**Desde la UI:**
1. Ir a menú **ExtraNet → Médicos**
2. Clic en **Nuevo**
3. El formulario se abre con:
   - `is_doctor = True` ✅ (automático)
   - `enable_portal_go = True` ✅ (automático)
   - Tipo: Individuo ✅ (automático)
   - Identificación: DNI ✅ (automático)
4. Completar nombre, email, matrícula, especialidades, etc.
5. Guardar

**Resultado:**
- Contacto creado con rol de médico
- Si se le da acceso al portal → verá el portal de médicos

### Caso 2: Médico Accede al Portal

**Flujo:**
1. Médico recibe invitación al portal
2. Crea su contraseña
3. Accede a `https://tudominio.com/my`
4. El sistema verifica:
   - `enable_portal_go = True` ✅
   - `is_doctor = True` ✅
5. Renderiza `portal_doctor_home` (prioridad más alta)
6. Médico ve su portal con agenda, pacientes, estadísticas

### Caso 3: Médico que también es Paciente

**Configuración:**
```python
partner.is_doctor = True
partner.is_patient = True
partner.enable_portal_go = True
```

**Resultado:**
- Ve el **portal de médico** (por prioridad)
- Prioridad definida en `extranet/views/portal_layout.xml`:
  1. **Doctor (mayor)** ← Este caso
  2. Administrativo
  3. Paciente

---

## 🎨 Personalización y Extensión

### Agregar Campos Específicos

**1. Editar `models/res_partner.py`:**
```python
class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # Campos profesionales
    medical_license = fields.Char('Matrícula Médica')
    specialty_ids = fields.Many2many('medical.specialty', string='Especialidades')
    
    # Constraint para validar matrícula
    @api.constrains('is_doctor', 'medical_license')
    def _check_medical_license(self):
        for record in self:
            if record.is_doctor and not record.medical_license:
                raise ValidationError('Los médicos deben tener una matrícula médica.')
```

### Agregar Páginas al Portal

**1. Crear controlador (`controllers/portal.py`):**
```python
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal

class DoctorPortal(CustomerPortal):
    
    @http.route(['/my/patients'], type='http', auth='user', website=True)
    def portal_my_patients(self, **kw):
        doctor = request.env.user.partner_id
        
        if not doctor.is_doctor:
            return request.redirect('/my')
        
        patients = request.env['res.partner'].search([
            ('is_patient', '=', True),
            ('doctor_ids', 'in', doctor.id)
        ])
        
        values = {
            'patients': patients,
            'page_name': 'patients',
        }
        return request.render('extranet_doctor.portal_my_patients', values)
    
    @http.route(['/my/appointments'], type='http', auth='user', website=True)
    def portal_my_appointments(self, **kw):
        doctor = request.env.user.partner_id
        
        if not doctor.is_doctor:
            return request.redirect('/my')
        
        appointments = request.env['medical.appointment'].search([
            ('doctor_id', '=', doctor.id)
        ], order='date desc')
        
        values = {
            'appointments': appointments,
            'page_name': 'appointments',
        }
        return request.render('extranet_doctor.portal_my_appointments', values)
```

---

## 📊 Arquitectura de Datos

### Relaciones con Otros Modelos (Futuro)

```
res.partner (Médico)
    ├── medical.appointment (Citas con pacientes)
    ├── medical.specialty (Especialidades)
    ├── doctor.working.hours (Horarios de atención)
    ├── medical.prescription (Recetas emitidas)
    └── res.partner (Pacientes atendidos) [Many2many]
```

### Flujo de Datos

```
Usuario crea médico desde menú
    ↓
Se establece is_doctor = True
    ↓
Se establece enable_portal_go = True
    ↓
Se invita al portal
    ↓
Médico accede a /my
    ↓
extranet detecta is_doctor = True (prioridad alta)
    ↓
Renderiza portal_doctor_home
```

---

## ✅ Ventajas de esta Arquitectura

### Prioridad en Portales
- ✅ Los médicos tienen **prioridad más alta** en el sistema de portales
- ✅ Un usuario médico+paciente siempre ve el portal de médico
- ✅ Refleja la jerarquía real del sistema de salud

### Independencia
- ✅ Puede desarrollarse sin afectar a pacientes o administrativos
- ✅ Puede instalarse/desinstalarse independientemente
- ✅ Puede actualizarse sin riesgo para otros módulos

### Escalabilidad
- ✅ Fácil agregar especialidades, horarios, agenda
- ✅ Fácil integrar con sistema de citas
- ✅ Fácil agregar reportes médicos

---

## 🔒 Seguridad (Pendiente)

### Record Rules Recomendadas

```xml
<!-- security/ir.model.access.csv -->
<record id="rule_doctor_all_patients" model="ir.rule">
    <field name="name">Médicos: Ver todos los pacientes</field>
    <field name="model_id" ref="base.model_res_partner"/>
    <field name="domain_force">[('is_patient', '=', True)]</field>
    <field name="groups" eval="[(4, ref('base.group_portal'))]"/>
    <field name="perm_read" eval="True"/>
    <field name="perm_write" eval="False"/>
</record>

<record id="rule_doctor_own_appointments" model="ir.rule">
    <field name="name">Médicos: Solo sus propias citas</field>
    <field name="model_id" ref="model_medical_appointment"/>
    <field name="domain_force">[('doctor_id', '=', user.partner_id.id)]</field>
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
- ✅ Prioridad más alta en sistema de portales

### Pendiente (Desarrollo Futuro)
- ⬜ Agregar campo matrícula médica
- ⬜ Crear modelo de especialidades
- ⬜ Implementar sistema de horarios
- ⬜ Desarrollar agenda completa
- ⬜ Integrar con sistema de citas
- ⬜ Crear vistas de pacientes
- ⬜ Implementar seguridad (record rules)
- ⬜ Agregar reportes médicos
- ⬜ Crear tests unitarios

---

## 🔄 Relación con Otros Módulos

### Módulos Hermanos
- `extranet_patient` → Módulo de pacientes
- `extranet_admin` → Módulo de administrativos

### Posibles Módulos Complementarios
- `extranet_appointments` → Sistema de citas (médicos + pacientes)
- `extranet_prescriptions` → Recetas médicas
- `extranet_medical_records` → Historiales médicos
- `extranet_specialties` → Gestión de especialidades

---

## 📚 Referencias

- [Módulo Base: extranet](../extranet/README.md)
- [Módulo Hermano: extranet_patient](../extranet_patient/README.md)
- [Odoo Portal Documentation](https://www.odoo.com/documentation/19.0/developer/reference/frontend/portal.html)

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
**Prioridad de Portal:** ALTA (1)
