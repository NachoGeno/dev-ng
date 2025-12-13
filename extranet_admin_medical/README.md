# 📚 MÓDULO EXTRANET_ADMIN_MEDICAL - DOCUMENTACIÓN TÉCNICA

## 🎯 Propósito del Módulo

El módulo `extranet_admin_medical` es un **módulo puente** que conecta el portal administrativo de ExtraNet (`extranet_admin`) con el sistema de gestión médica (`medical_portal`). Su función principal es integrar el generador de códigos QR y otras herramientas médicas directamente en el portal administrativo.

---

## 🏗️ Arquitectura: Patrón Módulo Puente

### ¿Qué es un Módulo Puente?

Un módulo puente es un módulo de integración que conecta dos o más módulos independientes sin que estos dependan directamente entre sí.

```
extranet_admin          medical_portal
     ↓                        ↓
     └────────┬───────────────┘
              ↓
    extranet_admin_medical
       (Módulo Puente)
```

### Ventajas de este Patrón

✅ **Desacoplamiento:** `extranet_admin` y `medical_portal` permanecen independientes  
✅ **Flexibilidad:** Puedes instalar/desinstalar la integración sin afectar los módulos base  
✅ **Escalabilidad:** Fácil agregar más integraciones siguiendo el mismo patrón  
✅ **Mantenibilidad:** Cambios en un módulo no rompen el otro  
✅ **Reutilización:** El patrón se puede replicar para otras integraciones

---

## 📁 Estructura del Módulo

```
extranet_admin_medical/
├── __init__.py                      # Archivo vacío (no requiere Python)
├── __manifest__.py                  # Configuración y dependencias
├── views/
│   └── admin_portal_medical.xml    # Integración visual en el portal
└── README.md                        # Esta documentación
```

---

## 🔧 Componentes Principales

### 1. **Configuración (`__manifest__.py`)**

```python
{
    'name': 'ExtraNet Admin - Medical Portal Integration',
    'version': '1.0',
    'depends': [
        'extranet_admin',      # Portal administrativo base
        'medical_portal',      # ABM de códigos QR
    ],
    'data': [
        'views/admin_portal_medical.xml',
    ],
}
```

#### Dependencias Críticas

**`extranet_admin`** (obligatorio)
- Proporciona el portal administrativo base
- Define el template `portal_admin_home`
- Gestiona usuarios administrativos

**`medical_portal`** (obligatorio)
- Proporciona el generador de códigos QR
- Define las acciones `action_qr_main` y `action_medical_portal_logs`
- Gestiona la configuración QR

---

### 2. **Vista de Integración (`views/admin_portal_medical.xml`)**

#### Template Principal

```xml
<template id="portal_admin_home_medical" 
          inherit_id="extranet_admin.portal_admin_home" 
          priority="10">
```

**Función:** Extiende el portal administrativo agregando una sección de herramientas médicas.

#### Estructura de la Integración

```xml
<xpath expr="//div[@class='container py-5']" position="inside">
    <!-- Separador -->
    <hr class="my-5"/>
    
    <!-- Título de la sección -->
    <h3>Herramientas Médicas</h3>
    
    <!-- Cards de herramientas -->
    <div class="row">
        <!-- Card 1: Generador QR -->
        <!-- Card 2: Logs de Acceso -->
        <!-- Card 3-6: Placeholders futuros -->
    </div>
</xpath>
```

#### Cards Implementadas

##### 1. **Generador QR** (Activa)
```xml
<a href="/web#action=medical_portal.action_qr_main">
    <div class="card border-primary">
        <i class="fa fa-qrcode"/>
        <h5>Generador QR</h5>
        <p>Generar códigos QR genéricos o personalizados</p>
        <span class="badge bg-primary">Disponible</span>
    </div>
</a>
```

**Enlace:** `/web#action=medical_portal.action_qr_main`  
**Función:** Abre el ABM de generación de códigos QR del módulo `medical_portal`

##### 2. **Logs de Acceso** (Activa)
```xml
<a href="/web#action=medical_portal.action_medical_portal_logs">
    <div class="card border-info">
        <i class="fa fa-list-alt"/>
        <h5>Logs de Acceso</h5>
        <p>Visualizar registros de acceso al portal</p>
        <span class="badge bg-info">Disponible</span>
    </div>
</a>
```

**Enlace:** `/web#action=medical_portal.action_medical_portal_logs`  
**Función:** Muestra los logs de acceso al portal de estudios médicos

##### 3-6. **Placeholders** (Futuras)
- **Laboratorio:** Gestión de resultados de laboratorio
- **Farmacia:** Gestión de recetas médicas
- **Imágenes:** Visualización de estudios por imágenes
- **Historias Clínicas:** Gestión de historias clínicas electrónicas

**Estado:** Deshabilitadas visualmente con `opacity: 0.6` y badge "Próximamente"

#### Estilos CSS

```css
.medical-tool-card {
    transition: all 0.3s ease;
    cursor: pointer;
}

.medical-tool-card:hover {
    box-shadow: 0 0.5rem 1.5rem rgba(0,0,0,0.2);
    transform: translateY(-5px);
}
```

**Efectos:**
- Animación suave al pasar el mouse
- Elevación de la card (translateY)
- Sombra más pronunciada
- Escala del icono aumenta 10%

---

## 🚀 Instalación y Uso

### Requisitos Previos

Antes de instalar este módulo, asegúrate de tener instalados:

1. ✅ `extranet` (módulo base)
2. ✅ `extranet_admin` (portal administrativo)
3. ✅ `medical_portal` (sistema médico con QR)

### Proceso de Instalación

**1. Actualizar lista de aplicaciones**
```
Aplicaciones → Actualizar lista de aplicaciones
```

**2. Buscar el módulo**
```
Buscar: "ExtraNet Admin - Medical Portal Integration"
```

**3. Instalar**
```
Clic en "Instalar"
```

**4. Verificar**
- Acceder al portal como usuario administrativo
- Navegar a `/my`
- Verificar que aparezca la sección "Herramientas Médicas"

### Uso

#### Como Administrativo

**1. Acceder al Portal**
```
https://tudominio.com/my
```

**2. Navegar a Herramientas Médicas**
- Scroll hacia abajo hasta la sección "Herramientas Médicas"

**3. Generar QR**
- Clic en el card "Generador QR"
- Se abre el ABM de `medical_portal`
- Elegir entre QR Genérico o Personalizado
- Generar y descargar PDF

**4. Ver Logs**
- Clic en el card "Logs de Acceso"
- Se abre la vista de logs del portal médico
- Filtrar por fecha, DNI, éxito/fallo

---

## 🔗 Integración con Otros Módulos

### Flujo de Datos

```
Usuario Administrativo
    ↓
Accede a /my (extranet_admin)
    ↓
Ve sección "Herramientas Médicas" (extranet_admin_medical)
    ↓
Clic en "Generador QR"
    ↓
Abre action_qr_main (medical_portal)
    ↓
Genera QR y descarga PDF
```

### Acciones Enlazadas

| Card | Acción | Módulo Origen |
|------|--------|---------------|
| Generador QR | `medical_portal.action_qr_main` | medical_portal |
| Logs de Acceso | `medical_portal.action_medical_portal_logs` | medical_portal |

---

## 🎨 Personalización y Extensión

### Agregar Nuevas Herramientas

Para agregar una nueva herramienta médica al portal:

**1. Crear el módulo de la herramienta**
```
Ejemplo: medical_lab (módulo de laboratorio)
```

**2. Editar `admin_portal_medical.xml`**
```xml
<!-- Activar card de Laboratorio -->
<div class="col-md-4 mb-3">
    <a href="/web#action=medical_lab.action_lab_results">
        <div class="card border-success h-100 medical-tool-card">
            <div class="card-body text-center p-4">
                <i class="fa fa-flask fa-4x text-success"/>
                <h5>Laboratorio</h5>
                <p>Gestión de resultados de laboratorio</p>
                <span class="badge bg-success">Disponible</span>
            </div>
        </div>
    </a>
</div>
```

**3. Actualizar dependencias en `__manifest__.py`**
```python
'depends': [
    'extranet_admin',
    'medical_portal',
    'medical_lab',  # Nueva dependencia
],
```

### Modificar Estilos

Para cambiar los colores o efectos de las cards:

```xml
<style>
    .medical-tool-card:hover {
        box-shadow: 0 1rem 2rem rgba(0,0,0,0.3);  /* Sombra más fuerte */
        transform: translateY(-10px);              /* Elevación mayor */
    }
</style>
```

---

## 📊 Arquitectura Escalable

### Patrón para Futuras Integraciones

Este módulo establece un patrón reutilizable:

```
extranet_admin + [módulo_X] → extranet_admin_[módulo_X]
```

**Ejemplos:**

| Integración | Módulo Puente | Función |
|-------------|---------------|---------|
| Medical Portal | `extranet_admin_medical` | Generador QR, Logs |
| Laboratorio | `extranet_admin_lab` | Resultados, Análisis |
| Farmacia | `extranet_admin_pharmacy` | Recetas, Stock |
| Imágenes | `extranet_admin_imaging` | PACS, Diagnósticos |

### Arquitectura Final Propuesta

```
extranet (base)
├── extranet_admin (portal)
│
└── Integraciones (módulos puente)
    ├── extranet_admin_medical     ✅ Implementado
    ├── extranet_admin_lab         ⬜ Futuro
    ├── extranet_admin_pharmacy    ⬜ Futuro
    └── extranet_admin_imaging     ⬜ Futuro
```

---

## ✅ Ventajas de esta Arquitectura

### Para el Desarrollo

✅ **Modularidad:** Cada integración es independiente  
✅ **Testing:** Fácil probar cada integración por separado  
✅ **Mantenimiento:** Cambios localizados, bajo riesgo  
✅ **Colaboración:** Equipos pueden trabajar en paralelo

### Para el Negocio

✅ **Flexibilidad:** Instalar solo las integraciones necesarias  
✅ **Costos:** Pagar solo por módulos utilizados  
✅ **Escalabilidad:** Agregar funcionalidades sin refactorizar  
✅ **Migración:** Fácil actualizar o reemplazar módulos

---

## 🔒 Seguridad

### Permisos Heredados

Este módulo **no define permisos propios**. Los permisos se heredan de:

**`extranet_admin`**
- Solo usuarios con `is_administrative = True` ven el portal
- Solo usuarios con `enable_portal_go = True` acceden

**`medical_portal`**
- Permisos de acceso a modelos `medical.qr.generator` y `medical.qr.config`
- Record rules para logs de acceso

### Recomendaciones

Si necesitas permisos específicos para la integración:

**1. Crear grupo de seguridad**
```xml
<record id="group_admin_medical" model="res.groups">
    <field name="name">Admin Medical Tools</field>
</record>
```

**2. Aplicar en la vista**
```xml
<xpath expr="//div[@class='row mt-3']" position="attributes">
    <attribute name="groups">extranet_admin_medical.group_admin_medical</attribute>
</xpath>
```

---

## 📝 Checklist de Implementación

### Estado Actual
- ✅ Módulo puente creado
- ✅ Dependencias configuradas
- ✅ Vista de integración implementada
- ✅ Cards de herramientas agregadas
- ✅ Estilos CSS aplicados
- ✅ Documentación completa

### Próximos Pasos
- ⬜ Instalar en entorno de desarrollo
- ⬜ Verificar funcionamiento del generador QR
- ⬜ Verificar acceso a logs
- ⬜ Probar con usuarios administrativos
- ⬜ Agregar tests unitarios (opcional)

---

## 🐛 Troubleshooting

### Problema: No aparece la sección "Herramientas Médicas"

**Causas posibles:**
1. El módulo no está instalado
2. `extranet_admin` no está instalado
3. El usuario no tiene `is_administrative = True`
4. El usuario no tiene `enable_portal_go = True`

**Solución:**
```bash
# Verificar módulos instalados
Aplicaciones → Buscar "ExtraNet Admin - Medical"

# Verificar usuario
Contactos → [Usuario] → Pestaña "Accesos"
- ✅ Es Administrativo
- ✅ Habilitar Portal GO
```

### Problema: Error al hacer clic en "Generador QR"

**Causas posibles:**
1. `medical_portal` no está instalado
2. La acción `action_qr_main` no existe

**Solución:**
```bash
# Instalar medical_portal
Aplicaciones → Buscar "Portal Dxi" → Instalar
```

### Problema: Las cards no tienen efecto hover

**Causa:** CSS no se está cargando

**Solución:**
```bash
# Actualizar assets
Configuración → Técnico → Vistas → Buscar "admin_portal_medical"
# Verificar que el <style> esté presente
```

---

## 📚 Referencias

- [Módulo Base: extranet](../extranet/README.md)
- [Módulo Admin: extranet_admin](../extranet_admin/README.md)
- [Módulo Medical: medical_portal](../medical_portal/README.md)
- [Odoo Portal Documentation](https://www.odoo.com/documentation/19.0/developer/reference/frontend/portal.html)
- [Odoo Module Dependencies](https://www.odoo.com/documentation/19.0/developer/reference/backend/module.html)

---

## 👥 Soporte

Para preguntas o problemas:
1. Revisar documentación de módulos dependientes
2. Verificar logs de Odoo: `/home/go/apps/develop/odoo/dev-mtg/odoo.log`
3. Consultar con el equipo de desarrollo

---

## 🔄 Historial de Cambios

### v1.0 (Diciembre 2025)
- ✅ Implementación inicial del módulo puente
- ✅ Integración con generador QR
- ✅ Integración con logs de acceso
- ✅ Placeholders para futuras integraciones
- ✅ Documentación completa

---

**Última actualización:** Diciembre 2025  
**Versión del módulo:** 1.0  
**Depende de:** extranet_admin (1.0), medical_portal (19.0.1.0.0)  
**Tipo:** Módulo Puente (Bridge Module)
