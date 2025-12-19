# 🏥 Sistema Integral de Turnos Médicos – Arquitectura Odoo + Extranet

## 🎯 Objetivo del Proyecto

El sector salud enfrenta un desafío crítico: el alto costo asociado a licencias de software para cada usuario, especialmente en hospitales grandes con múltiples actores involucrados, como médicos, recepcionistas y pacientes. La operación diaria requiere una plataforma accesible y simple para estos usuarios, mientras que la administración y gobernanza demandan herramientas robustas y auditables.

El objetivo estratégico de este proyecto es minimizar la cantidad de licencias de Odoo Enterprise necesarias, reservándolas exclusivamente para usuarios administrativos y de gestión, y delegando la operación diaria a una capa de Extranet accesible sin licencias. Esta separación garantiza un control eficiente de costos sin sacrificar funcionalidades avanzadas de reporting y auditoría.

En este contexto, la Extranet actúa como la capa operativa donde médicos, pacientes y recepción interactúan cotidianamente, mientras que Odoo Enterprise se mantiene como la capa de gobernanza, encargada de la configuración, métricas y control administrativo.

---

## 🧠 Principio Arquitectónico Central

> **Solo los usuarios administrativos usan Odoo Enterprise**  
> Médicos, pacientes y recepción operan vía **Extranet (Portal extendido)**.

---

## 🏗️ Objetivos Funcionales del Sistema

- **Gestión integral de turnos:** Permitir la reserva, seguimiento y administración completa de turnos médicos.
- **Operación diaria sin backend:** Médicos, pacientes y recepción trabajan sin necesidad de acceder al backend de Odoo.
- **Separación clara entre operación y control:** La operación se realiza en la Extranet, mientras que la gestión y auditoría quedan en Odoo Enterprise.
- **Escalabilidad multi-sede:** Soportar hospitales grandes con múltiples sedes y usuarios concurrentes.
- **Evolución futura:** Facilitar la incorporación de funcionalidades avanzadas como facturación, liquidaciones médicas e integración con sistemas HIS.

---

## 🧱 Arquitectura General (Capas)

```
┌──────────────────────────────┐
│        WEB PÚBLICA           │
│  Reserva de turnos           │
└─────────────┬────────────────┘
              │
              ▼
┌──────────────────────────────┐
│        EXTRANET (PORTAL)     │
│  Médicos / Pacientes / Adm   │
│  (SIN licencias)             │
└─────────────┬────────────────┘
              │
              ▼
┌──────────────────────────────┐
│     ODOO ENTERPRISE CORE     │
│  Configuración / Métricas    │
│  (Licencias mínimas)         │
└──────────────────────────────┘
```

---

## 📦 Módulos a Desarrollar

El sistema se estructura en módulos que reflejan una filosofía modular clara, separando las funcionalidades del backend administrativo, los portales de usuario y los módulos puente que facilitan la interacción entre ambos. Esta separación permite un desarrollo más ordenado, escalable y mantenible.

### 1️⃣ extranet (BASE)  
Infraestructura común de portales.  
**Objetivo:** Proveer la base técnica y de diseño para los portales de usuarios, asegurando una experiencia consistente y segura sin necesidad de licencias Odoo.

### 2️⃣ medical_core  
Modelos centrales del dominio médico.  
Modelos:  
- medical.appointment  
- medical.location  
- medical.specialty  
**Objetivo:** Centralizar la definición y gestión de los datos médicos fundamentales, garantizando integridad y reutilización en todo el sistema.

### 3️⃣ medical_doctor  
Gestión de médicos (sin usuarios internos).  
Extiende:  
- res.partner (is_doctor)  
**Objetivo:** Administrar la información y atributos específicos de los médicos sin requerir usuarios internos Odoo, facilitando la integración con la Extranet.

### 4️⃣ medical_patient  
Gestión de pacientes.  
Extiende:  
- res.partner (is_patient)  
**Objetivo:** Manejar los datos y perfiles de los pacientes, permitiendo su interacción efectiva en la Extranet sin necesidad de licencias.

### 5️⃣ medical_reception  
Gestión de recepción (llegadas y estados).  
Modelo:  
- medical.reception.event  
**Objetivo:** Controlar el flujo de pacientes en recepción, actualizando estados y facilitando la coordinación sin acceso al backend.

### 6️⃣ medical_prestadora  
ABM de prestadoras / obras sociales.  
Modelo:  
- medical.prestadora  
**Objetivo:** Gestionar las prestadoras y obras sociales, base para la administración de plus y reglas de facturación futuras.

### 7️⃣ medical_doctor_prestadora  
Relación médico–prestadora con plus.  
Modelo:  
- medical.doctor.prestadora  

---

## 🧩 Módulos Puente (Extranet Admin)

Los módulos puente actúan como intermediarios entre la capa operativa de la Extranet y el backend de Odoo Enterprise, facilitando la administración desde la Extranet sin necesidad de acceder al backend completo. Siguen el patrón de interfaz basado en un grid de tarjetas, similar al módulo `extranet_admin_qr_dxi`, lo que garantiza uniformidad y usabilidad.

Módulos puente planificados:  
- `extranet_admin_turnos`  
- `extranet_admin_reception`  
- `extranet_admin_prestadora`  

Estos módulos permitirán gestionar turnos, recepción y prestadoras directamente desde la Extranet administrativa, manteniendo la filosofía de minimizar licencias y simplificar la operación.

---

## 🎛️ Estándar de Interfaz – Portal Administrativo

Todas las herramientas administrativas deben implementar una interfaz unificada basada en un grid de tarjetas. Se reutiliza el estilo `.medical-tool-card` para mantener coherencia visual y usabilidad.  
Queda expresamente prohibido el desarrollo de nuevas pantallas con layouts, tablas o menús tradicionales dentro del portal administrativo, para evitar complejidad y mantener la simplicidad operativa.

---

## 📅 Modelo de Turnos

```
medical.appointment
- patient_id
- doctor_id
- specialty_id
- location_id
- prestadora_id
- appointment_date
- appointment_time
- duration
- state
- booking_source
```

**Estados del Turno (`medical.appointment`):**  
- draft (borrador)  
- reserved (reservado)  
- confirmed (confirmado)  
- done (finalizado)  
- no_show (no asistió)  
- canceled (cancelado)  

**Estados Operativos de Recepción (`medical.reception.event`):**  
- waiting (en espera)  
- in_attention (en atención)  
- done (finalizado)  
- no_show (no asistió)  

> **NOTA**: Los estados operativos (waiting, in_attention) viven exclusivamente en `medical.reception.event`, NO en `medical.appointment`. Cuando el paciente llega, se crea un evento de recepción. Cuando finaliza la atención, el evento actualiza el turno a `done`.  

---

## 💰 Gestión de Plus Médico

El plus médico no se almacena directamente en el turno porque puede variar según la prestadora asociada y las reglas específicas de cada relación. Esto permite que el sistema refleje con precisión las diferencias en costos y coberturas, evitando inconsistencias y facilitando ajustes futuros. Además, esta arquitectura soporta la evolución hacia reglas de plus por práctica o por prestadora, manteniendo la flexibilidad necesaria para escenarios complejos.

La relación:  
```
Doctor ↔ Prestadora ↔ Plus
```
es la fuente única de verdad para el cálculo de plus, que se hereda dinámicamente en cada turno.

---

## 🔄 Flujo Operativo

### Reserva  
Paciente → Web → Turno reservado

### Recepción  
Paciente llega → Extranet Admin → Estado arrived

### Médico  
Portal médico → Atiende → Finaliza

### Administración  
Backend Odoo → Métricas y reportes

---

## 📊 Diagrama General

```
┌────────────┐
│  PACIENTE  │
└─────┬──────┘
      ▼
┌────────────┐
│   WEB      │
│ Reservas   │
└─────┬──────┘
      ▼
┌───────────────────────────┐
│ medical.appointment       │
│ + prestadora_id           │
└─────┬───────────┬─────────┘
      │           │
      ▼           ▼
┌───────────┐   ┌────────────┐
│ RECEPCIÓN │   │   MÉDICO   │
│ Extranet  │   │ Portal     │
└─────┬─────┘   └─────┬──────┘
      ▼               ▼
┌───────────────────────────┐
│   ODOO ENTERPRISE CORE    │
│   Métricas / Config       │
└───────────────────────────┘
```

---

## 🔐 Licencias

| Rol            | Licencia |
|----------------|----------|
| Paciente       | No       |
| Médico         | No       |
| Recepción      | No       |
| Administrativo | Sí       |
| Gerencia       | Sí       |

---

## 🚀 Roadmap

- Prácticas médicas  
- Autorizaciones por prestadora  
- Copagos  
- Liquidación médica  
- Integraciones AFIP / HIS  

---

## 🎯 Qué se busca lograr con este sistema

- **Control de costos:** Minimizar el gasto en licencias de software sin sacrificar funcionalidades clave.  
- **Simplicidad operativa:** Facilitar el trabajo diario de médicos, pacientes y recepción sin acceso complejo al backend.  
- **Escalabilidad:** Soportar hospitales grandes, multi-sede y con múltiples actores simultáneos.  
- **Independencia de módulos nativos de Odoo:** Garantizar que las funcionalidades críticas se desarrollen en módulos propios, facilitando mantenimiento y evolución.

---

## ✅ Conclusión

Arquitectura escalable, control de costos y preparada para hospitales grandes.
