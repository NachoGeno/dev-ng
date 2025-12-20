# Archivos Demo en Módulos Odoo

Documentación completa sobre archivos de demostración (demo data) en módulos Odoo para facilitar pruebas y desarrollo.

---

## 📋 Índice

1. [¿Qué son los Archivos Demo?](#qué-son-los-archivos-demo)
2. [Estructura y Ubicación](#estructura-y-ubicación)
3. [Configuración en __manifest__.py](#configuración-en-manifestpy)
4. [Tipos de Datos Demo](#tipos-de-datos-demo)
5. [Ejemplos Prácticos](#ejemplos-prácticos)
6. [Mejores Prácticas](#mejores-prácticas)
7. [Orden de Carga](#orden-de-carga)
8. [Troubleshooting](#troubleshooting)

---

## 🎯 ¿Qué son los Archivos Demo?

Los archivos demo son archivos XML que contienen **datos de ejemplo** que se cargan automáticamente cuando:
- Se instala el módulo con la opción "demo data" activada
- Se ejecuta Odoo con `--demo=all`
- Se necesita probar funcionalidades sin datos reales

### **Propósitos Principales**

1. ✅ **Desarrollo**: Probar funcionalidades durante el desarrollo
2. ✅ **Testing**: Ejecutar tests automatizados con datos consistentes
3. ✅ **Demos**: Mostrar el módulo a clientes con datos realistas
4. ✅ **Documentación**: Ejemplificar casos de uso
5. ✅ **Onboarding**: Facilitar el aprendizaje del sistema

### **Diferencia con Data Files**

| Característica | Data Files | Demo Files |
|----------------|------------|------------|
| **Carga** | Siempre | Solo si demo=True |
| **Propósito** | Datos esenciales | Datos de ejemplo |
| **Actualización** | Se actualiza | No se actualiza |
| **Producción** | Sí | No |
| **Ejemplos** | Vistas, menús, permisos | Registros de ejemplo |

---

## 📁 Estructura y Ubicación

### **Estructura Recomendada**

```
mi_modulo/
├── __init__.py
├── __manifest__.py
├── models/
│   └── ...
├── views/
│   └── ...
├── data/
│   ├── security.xml          # Datos esenciales
│   └── mail_templates.xml    # Datos esenciales
└── demo/
    ├── res_partner_demo.xml       # Contactos de ejemplo
    ├── medical_specialty_demo.xml # Especialidades de ejemplo
    ├── medical_doctor_demo.xml    # Médicos de ejemplo
    ├── medical_patient_demo.xml   # Pacientes de ejemplo
    └── medical_appointment_demo.xml # Turnos de ejemplo
```

### **Convenciones de Nombres**

- **Carpeta**: `demo/` en la raíz del módulo
- **Archivos**: `{modelo}_demo.xml`
- **IDs externos**: `demo_{nombre_descriptivo}`

---

## ⚙️ Configuración en __manifest__.py

### **Ejemplo Básico**

```python
{
    'name': 'Medical Turnos',
    'version': '19.0.1.0.0',
    
    # Datos esenciales (siempre se cargan)
    'data': [
        'security/ir.model.access.csv',
        'views/medical_appointment_views.xml',
        'data/mail_templates.xml',
    ],
    
    # Datos de demostración (solo si demo=True)
    'demo': [
        'demo/res_partner_demo.xml',
        'demo/medical_specialty_demo.xml',
        'demo/medical_doctor_demo.xml',
        'demo/medical_patient_demo.xml',
        'demo/medical_appointment_demo.xml',
    ],
}
```

### **Orden de Carga**

El orden en el array `demo` es **crítico** debido a dependencias:

```python
'demo': [
    # 1. Primero: Datos base sin dependencias
    'demo/res_partner_demo.xml',
    'demo/medical_specialty_demo.xml',
    
    # 2. Luego: Datos que dependen de los anteriores
    'demo/medical_doctor_demo.xml',      # Depende de res.partner y specialty
    'demo/medical_patient_demo.xml',     # Depende de res.partner
    
    # 3. Finalmente: Datos que dependen de todo
    'demo/medical_appointment_demo.xml', # Depende de doctor y patient
]
```

---

## 📝 Tipos de Datos Demo

### **1. Datos Maestros**

Registros fundamentales que otros datos necesitan.

**Ejemplo: Especialidades Médicas**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data noupdate="1">
        <!-- noupdate="1" evita que se actualicen en upgrades -->
        
        <record id="demo_specialty_cardiology" model="medical.specialty">
            <field name="code">CARD</field>
            <field name="name">Cardiología</field>
            <field name="description">Especialidad en enfermedades del corazón</field>
        </record>
        
        <record id="demo_specialty_pediatrics" model="medical.specialty">
            <field name="code">PED</field>
            <field name="name">Pediatría</field>
            <field name="description">Especialidad en salud infantil</field>
        </record>
        
        <record id="demo_specialty_traumatology" model="medical.specialty">
            <field name="code">TRAU</field>
            <field name="name">Traumatología</field>
            <field name="description">Especialidad en lesiones del sistema musculoesquelético</field>
        </record>
    </data>
</odoo>
```

### **2. Contactos (res.partner)**

Médicos, pacientes, administrativos de ejemplo.

**Ejemplo: Médicos**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data noupdate="1">
        <!-- Médico Cardiólogo -->
        <record id="demo_doctor_garcia" model="res.partner">
            <field name="name">Dr. Juan García</field>
            <field name="email">juan.garcia@hospital.com</field>
            <field name="phone">+54 387 4123456</field>
            <field name="vat">20123456789</field>
            <field name="is_doctor" eval="True"/>
            <field name="doctor_license_number">MP-12345</field>
            <field name="specialty_ids" eval="[(6, 0, [ref('demo_specialty_cardiology')])]"/>
        </record>
        
        <!-- Médica Pediatra -->
        <record id="demo_doctor_martinez" model="res.partner">
            <field name="name">Dra. María Martínez</field>
            <field name="email">maria.martinez@hospital.com</field>
            <field name="phone">+54 387 4123457</field>
            <field name="vat">27234567890</field>
            <field name="is_doctor" eval="True"/>
            <field name="doctor_license_number">MP-23456</field>
            <field name="specialty_ids" eval="[(6, 0, [ref('demo_specialty_pediatrics')])]"/>
        </record>
    </data>
</odoo>
```

**Ejemplo: Pacientes**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data noupdate="1">
        <!-- Paciente 1 -->
        <record id="demo_patient_lopez" model="res.partner">
            <field name="name">Carlos López</field>
            <field name="email">carlos.lopez@email.com</field>
            <field name="phone">+54 387 5123456</field>
            <field name="vat">20345678901</field>
            <field name="is_patient" eval="True"/>
            <field name="patient_birth_date">1985-03-15</field>
            <field name="patient_blood_type">a+</field>
            <field name="patient_emergency_contact">Ana López (Esposa)</field>
            <field name="patient_emergency_phone">+54 387 5123457</field>
        </record>
        
        <!-- Paciente 2 -->
        <record id="demo_patient_rodriguez" model="res.partner">
            <field name="name">Laura Rodríguez</field>
            <field name="email">laura.rodriguez@email.com</field>
            <field name="phone">+54 387 5234567</field>
            <field name="vat">27456789012</field>
            <field name="is_patient" eval="True"/>
            <field name="patient_birth_date">1992-07-22</field>
            <field name="patient_blood_type">o+</field>
            <field name="patient_allergies">Penicilina</field>
        </record>
        
        <!-- Paciente Pediátrico -->
        <record id="demo_patient_gomez" model="res.partner">
            <field name="name">Sofía Gómez</field>
            <field name="email">contacto.gomez@email.com</field>
            <field name="phone">+54 387 5345678</field>
            <field name="vat">45678901234</field>
            <field name="is_patient" eval="True"/>
            <field name="patient_birth_date">2018-11-10</field>
            <field name="patient_blood_type">ab+</field>
            <field name="patient_emergency_contact">Roberto Gómez (Padre)</field>
            <field name="patient_emergency_phone">+54 387 5345679</field>
        </record>
    </data>
</odoo>
```

### **3. Registros Transaccionales**

Datos que representan operaciones o eventos.

**Ejemplo: Turnos Médicos**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data noupdate="1">
        <!-- Turno Confirmado -->
        <record id="demo_appointment_001" model="medical.appointment">
            <field name="name">TURNO-001</field>
            <field name="doctor_id" ref="demo_doctor_garcia"/>
            <field name="patient_id" ref="demo_patient_lopez"/>
            <field name="specialty_id" ref="demo_specialty_cardiology"/>
            <field name="appointment_date" eval="(datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')"/>
            <field name="appointment_time" eval="9.0"/>  <!-- 9:00 AM -->
            <field name="duration" eval="30"/>
            <field name="state">confirmed</field>
        </record>
        
        <!-- Turno Reservado -->
        <record id="demo_appointment_002" model="medical.appointment">
            <field name="name">TURNO-002</field>
            <field name="doctor_id" ref="demo_doctor_martinez"/>
            <field name="patient_id" ref="demo_patient_gomez"/>
            <field name="specialty_id" ref="demo_specialty_pediatrics"/>
            <field name="appointment_date" eval="(datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d')"/>
            <field name="appointment_time" eval="10.5"/>  <!-- 10:30 AM -->
            <field name="duration" eval="30"/>
            <field name="state">reserved</field>
        </record>
        
        <!-- Turno Pasado (Finalizado) -->
        <record id="demo_appointment_003" model="medical.appointment">
            <field name="name">TURNO-003</field>
            <field name="doctor_id" ref="demo_doctor_garcia"/>
            <field name="patient_id" ref="demo_patient_rodriguez"/>
            <field name="specialty_id" ref="demo_specialty_cardiology"/>
            <field name="appointment_date" eval="(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')"/>
            <field name="appointment_time" eval="14.0"/>  <!-- 2:00 PM -->
            <field name="duration" eval="30"/>
            <field name="state">done</field>
        </record>
        
        <!-- Turno Disponible (Draft) -->
        <record id="demo_appointment_004" model="medical.appointment">
            <field name="name">TURNO-004</field>
            <field name="doctor_id" ref="demo_doctor_martinez"/>
            <field name="specialty_id" ref="demo_specialty_pediatrics"/>
            <field name="appointment_date" eval="(datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')"/>
            <field name="appointment_time" eval="11.0"/>  <!-- 11:00 AM -->
            <field name="duration" eval="30"/>
            <field name="state">draft</field>
        </record>
    </data>
</odoo>
```

### **4. Configuraciones**

Parámetros del sistema, agendas, etc.

**Ejemplo: Agendas Médicas**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data noupdate="1">
        <!-- Agenda Dr. García - Cardiología -->
        <record id="demo_agenda_garcia_cardio" model="medical.agenda">
            <field name="doctor_id" ref="demo_doctor_garcia"/>
            <field name="monday" eval="True"/>
            <field name="wednesday" eval="True"/>
            <field name="friday" eval="True"/>
            <field name="time_from" eval="9.0"/>   <!-- 9:00 AM -->
            <field name="time_to" eval="13.0"/>    <!-- 1:00 PM -->
            <field name="slot_duration" eval="30"/>
            <field name="date_from" eval="datetime.now().strftime('%Y-%m-%d')"/>
        </record>
        
        <!-- Agenda Dra. Martínez - Pediatría -->
        <record id="demo_agenda_martinez_ped" model="medical.agenda">
            <field name="doctor_id" ref="demo_doctor_martinez"/>
            <field name="tuesday" eval="True"/>
            <field name="thursday" eval="True"/>
            <field name="time_from" eval="10.0"/>  <!-- 10:00 AM -->
            <field name="time_to" eval="14.0"/>    <!-- 2:00 PM -->
            <field name="slot_duration" eval="30"/>
            <field name="date_from" eval="datetime.now().strftime('%Y-%m-%d')"/>
        </record>
    </data>
</odoo>
```

---

## 🎨 Ejemplos Prácticos

### **Ejemplo Completo: Módulo Medical Turnos**

**Estructura de archivos demo:**

```
medical_turnos/
└── demo/
    ├── res_partner_demo.xml          # 10 médicos, 20 pacientes
    ├── medical_specialty_demo.xml    # 10 especialidades
    ├── medical_office_demo.xml       # 5 consultorios
    ├── medical_agenda_demo.xml       # Agendas para cada médico
    └── medical_appointment_demo.xml  # 50 turnos en diferentes estados
```

**__manifest__.py:**

```python
{
    'name': 'Medical Turnos',
    'version': '19.0.2.0.0',
    'demo': [
        'demo/medical_specialty_demo.xml',
        'demo/medical_office_demo.xml',
        'demo/res_partner_demo.xml',
        'demo/medical_agenda_demo.xml',
        'demo/medical_appointment_demo.xml',
    ],
}
```

### **Uso de eval() para Datos Dinámicos**

```xml
<!-- Fecha actual -->
<field name="date" eval="datetime.now().strftime('%Y-%m-%d')"/>

<!-- Fecha futura (7 días) -->
<field name="date" eval="(datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')"/>

<!-- Fecha pasada (30 días) -->
<field name="date" eval="(datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')"/>

<!-- Booleano -->
<field name="active" eval="True"/>

<!-- Número -->
<field name="quantity" eval="10"/>

<!-- Many2one (referencia) -->
<field name="partner_id" ref="demo_patient_lopez"/>

<!-- Many2many (lista de IDs) -->
<field name="specialty_ids" eval="[(6, 0, [ref('demo_specialty_cardiology'), ref('demo_specialty_traumatology')])]"/>

<!-- One2many (crear registros relacionados) -->
<field name="line_ids" eval="[(0, 0, {'name': 'Línea 1', 'quantity': 5})]"/>
```

---

## ✅ Mejores Prácticas

### **1. Nomenclatura Clara**

```xml
<!-- ✅ BIEN: ID descriptivo -->
<record id="demo_doctor_garcia_cardiology" model="res.partner">

<!-- ❌ MAL: ID genérico -->
<record id="demo_partner_1" model="res.partner">
```

### **2. Usar noupdate="1"**

```xml
<!-- ✅ BIEN: No se actualiza en upgrades -->
<data noupdate="1">
    <record id="demo_patient_lopez" model="res.partner">
        ...
    </record>
</data>

<!-- ❌ MAL: Se sobreescribe en cada upgrade -->
<data>
    <record id="demo_patient_lopez" model="res.partner">
        ...
    </record>
</data>
```

### **3. Datos Realistas**

```xml
<!-- ✅ BIEN: Datos realistas -->
<record id="demo_patient_lopez" model="res.partner">
    <field name="name">Carlos López</field>
    <field name="email">carlos.lopez@email.com</field>
    <field name="phone">+54 387 5123456</field>
    <field name="patient_birth_date">1985-03-15</field>
</record>

<!-- ❌ MAL: Datos de prueba genéricos -->
<record id="demo_patient_1" model="res.partner">
    <field name="name">Test Patient 1</field>
    <field name="email">test1@test.com</field>
</record>
```

### **4. Cobertura de Estados**

Incluir registros en todos los estados posibles:

```xml
<!-- Estado: draft -->
<record id="demo_appointment_draft" model="medical.appointment">
    <field name="state">draft</field>
</record>

<!-- Estado: reserved -->
<record id="demo_appointment_reserved" model="medical.appointment">
    <field name="state">reserved</field>
</record>

<!-- Estado: confirmed -->
<record id="demo_appointment_confirmed" model="medical.appointment">
    <field name="state">confirmed</field>
</record>

<!-- Estado: done -->
<record id="demo_appointment_done" model="medical.appointment">
    <field name="state">done</field>
</record>

<!-- Estado: canceled -->
<record id="demo_appointment_canceled" model="medical.appointment">
    <field name="state">canceled</field>
</record>
```

### **5. Comentarios Descriptivos**

```xml
<!-- ✅ BIEN: Comentarios claros -->
<!-- Turno para pruebas de confirmación automática -->
<record id="demo_appointment_auto_confirm" model="medical.appointment">
    ...
</record>

<!-- Paciente con alergias múltiples para pruebas de alertas -->
<record id="demo_patient_allergic" model="res.partner">
    <field name="patient_allergies">Penicilina, Aspirina, Ibuprofeno</field>
</record>
```

### **6. Cantidad Adecuada**

| Tipo de Dato | Cantidad Recomendada |
|--------------|---------------------|
| Maestros (especialidades, oficinas) | 5-10 |
| Usuarios (médicos, pacientes) | 10-20 |
| Transaccionales (turnos, eventos) | 20-50 |
| Configuraciones (agendas) | 5-10 |

---

## 🔄 Orden de Carga

### **Reglas de Dependencia**

1. **Primero**: Datos sin dependencias externas
2. **Segundo**: Datos que dependen de los primeros
3. **Tercero**: Datos transaccionales

### **Ejemplo de Orden Correcto**

```python
'demo': [
    # Nivel 1: Sin dependencias
    'demo/medical_specialty_demo.xml',
    'demo/medical_office_demo.xml',
    
    # Nivel 2: Dependen de nivel 1
    'demo/res_partner_demo.xml',  # Médicos con especialidades
    
    # Nivel 3: Dependen de nivel 2
    'demo/medical_agenda_demo.xml',  # Agendas de médicos
    
    # Nivel 4: Dependen de todo
    'demo/medical_appointment_demo.xml',  # Turnos con médicos y pacientes
]
```

---

## 🐛 Troubleshooting

### **Error: External ID not found**

**Problema:**
```
ValueError: External ID not found in the system: medical_turnos.demo_specialty_cardiology
```

**Solución:**
- Verificar que el archivo con ese ID se cargue **antes** en el array `demo`
- Verificar que el ID esté correctamente escrito
- Verificar que el módulo que define el ID esté instalado

### **Error: Constraint violation**

**Problema:**
```
IntegrityError: duplicate key value violates unique constraint
```

**Solución:**
- Usar IDs externos únicos
- Verificar que no haya registros duplicados
- Revisar constraints del modelo

### **Datos no se cargan**

**Problema:**
Los datos demo no aparecen después de instalar el módulo.

**Solución:**
1. Verificar que Odoo se ejecute con `--demo=all`
2. Verificar que los archivos estén en el array `demo` del manifest
3. Desinstalar y reinstalar el módulo
4. Revisar logs de Odoo para errores

### **Datos se actualizan en cada upgrade**

**Problema:**
Los datos demo se sobreescriben al actualizar el módulo.

**Solución:**
- Usar `<data noupdate="1">` en los archivos demo
- Esto evita que se actualicen registros ya modificados

---

## 📚 Recursos Adicionales

- [Odoo Documentation - Demo Data](https://www.odoo.com/documentation/19.0/developer/reference/backend/data.html)
- [Odoo Documentation - Data Files](https://www.odoo.com/documentation/19.0/developer/tutorials/getting_started/03_basicmodel.html#data-files)

---

**Última actualización**: Diciembre 2024  
**Versión**: 1.0.0
