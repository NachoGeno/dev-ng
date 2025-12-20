# Archivos de Test en Módulos Odoo

Documentación completa sobre archivos de testing (pruebas automatizadas) en módulos Odoo para garantizar calidad y estabilidad del código.

---

## 📋 Índice

1. [¿Qué son los Tests en Odoo?](#qué-son-los-tests-en-odoo)
2. [Tipos de Tests](#tipos-de-tests)
3. [Estructura y Ubicación](#estructura-y-ubicación)
4. [Configuración Básica](#configuración-básica)
5. [Tests Unitarios](#tests-unitarios)
6. [Tests de Integración](#tests-de-integración)
7. [Tests de UI/Tours](#tests-de-uitours)
8. [Ejecución de Tests](#ejecución-de-tests)
9. [Mejores Prácticas](#mejores-prácticas)
10. [Ejemplos Completos](#ejemplos-completos)
11. [Troubleshooting](#troubleshooting)

---

## 🎯 ¿Qué son los Tests en Odoo?

Los tests son **pruebas automatizadas** que verifican que el código funciona correctamente y que los cambios no introducen errores (regresiones).

### **Beneficios**

1. ✅ **Detección temprana de errores**: Encuentra bugs antes de producción
2. ✅ **Refactorización segura**: Permite modificar código con confianza
3. ✅ **Documentación viva**: Los tests documentan cómo usar el código
4. ✅ **Calidad del código**: Fuerza a escribir código más modular y testeable
5. ✅ **Integración continua**: Permite automatizar validaciones en CI/CD

### **Cuándo Escribir Tests**

- ✅ **Siempre**: Para lógica de negocio crítica
- ✅ **Bugs**: Al corregir un bug (test de regresión)
- ✅ **Nuevas funcionalidades**: Para validar comportamiento esperado
- ✅ **Refactorización**: Antes de modificar código existente
- ✅ **APIs públicas**: Para métodos que otros módulos usan

---

## 📊 Tipos de Tests

### **1. Tests Unitarios (Unit Tests)**

Prueban **funciones o métodos individuales** de forma aislada.

**Características:**
- Rápidos de ejecutar
- No dependen de la base de datos (idealmente)
- Prueban una sola cosa
- Usan mocks para dependencias

**Ejemplo:**
```python
def test_compute_appointment_datetime(self):
    """Test que appointment_datetime se calcula correctamente"""
    appointment = self.env['medical.appointment'].create({
        'appointment_date': '2024-12-20',
        'appointment_time': 14.5,  # 14:30
    })
    expected = datetime(2024, 12, 20, 14, 30)
    self.assertEqual(appointment.appointment_datetime, expected)
```

### **2. Tests de Integración (Integration Tests)**

Prueban **interacción entre múltiples componentes**.

**Características:**
- Más lentos que unitarios
- Usan la base de datos
- Prueban flujos completos
- Verifican integraciones

**Ejemplo:**
```python
def test_appointment_workflow(self):
    """Test del flujo completo de un turno"""
    # Crear turno
    appointment = self.create_appointment()
    self.assertEqual(appointment.state, 'draft')
    
    # Reservar
    appointment.action_reserve()
    self.assertEqual(appointment.state, 'reserved')
    
    # Confirmar
    appointment.action_confirm()
    self.assertEqual(appointment.state, 'confirmed')
```

### **3. Tests de UI/Tours (Frontend Tests)**

Prueban **interfaz de usuario** simulando acciones del usuario.

**Características:**
- Más lentos
- Prueban JavaScript y vistas
- Simulan clicks, navegación, etc.
- Usan framework de tours de Odoo

**Ejemplo:**
```javascript
odoo.define('medical_turnos.tour', function (require) {
    'use strict';
    var tour = require('web_tour.tour');
    
    tour.register('medical_appointment_create', {
        test: true,
        url: '/web',
    }, [
        {
            content: "Abrir menú de turnos",
            trigger: '.o_app[data-menu-xmlid="medical_turnos.menu_medical_root"]',
        },
        // ... más pasos
    ]);
});
```

### **4. Tests de Acceso/Seguridad**

Prueban **permisos y reglas de acceso**.

**Ejemplo:**
```python
def test_patient_cannot_see_other_appointments(self):
    """Test que un paciente solo ve sus propios turnos"""
    # Crear usuario paciente
    patient_user = self.create_patient_user()
    
    # Intentar acceder a turno de otro paciente
    with self.assertRaises(AccessError):
        other_appointment.with_user(patient_user).read(['name'])
```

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
└── tests/
    ├── __init__.py                    # Importa todos los tests
    ├── common.py                      # Clases base y utilidades
    ├── test_medical_appointment.py    # Tests del modelo appointment
    ├── test_medical_agenda.py         # Tests del modelo agenda
    ├── test_appointment_workflow.py   # Tests de flujos
    ├── test_security.py               # Tests de permisos
    └── test_ui.py                     # Tests de interfaz
```

### **Archivo tests/__init__.py**

```python
# -*- coding: utf-8 -*-
from . import common
from . import test_medical_appointment
from . import test_medical_agenda
from . import test_appointment_workflow
from . import test_security
```

### **Archivo tests/common.py**

```python
# -*- coding: utf-8 -*-
from odoo.tests import common

class MedicalTurnosCase(common.TransactionCase):
    """Clase base para tests de medical_turnos"""
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        
        # Crear datos comunes para todos los tests
        cls.specialty = cls.env['medical.specialty'].create({
            'code': 'TEST',
            'name': 'Test Specialty',
        })
        
        cls.doctor = cls.env['res.partner'].create({
            'name': 'Test Doctor',
            'is_doctor': True,
            'doctor_license_number': 'TEST-001',
            'specialty_ids': [(6, 0, [cls.specialty.id])],
        })
        
        cls.patient = cls.env['res.partner'].create({
            'name': 'Test Patient',
            'is_patient': True,
        })
    
    def create_appointment(self, **kwargs):
        """Helper para crear turnos en tests"""
        values = {
            'doctor_id': self.doctor.id,
            'patient_id': self.patient.id,
            'specialty_id': self.specialty.id,
            'appointment_date': '2024-12-20',
            'appointment_time': 10.0,
            'duration': 30,
        }
        values.update(kwargs)
        return self.env['medical.appointment'].create(values)
```

---

## ⚙️ Configuración Básica

### **Decoradores Importantes**

```python
from odoo.tests import tagged, TransactionCase, SingleTransactionCase

# Test estándar (se ejecuta con --test-enable)
class TestAppointment(TransactionCase):
    pass

# Test que se ejecuta solo al instalar el módulo
@tagged('post_install', '-at_install')
class TestAppointmentPostInstall(TransactionCase):
    pass

# Test que se ejecuta al instalar
@tagged('at_install')
class TestAppointmentAtInstall(TransactionCase):
    pass

# Test que NO se ejecuta por defecto (solo con -at_install)
@tagged('-at_install', '-post_install')
class TestAppointmentManual(TransactionCase):
    pass

# Test lento (se omite en ejecución rápida)
@tagged('slow')
class TestAppointmentSlow(TransactionCase):
    pass
```

### **Clases Base Disponibles**

| Clase | Uso | Transacciones |
|-------|-----|---------------|
| `TransactionCase` | Tests estándar | Rollback después de cada test |
| `SingleTransactionCase` | Tests que comparten datos | Rollback al final de la clase |
| `HttpCase` | Tests HTTP/Tours | Servidor HTTP activo |
| `SavepointCase` | Tests con savepoints | Rollback a savepoints |

---

## 🧪 Tests Unitarios

### **Estructura Básica**

```python
# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta

class TestMedicalAppointment(TransactionCase):
    """Tests unitarios para medical.appointment"""
    
    @classmethod
    def setUpClass(cls):
        """Se ejecuta una vez antes de todos los tests"""
        super().setUpClass()
        # Crear datos comunes
        cls.doctor = cls.env['res.partner'].create({
            'name': 'Test Doctor',
            'is_doctor': True,
        })
    
    def setUp(self):
        """Se ejecuta antes de cada test"""
        super().setUp()
        # Preparar datos específicos del test
    
    def test_create_appointment(self):
        """Test creación básica de turno"""
        appointment = self.env['medical.appointment'].create({
            'doctor_id': self.doctor.id,
            'appointment_date': '2024-12-20',
            'appointment_time': 10.0,
        })
        self.assertTrue(appointment.id)
        self.assertEqual(appointment.state, 'draft')
    
    def test_appointment_name_sequence(self):
        """Test que el nombre se genera automáticamente"""
        appointment = self.env['medical.appointment'].create({
            'doctor_id': self.doctor.id,
            'appointment_date': '2024-12-20',
        })
        self.assertTrue(appointment.name)
        self.assertRegex(appointment.name, r'^TURNO-\d+$')
    
    def test_compute_appointment_datetime(self):
        """Test cálculo de datetime"""
        appointment = self.env['medical.appointment'].create({
            'doctor_id': self.doctor.id,
            'appointment_date': '2024-12-20',
            'appointment_time': 14.5,  # 14:30
        })
        expected = datetime(2024, 12, 20, 14, 30)
        self.assertEqual(appointment.appointment_datetime, expected)
    
    def test_duration_must_be_positive(self):
        """Test validación de duración positiva"""
        with self.assertRaises(ValidationError):
            self.env['medical.appointment'].create({
                'doctor_id': self.doctor.id,
                'appointment_date': '2024-12-20',
                'duration': -10,
            })
    
    def test_appointment_date_required(self):
        """Test que appointment_date es obligatorio"""
        with self.assertRaises(ValidationError):
            self.env['medical.appointment'].create({
                'doctor_id': self.doctor.id,
            })
```

### **Assertions Comunes**

```python
# Igualdad
self.assertEqual(value1, value2)
self.assertNotEqual(value1, value2)

# Booleanos
self.assertTrue(condition)
self.assertFalse(condition)

# Existencia
self.assertIsNone(value)
self.assertIsNotNone(value)

# Contenido
self.assertIn(item, container)
self.assertNotIn(item, container)

# Excepciones
with self.assertRaises(ValidationError):
    # código que debe lanzar excepción

# Regex
self.assertRegex(text, pattern)

# Recordsets
self.assertEqual(len(recordset), 5)
self.assertIn(record, recordset)
```

---

## 🔗 Tests de Integración

### **Test de Workflow Completo**

```python
# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase
from datetime import datetime, timedelta

class TestAppointmentWorkflow(TransactionCase):
    """Tests de flujo completo de turnos"""
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        
        cls.specialty = cls.env['medical.specialty'].create({
            'code': 'CARD',
            'name': 'Cardiología',
        })
        
        cls.doctor = cls.env['res.partner'].create({
            'name': 'Dr. Test',
            'is_doctor': True,
            'specialty_ids': [(6, 0, [cls.specialty.id])],
        })
        
        cls.patient = cls.env['res.partner'].create({
            'name': 'Patient Test',
            'is_patient': True,
            'email': 'patient@test.com',
        })
    
    def test_complete_appointment_lifecycle(self):
        """Test ciclo de vida completo de un turno"""
        # 1. Crear turno en draft
        appointment = self.env['medical.appointment'].create({
            'doctor_id': self.doctor.id,
            'specialty_id': self.specialty.id,
            'appointment_date': (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
            'appointment_time': 10.0,
        })
        self.assertEqual(appointment.state, 'draft')
        self.assertFalse(appointment.patient_id)
        
        # 2. Reservar turno (paciente lo toma)
        appointment.write({'patient_id': self.patient.id})
        appointment.action_reserve()
        self.assertEqual(appointment.state, 'reserved')
        
        # 3. Confirmar turno
        appointment.action_confirm()
        self.assertEqual(appointment.state, 'confirmed')
        
        # 4. Marcar como realizado
        appointment.action_done()
        self.assertEqual(appointment.state, 'done')
    
    def test_appointment_cancellation(self):
        """Test cancelación de turno"""
        appointment = self.env['medical.appointment'].create({
            'doctor_id': self.doctor.id,
            'patient_id': self.patient.id,
            'appointment_date': '2024-12-20',
            'state': 'confirmed',
        })
        
        # Cancelar
        appointment.action_cancel()
        self.assertEqual(appointment.state, 'canceled')
        
        # No se puede confirmar un turno cancelado
        with self.assertRaises(Exception):
            appointment.action_confirm()
    
    def test_appointment_with_agenda(self):
        """Test creación de turno desde agenda"""
        # Crear agenda
        agenda = self.env['medical.agenda'].create({
            'doctor_id': self.doctor.id,
            'monday': True,
            'time_from': 9.0,
            'time_to': 13.0,
            'slot_duration': 30,
            'date_from': datetime.now().strftime('%Y-%m-%d'),
        })
        
        # Generar turnos desde agenda
        wizard = self.env['medical.agenda.generate.wizard'].create({
            'doctor_id': self.doctor.id,
            'monday': True,
            'time_from': 9.0,
            'time_to': 13.0,
            'slot_duration': 30,
            'date_from': datetime.now().strftime('%Y-%m-%d'),
            'date_to': (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
        })
        
        result = wizard.generate_appointments()
        
        # Verificar que se crearon turnos
        appointments = self.env['medical.appointment'].search([
            ('doctor_id', '=', self.doctor.id),
        ])
        self.assertGreater(len(appointments), 0)
```

### **Test de Integraciones con Otros Módulos**

```python
def test_appointment_creates_reception_event(self):
    """Test que al confirmar turno se crea evento de recepción"""
    appointment = self.env['medical.appointment'].create({
        'doctor_id': self.doctor.id,
        'patient_id': self.patient.id,
        'appointment_date': '2024-12-20',
        'appointment_time': 10.0,
    })
    
    # Confirmar turno
    appointment.action_confirm()
    
    # Verificar que se creó evento de recepción
    reception_event = self.env['medical.reception.event'].search([
        ('appointment_id', '=', appointment.id)
    ])
    self.assertEqual(len(reception_event), 1)
    self.assertEqual(reception_event.patient_id, self.patient)
```

---

## 🎨 Tests de UI/Tours

### **Estructura de un Tour**

```javascript
/** @odoo-module **/
import tour from 'web_tour.tour';

tour.register('medical_appointment_create_tour', {
    test: true,
    url: '/web',
}, [
    // Paso 1: Abrir aplicación
    {
        content: "Abrir Medical Turnos",
        trigger: '.o_app[data-menu-xmlid="medical_turnos.menu_medical_root"]',
    },
    // Paso 2: Abrir menú de turnos
    {
        content: "Abrir Turnos",
        trigger: '.o_menu_sections a[data-menu-xmlid="medical_turnos.menu_medical_appointments"]',
    },
    // Paso 3: Crear nuevo turno
    {
        content: "Crear nuevo turno",
        trigger: '.o_list_button_add',
    },
    // Paso 4: Seleccionar médico
    {
        content: "Seleccionar médico",
        trigger: '.o_field_widget[name="doctor_id"] input',
        run: 'text Dr. Test',
    },
    {
        content: "Confirmar médico",
        trigger: '.ui-menu-item:contains("Dr. Test")',
    },
    // Paso 5: Guardar
    {
        content: "Guardar turno",
        trigger: '.o_form_button_save',
    },
    // Paso 6: Verificar creación
    {
        content: "Verificar que se creó",
        trigger: '.o_form_readonly',
        run: function() {
            // Verificaciones adicionales si es necesario
        },
    },
]);
```

### **Test Python que Ejecuta el Tour**

```python
# -*- coding: utf-8 -*-
from odoo.tests import HttpCase, tagged

@tagged('post_install', '-at_install')
class TestMedicalAppointmentUI(HttpCase):
    """Tests de interfaz de usuario"""
    
    def test_create_appointment_tour(self):
        """Test tour de creación de turno"""
        # Crear datos necesarios
        self.env['res.partner'].create({
            'name': 'Dr. Test',
            'is_doctor': True,
        })
        
        # Ejecutar tour
        self.start_tour("/web", 'medical_appointment_create_tour', login='admin')
```

---

## 🚀 Ejecución de Tests

### **Comandos Básicos**

```bash
# Ejecutar TODOS los tests de un módulo
odoo-bin -c odoo.conf -d test_db -u medical_turnos --test-enable --stop-after-init

# Ejecutar tests de un archivo específico
odoo-bin -c odoo.conf -d test_db -u medical_turnos --test-enable --test-tags medical_turnos.tests.test_medical_appointment

# Ejecutar solo tests post_install
odoo-bin -c odoo.conf -d test_db -u medical_turnos --test-enable --test-tags post_install

# Ejecutar tests excluyendo algunos
odoo-bin -c odoo.conf -d test_db -u medical_turnos --test-enable --test-tags /slow

# Ejecutar con más verbosidad
odoo-bin -c odoo.conf -d test_db -u medical_turnos --test-enable --log-level=test
```

### **Tags Útiles**

```bash
# Solo tests rápidos
--test-tags -slow

# Solo tests de un módulo
--test-tags medical_turnos

# Tests post instalación
--test-tags post_install

# Excluir tests at_install
--test-tags -at_install

# Múltiples tags (AND)
--test-tags post_install,medical_turnos

# Múltiples tags (OR)
--test-tags post_install/medical_turnos
```

### **Script de Ejecución**

```bash
#!/bin/bash
# test-medical-turnos.sh

DB_NAME="test_medical_turnos"
ODOO_BIN="/path/to/odoo-bin"
ODOO_CONF="/path/to/odoo.conf"

echo "Creando base de datos de test..."
dropdb --if-exists $DB_NAME
createdb $DB_NAME

echo "Ejecutando tests..."
$ODOO_BIN -c $ODOO_CONF -d $DB_NAME \
    -u medical_turnos \
    --test-enable \
    --stop-after-init \
    --log-level=test

echo "Tests completados!"
```

---

## ✅ Mejores Prácticas

### **1. Nombres Descriptivos**

```python
# ✅ BIEN
def test_appointment_cannot_be_confirmed_without_patient(self):
    pass

# ❌ MAL
def test_1(self):
    pass
```

### **2. Un Test, Una Cosa**

```python
# ✅ BIEN: Test específico
def test_appointment_state_changes_to_reserved(self):
    appointment = self.create_appointment()
    appointment.action_reserve()
    self.assertEqual(appointment.state, 'reserved')

# ❌ MAL: Test que prueba muchas cosas
def test_appointment(self):
    appointment = self.create_appointment()
    appointment.action_reserve()
    self.assertEqual(appointment.state, 'reserved')
    appointment.action_confirm()
    self.assertEqual(appointment.state, 'confirmed')
    # ... más validaciones
```

### **3. Arrange-Act-Assert (AAA)**

```python
def test_appointment_duration_calculation(self):
    # Arrange (Preparar)
    appointment = self.create_appointment(
        appointment_time=10.0,
        duration=30
    )
    
    # Act (Actuar)
    end_time = appointment.calculate_end_time()
    
    # Assert (Verificar)
    self.assertEqual(end_time, 10.5)  # 10:30
```

### **4. Usar Helpers**

```python
class MedicalTurnosCase(TransactionCase):
    
    def create_appointment(self, **kwargs):
        """Helper para crear turnos"""
        values = {
            'doctor_id': self.doctor.id,
            'appointment_date': '2024-12-20',
            'appointment_time': 10.0,
        }
        values.update(kwargs)
        return self.env['medical.appointment'].create(values)
    
    def test_something(self):
        # Usar helper
        appointment = self.create_appointment(duration=60)
```

### **5. Tests Independientes**

```python
# ✅ BIEN: Cada test crea sus propios datos
def test_appointment_reserve(self):
    appointment = self.create_appointment()
    appointment.action_reserve()
    self.assertEqual(appointment.state, 'reserved')

def test_appointment_confirm(self):
    appointment = self.create_appointment()
    appointment.action_confirm()
    self.assertEqual(appointment.state, 'confirmed')

# ❌ MAL: Tests dependen del orden
def test_1_create(self):
    self.appointment = self.create_appointment()

def test_2_reserve(self):
    self.appointment.action_reserve()  # Depende de test_1
```

### **6. Mensajes de Error Claros**

```python
# ✅ BIEN
self.assertEqual(
    appointment.state, 
    'confirmed',
    "El turno debería estar confirmado después de action_confirm()"
)

# ❌ MAL
self.assertEqual(appointment.state, 'confirmed')
```

---

## 📚 Ejemplos Completos

Ver archivo `EJEMPLOS_TEST.md` para ejemplos completos de:
- Test suite completo de un módulo
- Tests con mocks
- Tests de performance
- Tests de concurrencia
- Tests de APIs externas

---

## 🐛 Troubleshooting

### **Tests no se ejecutan**

**Problema:** Los tests no se ejecutan al usar `--test-enable`

**Solución:**
1. Verificar que los archivos estén en `tests/`
2. Verificar que `tests/__init__.py` importe los tests
3. Usar `--log-level=test` para ver qué pasa

### **Error: Database not found**

**Problema:** `FATAL: database "test_db" does not exist`

**Solución:**
- Crear la base de datos antes: `createdb test_db`
- O usar una base existente

### **Tests fallan aleatoriamente**

**Problema:** Tests pasan a veces y fallan otras veces

**Solución:**
- Verificar que los tests sean independientes
- No depender del orden de ejecución
- Limpiar datos entre tests

### **Tests muy lentos**

**Problema:** Los tests tardan mucho en ejecutar

**Solución:**
- Usar `SingleTransactionCase` si es posible
- Marcar tests lentos con `@tagged('slow')`
- Optimizar creación de datos en `setUpClass`

---

**Última actualización**: Diciembre 2024  
**Versión**: 1.0.0
