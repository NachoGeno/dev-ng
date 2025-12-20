# Documentación: Demos y Tests en Odoo

Guía completa sobre archivos de demostración y testing para módulos Odoo.

---

## 📚 Contenido

### **1. [Archivos Demo](ARCHIVOS_DEMO.md)**
Documentación completa sobre archivos de demostración (demo data):
- ¿Qué son y para qué sirven?
- Estructura y ubicación
- Tipos de datos demo
- Ejemplos prácticos por modelo
- Mejores prácticas
- Orden de carga
- Troubleshooting

**Temas cubiertos:**
- Datos maestros (especialidades, oficinas, etc.)
- Contactos (médicos, pacientes, administrativos)
- Registros transaccionales (turnos, eventos)
- Configuraciones (agendas, parámetros)
- Uso de `eval()` para datos dinámicos
- Relaciones Many2one, Many2many, One2many

### **2. [Archivos Test](ARCHIVOS_TEST.md)**
Documentación completa sobre testing automatizado:
- Tipos de tests (unitarios, integración, UI)
- Estructura y organización
- Ejecución de tests
- Mejores prácticas
- Ejemplos completos
- Troubleshooting

**Temas cubiertos:**
- Tests unitarios con `TransactionCase`
- Tests de integración y workflows
- Tests de UI con tours
- Tests de seguridad y permisos
- Assertions y validaciones
- Mocks y fixtures
- CI/CD integration

---

## 🎯 Resumen Rápido

### **Archivos Demo**

**Ubicación:**
```
mi_modulo/
└── demo/
    ├── modelo1_demo.xml
    ├── modelo2_demo.xml
    └── ...
```

**Configuración en __manifest__.py:**
```python
{
    'demo': [
        'demo/modelo1_demo.xml',
        'demo/modelo2_demo.xml',
    ],
}
```

**Ejemplo básico:**
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data noupdate="1">
        <record id="demo_doctor_garcia" model="res.partner">
            <field name="name">Dr. Juan García</field>
            <field name="is_doctor" eval="True"/>
        </record>
    </data>
</odoo>
```

### **Archivos Test**

**Ubicación:**
```
mi_modulo/
└── tests/
    ├── __init__.py
    ├── common.py
    ├── test_modelo1.py
    └── test_modelo2.py
```

**Ejemplo básico:**
```python
from odoo.tests import TransactionCase

class TestMedicalAppointment(TransactionCase):
    
    def test_create_appointment(self):
        appointment = self.env['medical.appointment'].create({
            'doctor_id': self.doctor.id,
            'appointment_date': '2024-12-20',
        })
        self.assertTrue(appointment.id)
        self.assertEqual(appointment.state, 'draft')
```

**Ejecución:**
```bash
odoo-bin -c odoo.conf -d test_db -u mi_modulo --test-enable --stop-after-init
```

---

## 📋 Checklist de Calidad

### **Para Archivos Demo**

- [ ] Datos en carpeta `demo/`
- [ ] Archivos declarados en `__manifest__.py`
- [ ] Usar `noupdate="1"` en datos demo
- [ ] IDs externos descriptivos (`demo_*`)
- [ ] Datos realistas y útiles
- [ ] Cubrir todos los estados del modelo
- [ ] Orden correcto según dependencias
- [ ] Comentarios explicativos

### **Para Archivos Test**

- [ ] Tests en carpeta `tests/`
- [ ] `__init__.py` importa todos los tests
- [ ] Clase base común en `common.py`
- [ ] Tests unitarios para lógica crítica
- [ ] Tests de integración para workflows
- [ ] Tests de seguridad para permisos
- [ ] Nombres descriptivos
- [ ] Un test, una cosa
- [ ] Tests independientes
- [ ] Mensajes de error claros

---

## 🚀 Flujo de Trabajo Recomendado

### **1. Desarrollo de Nueva Funcionalidad**

```
1. Escribir test que falla (TDD)
   └── tests/test_nueva_funcionalidad.py

2. Implementar funcionalidad
   └── models/modelo.py

3. Verificar que test pasa
   └── odoo-bin --test-enable

4. Crear datos demo
   └── demo/modelo_demo.xml

5. Probar manualmente con datos demo
   └── Instalar módulo con demo=True
```

### **2. Corrección de Bug**

```
1. Escribir test que reproduce el bug
   └── tests/test_bug_fix.py

2. Verificar que test falla
   └── odoo-bin --test-enable

3. Corregir el bug
   └── models/modelo.py

4. Verificar que test pasa
   └── odoo-bin --test-enable

5. Agregar caso al demo si es relevante
   └── demo/modelo_demo.xml
```

### **3. Refactorización**

```
1. Asegurar que hay tests existentes
   └── tests/

2. Ejecutar tests antes de cambios
   └── odoo-bin --test-enable

3. Refactorizar código
   └── models/modelo.py

4. Ejecutar tests nuevamente
   └── odoo-bin --test-enable

5. Actualizar demos si es necesario
   └── demo/
```

---

## 📊 Estructura Completa de un Módulo

```
medical_turnos/
├── __init__.py
├── __manifest__.py
│
├── models/
│   ├── __init__.py
│   ├── medical_appointment.py
│   ├── medical_agenda.py
│   └── ...
│
├── views/
│   ├── medical_appointment_views.xml
│   ├── medical_agenda_views.xml
│   └── ...
│
├── data/
│   ├── ir.model.access.csv
│   ├── mail_templates.xml
│   └── ...
│
├── demo/                                    ← Datos de ejemplo
│   ├── medical_specialty_demo.xml
│   ├── res_partner_demo.xml
│   ├── medical_agenda_demo.xml
│   └── medical_appointment_demo.xml
│
└── tests/                                   ← Tests automatizados
    ├── __init__.py
    ├── common.py
    ├── test_medical_appointment.py
    ├── test_medical_agenda.py
    ├── test_appointment_workflow.py
    └── test_security.py
```

---

## 🎓 Recursos Adicionales

### **Documentación Oficial Odoo**
- [Testing in Odoo](https://www.odoo.com/documentation/19.0/developer/reference/backend/testing.html)
- [Data Files](https://www.odoo.com/documentation/19.0/developer/reference/backend/data.html)
- [Tours](https://www.odoo.com/documentation/19.0/developer/reference/frontend/javascript_reference.html#tours)

### **Mejores Prácticas**
- [Test-Driven Development (TDD)](https://en.wikipedia.org/wiki/Test-driven_development)
- [Arrange-Act-Assert Pattern](https://automationpanda.com/2020/07/07/arrange-act-assert-a-pattern-for-writing-good-tests/)
- [FIRST Principles](https://github.com/ghsukumar/SFDC_Best_Practices/wiki/F.I.R.S.T-Principles-of-Unit-Testing)

### **Herramientas**
- [Coverage.py](https://coverage.readthedocs.io/) - Medir cobertura de tests
- [pytest-odoo](https://github.com/camptocamp/pytest-odoo) - Plugin pytest para Odoo
- [OCA Quality Tools](https://github.com/OCA/maintainer-quality-tools) - Herramientas de calidad

---

## 💡 Tips y Trucos

### **Datos Demo**

1. **Usar fechas relativas**
   ```xml
   <field name="date" eval="(datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')"/>
   ```

2. **Referenciar otros módulos**
   ```xml
   <field name="company_id" ref="base.main_company"/>
   ```

3. **Crear múltiples registros en loop**
   ```python
   # En Python data file
   for i in range(1, 11):
       self.env['medical.appointment'].create({
           'name': f'TURNO-{i:03d}',
           # ...
       })
   ```

### **Tests**

1. **Debuggear tests**
   ```python
   import pdb; pdb.set_trace()  # Breakpoint
   ```

2. **Ver queries SQL**
   ```python
   import logging
   _logger = logging.getLogger(__name__)
   _logger.setLevel(logging.DEBUG)
   ```

3. **Medir tiempo de ejecución**
   ```python
   import time
   start = time.time()
   # ... código a medir
   print(f"Tiempo: {time.time() - start}s")
   ```

---

## 🤝 Contribución

Al contribuir al proyecto:

1. ✅ **Siempre** agregar tests para nuevas funcionalidades
2. ✅ **Siempre** agregar datos demo representativos
3. ✅ Ejecutar tests antes de commit
4. ✅ Mantener cobertura de tests > 80%
5. ✅ Documentar casos de uso en demos

---

## 📞 Soporte

Para dudas o problemas:
- Revisar esta documentación
- Consultar ejemplos en módulos existentes
- Contactar al equipo de desarrollo

---

**Última actualización**: Diciembre 2024  
**Versión**: 1.0.0  
**Autor**: Equipo de Desarrollo
