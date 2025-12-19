# ESTRUCTURA COMPLETA DE MÓDULOS
## Sistema de Gestión de Turnos Médicos

---

## 1. medical_appointment (Módulo Core)

```
medical_appointment/
│
├── __init__.py
├── __manifest__.py
│
├── models/
│   ├── __init__.py
│   ├── res_partner.py                    # Extensión res.partner
│   ├── medical_appointment.py            # Modelo principal
│   ├── medical_agenda.py                 # Agendas médicas
│   ├── medical_agenda_block.py           # Bloques de agenda
│   └── medical_appointment_config.py     # Configuraciones
│
├── views/
│   ├── medical_appointment_views.xml     # Vistas de turnos
│   ├── medical_agenda_views.xml          # Vistas de agendas
│   ├── medical_agenda_block_views.xml    # Vistas de bloques
│   ├── res_partner_views.xml             # Extensión vistas partner
│   ├── menu.xml                          # Menús backend
│   └── templates.xml                     # Templates web público
│
├── wizards/
│   ├── __init__.py
│   ├── medical_appointment_cancel_wizard.py
│   └── medical_appointment_cancel_wizard_views.xml
│
├── controllers/
│   ├── __init__.py
│   └── main.py                           # Controlador web público
│
├── security/
│   ├── ir.model.access.csv               # Permisos de acceso
│   └── security.xml                      # Grupos y reglas
│
├── data/
│   ├── ir_sequence.xml                   # Secuencias
│   ├── ir_cron.xml                       # Tareas programadas
│   └── mail_templates.xml                # Templates de email
│
├── static/
│   ├── description/
│   │   ├── icon.png
│   │   └── index.html
│   │
│   ├── src/
│   │   ├── css/
│   │   │   ├── appointment.css
│   │   │   └── web_booking.css
│   │   │
│   │   └── js/
│   │       ├── appointment_calendar.js
│   │       └── web_booking.js
│   │
│   └── img/
│       └── calendar_icons/
│
└── README.md
```

### 1.1 Contenido de __manifest__.py

```python
{
    'name': 'Medical Appointment',
    'version': '19.0.1.0.0',
    'category': 'Healthcare',
    'summary': 'Sistema de Gestión de Turnos Médicos',
    'description': """
        Sistema completo de gestión de turnos médicos
        ==============================================
        
        Características:
        * Gestión de agendas médicas
        * Reserva de turnos (backend y web público)
        * Sistema de confirmación y recordatorios
        * Control de estados de turnos
        * Bloques de agenda (vacaciones, licencias)
        * Validaciones de DNI, email, teléfono
        * Notificaciones por email
    """,
    'author': 'Tu Empresa',
    'website': 'https://www.tuempresa.com',
    'license': 'LGPL-3',
    'depends': [
        'extranet',
        'medical_prestadora',
        'mail',
        'calendar',
        'portal',
    ],
    'data': [
        # Security
        'security/security.xml',
        'security/ir.model.access.csv',
        
        # Data
        'data/ir_sequence.xml',
        'data/ir_cron.xml',
        'data/mail_templates.xml',
        
        # Views
        'views/menu.xml',
        'views/medical_appointment_views.xml',
        'views/medical_agenda_views.xml',
        'views/medical_agenda_block_views.xml',
        'views/res_partner_views.xml',
        'views/templates.xml',
        
        # Wizards
        'wizards/medical_appointment_cancel_wizard_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'medical_appointment/static/src/css/appointment.css',
            'medical_appointment/static/src/js/appointment_calendar.js',
        ],
        'web.assets_frontend': [
            'medical_appointment/static/src/css/web_booking.css',
            'medical_appointment/static/src/js/web_booking.js',
        ],
    },
    'demo': [],
    'installable': True,
    'application': True,
    'auto_install': False,
}
```

---

## 2. medical_prestadora (Obras Sociales)

```
medical_prestadora/
│
├── __init__.py
├── __manifest__.py
│
├── models/
│   ├── __init__.py
│   └── medical_prestadora.py
│
├── views/
│   ├── medical_prestadora_views.xml
│   └── menu.xml
│
├── security/
│   ├── ir.model.access.csv
│   └── security.xml
│
├── data/
│   └── medical_prestadora_data.xml        # Datos iniciales
│
├── static/
│   └── description/
│       ├── icon.png
│       └── index.html
│
└── README.md
```

### 2.1 Contenido de __manifest__.py

```python
{
    'name': 'Medical Prestadora',
    'version': '19.0.1.0.0',
    'category': 'Healthcare',
    'summary': 'Gestión de Obras Sociales y Prepagas',
    'description': """
        Gestión de Obras Sociales y Prepagas
        =====================================
        
        Características:
        * CRUD de prestadoras
        * Gestión de planes médicos
        * Las relaciones con médicos y pacientes NO se definen aquí directamente.
        
        Nota: Las relaciones entre prestadoras y médicos/pacientes se gestionan mediante un módulo intermedio dedicado (`medical_doctor_prestadora`) y/o futuros módulos específicos. No existen relaciones Many2many directas en este módulo.
    """,
    'author': 'Tu Empresa',
    'website': 'https://www.tuempresa.com',
    'license': 'LGPL-3',
    'depends': [
        'extranet',
        'mail',
    ],
    'data': [
        # Security
        'security/security.xml',
        'security/ir.model.access.csv',
        
        # Data
        'data/medical_prestadora_data.xml',
        
        # Views
        'views/menu.xml',
        'views/medical_prestadora_views.xml',
    ],
    'demo': [],
    'installable': True,
    'application': False,
    'auto_install': False,
}
```

---

## 2.2 medical_doctor_prestadora (Relación Médico–Prestadora)

Módulo OBLIGATORIO para la definición de relaciones económicas y contractuales entre médicos y prestadoras. Este módulo es la única fuente de verdad para la relación médico–prestadora y centraliza las condiciones (honorarios, plus, convenios, etc.).

**Características:**
* Define la relación contractual y económica entre médicos y prestadoras.
* Es el único lugar donde se define la relación Many2many entre médicos y prestadoras.
* Puede ser extendido para gestionar condiciones específicas (por ejemplo, plus).
* El módulo `medical_appointment` sólo consulta esta relación, nunca la define.

**Estructura mínima:**
```
medical_doctor_prestadora/
│
├── __init__.py
├── __manifest__.py
│
├── models/
│   └── medical_doctor_prestadora.py
│
├── views/
│   └── medical_doctor_prestadora_views.xml
│
├── security/
│   └── ir.model.access.csv
│
└── README.md
```

---

---

## 3. extranet_admin_appointment (Bridge Admin)

Este módulo DEBE seguir el estándar visual y estructural definido por `extranet_admin_qr_dxi`. Es obligatorio reutilizar el componente `.medical-tool-card` para las cards principales del grid, sin permitirse layouts alternativos.

```
extranet_admin_appointment/
│
├── __init__.py
├── __manifest__.py
│
├── controllers/
│   ├── __init__.py
│   └── main.py                           # Controlador portal admin
│
├── views/
│   ├── portal_templates.xml              # Templates portal
│   └── menu.xml                          # Menús portal
│
├── security/
│   └── ir.model.access.csv
│
├── static/
│   ├── description/
│   │   ├── icon.png
│   │   └── index.html
│   │
│   └── src/
│       ├── css/
│       │   └── admin_appointment.css
│       │
│       └── js/
│           └── admin_appointment.js
│
└── README.md
```

### 3.1 Contenido de __manifest__.py

```python
{
    'name': 'Extranet Admin - Appointments',
    'version': '19.0.1.0.0',
    'category': 'Healthcare',
    'summary': 'Integración de Turnos en Portal Administrativo',
    'description': """
        Integración de Turnos en Portal Administrativo
        ===============================================
        
        Módulo bridge que integra el sistema de turnos médicos
        en el portal administrativo usando el patrón de grid de cards.
    """,
    'author': 'Tu Empresa',
    'website': 'https://www.tuempresa.com',
    'license': 'LGPL-3',
    'depends': [
        'extranet_admin',
        'medical_appointment',
    ],
    'data': [
        # Security
        'security/ir.model.access.csv',
        
        # Views
        'views/menu.xml',
        'views/portal_templates.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'extranet_admin_appointment/static/src/css/admin_appointment.css',
            'extranet_admin_appointment/static/src/js/admin_appointment.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
```

### 3.2 Estructura de Templates

```xml
<!-- views/portal_templates.xml -->

<odoo>
    <!-- Grid de Cards Principal (UI Standard Obligatorio) -->
    <template id="portal_admin_appointment_home" 
              name="Admin Portal - Appointments Home">
        <t t-call="portal.portal_layout">
            <t t-set="breadcrumbs_searchbar" t-value="True"/>
            
            <div class="container mt-4">
                <h1 class="mb-4">Gestión de Turnos Médicos</h1>
                
                <!-- Grid de Cards -->
                <div class="row">
                    <!--
                        IMPORTANTE: Cada card debe reutilizar el componente `.medical-tool-card` según el estándar visual de extranet_admin_qr_dxi.
                        Las cards pueden estar deshabilitadas o mostrar "Próximamente" según la funcionalidad.
                    -->
                    <!-- Card: Gestión de Turnos -->
                    <div class="col-md-4 mb-4">
                        <div class="card h-100 shadow-sm medical-tool-card">
                            <div class="card-body text-center">
                                <i class="fa fa-calendar fa-3x mb-3 text-primary"></i>
                                <h5 class="card-title">Gestión de Turnos</h5>
                                <p class="card-text">Ver y gestionar todos los turnos médicos</p>
                                <a href="/my/appointments" class="btn btn-primary">
                                    Acceder
                                </a>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Card: Gestión de Agendas -->
                    <div class="col-md-4 mb-4">
                        <div class="card h-100 shadow-sm medical-tool-card">
                            <div class="card-body text-center">
                                <i class="fa fa-clock-o fa-3x mb-3 text-success"></i>
                                <h5 class="card-title">Gestión de Agendas</h5>
                                <p class="card-text">Configurar horarios de atención</p>
                                <a href="/my/agendas" class="btn btn-success">
                                    Acceder
                                </a>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Card: Bloques de Agenda -->
                    <div class="col-md-4 mb-4">
                        <div class="card h-100 shadow-sm medical-tool-card">
                            <div class="card-body text-center">
                                <i class="fa fa-ban fa-3x mb-3 text-warning"></i>
                                <h5 class="card-title">Bloques de Agenda</h5>
                                <p class="card-text">Gestionar vacaciones y licencias</p>
                                <a href="/my/agenda-blocks" class="btn btn-warning">
                                    Acceder
                                </a>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Card: Obras Sociales -->
                    <div class="col-md-4 mb-4">
                        <div class="card h-100 shadow-sm medical-tool-card">
                            <div class="card-body text-center">
                                <i class="fa fa-hospital-o fa-3x mb-3 text-info"></i>
                                <h5 class="card-title">Obras Sociales</h5>
                                <p class="card-text">Gestionar prestadoras médicas</p>
                                <a href="/my/prestadoras" class="btn btn-info">
                                    Acceder
                                </a>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Card: Reportes -->
                    <div class="col-md-4 mb-4">
                        <div class="card h-100 shadow-sm medical-tool-card">
                            <div class="card-body text-center">
                                <i class="fa fa-bar-chart fa-3x mb-3 text-secondary"></i>
                                <h5 class="card-title">Reportes</h5>
                                <p class="card-text">Estadísticas y métricas</p>
                                <a href="/my/appointment-reports" class="btn btn-secondary">
                                    Acceder
                                </a>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Card: Configuración -->
                    <div class="col-md-4 mb-4">
                        <div class="card h-100 shadow-sm medical-tool-card">
                            <div class="card-body text-center">
                                <i class="fa fa-cog fa-3x mb-3 text-dark"></i>
                                <h5 class="card-title">Configuración</h5>
                                <p class="card-text">Parámetros del sistema</p>
                                <a href="/my/appointment-config" class="btn btn-dark">
                                    Acceder
                                </a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </t>
    </template>
    
    <!-- Vista de Lista de Turnos -->
    <template id="portal_admin_appointments_list" 
              name="Admin Portal - Appointments List">
        <t t-call="portal.portal_layout">
            <div class="container mt-4">
                <h1 class="mb-4">Turnos Médicos</h1>
                
                <!-- Filtros -->
                <div class="card mb-4">
                    <div class="card-body">
                        <form method="get" class="form-inline">
                            <input type="date" name="date_from" class="form-control mr-2" 
                                   placeholder="Desde"/>
                            <input type="date" name="date_to" class="form-control mr-2" 
                                   placeholder="Hasta"/>
                            <select name="state" class="form-control mr-2">
                                <option value="">Todos los estados</option>
                                <option value="reserved">Reservado</option>
                                <option value="confirmed">Confirmado</option>
                                <option value="done">Finalizado</option>
                            </select>
                            <button type="submit" class="btn btn-primary">Filtrar</button>
                        </form>
                    </div>
                </div>
                
                <!-- 
                    ADVERTENCIA: Esta vista tipo tabla debe considerarse TRANSITORIA.
                    Es probable que se reemplace por vistas simplificadas por día o acceso backend.
                    El portal admin NO está destinado a convertirse en un backoffice completo.
                -->
                <!-- Tabla de Turnos -->
                <div class="card">
                    <div class="card-body">
                        <table class="table table-hover">
                            <thead>
                                <tr>
                                    <th>Número</th>
                                    <th>Fecha</th>
                                    <th>Hora</th>
                                    <th>Médico</th>
                                    <th>Paciente</th>
                                    <th>Estado</th>
                                    <th>Acciones</th>
                                </tr>
                            </thead>
                            <tbody>
                                <t t-foreach="appointments" t-as="appointment">
                                    <tr>
                                        <td><t t-esc="appointment.name"/></td>
                                        <td><t t-esc="appointment.appointment_date"/></td>
                                        <td><t t-esc="appointment.appointment_time"/></td>
                                        <td><t t-esc="appointment.doctor_id.name"/></td>
                                        <td><t t-esc="appointment.patient_id.name"/></td>
                                        <td>
                                            <span t-attf-class="badge badge-{{appointment.state}}">
                                                <t t-esc="appointment.state"/>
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
        </t>
    </template>
</odoo>
```

---

## 4. extranet_doctor_appointment (Bridge Doctor)

```
extranet_doctor_appointment/
│
├── __init__.py
├── __manifest__.py
│
├── controllers/
│   ├── __init__.py
│   └── main.py                           # Controlador portal doctor
│
├── views/
│   ├── portal_templates.xml              # Templates portal
│   └── menu.xml                          # Menús portal
│
├── security/
│   └── ir.model.access.csv
│
├── static/
│   ├── description/
│   │   ├── icon.png
│   │   └── index.html
│   │
│   └── src/
│       ├── css/
│       │   └── doctor_appointment.css
│       │
│       └── js/
│           └── doctor_appointment.js
│
└── README.md
```

### 4.1 Contenido de __manifest__.py

```python
{
    'name': 'Extranet Doctor - Appointments',
    'version': '19.0.1.0.0',
    'category': 'Healthcare',
    'summary': 'Integración de Turnos en Portal de Médicos',
    'description': """
        Integración de Turnos en Portal de Médicos
        ===========================================
        
        Módulo bridge que integra el sistema de turnos médicos
        en el portal de médicos.
        
        Características:
        * Vista de agenda personal
        * Gestión de bloques de agenda
        * Vista de turnos del día
        * Confirmación de asistencia
    """,
    'author': 'Tu Empresa',
    'website': 'https://www.tuempresa.com',
    'license': 'LGPL-3',
    'depends': [
        'extranet_doctor',
        'medical_appointment',
    ],
    'data': [
        # Security
        'security/ir.model.access.csv',
        
        # Views
        'views/menu.xml',
        'views/portal_templates.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'extranet_doctor_appointment/static/src/css/doctor_appointment.css',
            'extranet_doctor_appointment/static/src/js/doctor_appointment.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
```

---

## 5. extranet_patient_appointment (Bridge Patient)

```
extranet_patient_appointment/
│
├── __init__.py
├── __manifest__.py
│
├── controllers/
│   ├── __init__.py
│   └── main.py                           # Controlador portal paciente
│
├── views/
│   ├── portal_templates.xml              # Templates portal
│   └── menu.xml                          # Menús portal
│
├── security/
│   └── ir.model.access.csv
│
├── static/
│   ├── description/
│   │   ├── icon.png
│   │   └── index.html
│   │
│   └── src/
│       ├── css/
│       │   └── patient_appointment.css
│       │
│       └── js/
│           └── patient_appointment.js
│
└── README.md
```

### 5.1 Contenido de __manifest__.py

```python
{
    'name': 'Extranet Patient - Appointments',
    'version': '19.0.1.0.0',
    'category': 'Healthcare',
    'summary': 'Integración de Turnos en Portal de Pacientes',
    'description': """
        Integración de Turnos en Portal de Pacientes
        =============================================
        
        Módulo bridge que integra el sistema de turnos médicos
        en el portal de pacientes.
        
        Características:
        * Vista de turnos propios
        * Cancelación de turnos
        * Historial de turnos
    """,
    'author': 'Tu Empresa',
    'website': 'https://www.tuempresa.com',
    'license': 'LGPL-3',
    'depends': [
        'extranet_patient',
        'medical_appointment',
    ],
    'data': [
        # Security
        'security/ir.model.access.csv',
        
        # Views
        'views/menu.xml',
        'views/portal_templates.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'extranet_patient_appointment/static/src/css/patient_appointment.css',
            'extranet_patient_appointment/static/src/js/patient_appointment.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
```

---

## 6. ARCHIVOS DE SEGURIDAD

### 6.1 ir.model.access.csv (medical_appointment)

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_medical_appointment_user,medical.appointment.user,model_medical_appointment,group_medical_appointment_user,1,0,0,0
access_medical_appointment_doctor,medical.appointment.doctor,model_medical_appointment,group_medical_appointment_doctor,1,1,0,0
access_medical_appointment_admin,medical.appointment.admin,model_medical_appointment,group_medical_appointment_admin,1,1,1,0
access_medical_appointment_manager,medical.appointment.manager,model_medical_appointment,group_medical_appointment_manager,1,1,1,1
access_medical_appointment_portal,medical.appointment.portal,model_medical_appointment,base.group_portal,1,0,0,0
access_medical_agenda_user,medical.agenda.user,model_medical_agenda,group_medical_appointment_user,1,0,0,0
access_medical_agenda_doctor,medical.agenda.doctor,model_medical_agenda,group_medical_appointment_doctor,1,1,1,0
access_medical_agenda_admin,medical.agenda.admin,model_medical_agenda,group_medical_appointment_admin,1,1,1,1
access_medical_agenda_manager,medical.agenda.manager,model_medical_agenda,group_medical_appointment_manager,1,1,1,1
access_medical_agenda_block_user,medical.agenda.block.user,model_medical_agenda_block,group_medical_appointment_user,1,0,0,0
access_medical_agenda_block_doctor,medical.agenda.block.doctor,model_medical_agenda_block,group_medical_appointment_doctor,1,1,1,0
access_medical_agenda_block_admin,medical.agenda.block.admin,model_medical_agenda_block,group_medical_appointment_admin,1,1,1,1
access_medical_agenda_block_manager,medical.agenda.block.manager,model_medical_agenda_block,group_medical_appointment_manager,1,1,1,1
```

> **Nota:** El acceso con `base.group_portal` es siempre de sólo lectura. Todas las operaciones de escritura desde el portal deben realizarse a través de controladores controlados que usen `sudo()` y validaciones de negocio. Los usuarios portal nunca deben depender de grupos internos para escalar permisos.

---

## 7. ARCHIVOS DE DATOS

### 7.1 ir_sequence.xml

```xml
<odoo>
    <data noupdate="1">
        <record id="seq_medical_appointment" model="ir.sequence">
            <field name="name">Medical Appointment Sequence</field>
            <field name="code">medical.appointment</field>
            <field name="prefix">TURNO-</field>
            <field name="padding">6</field>
            <field name="number_increment">1</field>
            <field name="number_next">1</field>
        </record>
    </data>
</odoo>
```

### 7.2 ir_cron.xml

```xml
<odoo>
    <data noupdate="1">
        <!-- Cron: Enviar recordatorios -->
        <record id="cron_send_appointment_reminders" model="ir.cron">
            <field name="name">Medical Appointment: Send Reminders</field>
            <field name="model_id" ref="model_medical_appointment"/>
            <field name="state">code</field>
            <field name="code">model._cron_send_reminders()</field>
            <field name="interval_number">1</field>
            <field name="interval_type">days</field>
            <field name="numbercall">-1</field>
            <field name="active">True</field>
            <field name="doall">False</field>
        </record>
        
        <!-- Cron: Cancelar turnos no confirmados -->
        <record id="cron_cancel_unconfirmed_appointments" model="ir.cron">
            <field name="name">Medical Appointment: Cancel Unconfirmed</field>
            <field name="model_id" ref="model_medical_appointment"/>
            <field name="state">code</field>
            <field name="code">model._cron_cancel_unconfirmed()</field>
            <field name="interval_number">1</field>
            <field name="interval_type">days</field>
            <field name="numbercall">-1</field>
            <field name="active">True</field>
            <field name="doall">False</field>
        </record>
    </data>
</odoo>
```

---

## 8. RESUMEN DE DEPENDENCIAS

```
Módulo                          | Depende de
--------------------------------|----------------------------------
medical_prestadora              | extranet, mail
medical_doctor                  | extranet
medical_patient                 | extranet, medical_prestadora
medical_doctor_prestadora       | medical_prestadora, medical_doctor
medical_core                    | medical_doctor, medical_patient
medical_appointment             | medical_core, medical_prestadora, medical_doctor_prestadora, mail, portal
medical_reception               | medical_appointment
extranet_admin_appointment      | extranet_admin, medical_appointment
extranet_admin_reception        | extranet_admin, medical_reception
extranet_doctor_appointment     | extranet_doctor, medical_appointment
extranet_patient_appointment    | extranet_patient, medical_appointment
```

---

## 9. ORDEN DE INSTALACIÓN

1. **medical_prestadora** (catálogo de obras sociales)
2. **medical_doctor** (extensión res.partner para médicos)
3. **medical_patient** (extensión res.partner para pacientes)
4. **medical_doctor_prestadora** (relación médico–prestadora con plus)
5. **medical_core** (specialty, location, agenda, agenda.block)
6. **medical_appointment** (turnos médicos)
7. **medical_reception** (eventos de recepción)
8. **extranet_admin_appointment** (bridge admin - turnos)
9. **extranet_admin_reception** (bridge admin - recepción)
10. **extranet_doctor_appointment** (bridge médico)
11. **extranet_patient_appointment** (bridge paciente)

---

**Documento creado por**: Cascade AI  
**Última actualización**: Diciembre 2024
