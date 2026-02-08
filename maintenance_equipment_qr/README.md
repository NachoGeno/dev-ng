# Mantenimiento - QR Equipos

Módulo de Odoo 19 que permite generar códigos QR para los equipos de mantenimiento, facilitando la creación de solicitudes de mantenimiento mediante el escaneo del código.

## Descripción

Este módulo extiende el módulo estándar de Mantenimiento de Odoo agregando la funcionalidad de generación de códigos QR para cada equipo. Al escanear el QR, los usuarios son redirigidos a un formulario web donde pueden crear solicitudes de mantenimiento directamente para ese equipo.

## Características

- **Generación automática de QR**: Cada equipo genera automáticamente su código QR único
- **Formulario web con login**: Los usuarios deben estar logueados para crear solicitudes
- **Datos prellenados**: El formulario muestra los datos del usuario automáticamente
- **Prioridad de solicitud**: Urgente, Normal o Baja
- **Adjuntar fotos**: Posibilidad de subir múltiples fotos del problema
- **Notificaciones por email**: El equipo de mantenimiento recibe notificación automática
- **Portal "Mis Solicitudes"**: Los usuarios pueden ver el historial de sus solicitudes
- **Impresión de QR**: Vista optimizada para imprimir y pegar el QR en el equipo físico

## Dependencias

- `maintenance` (módulo estándar de Odoo)
- `hr_maintenance` (módulo estándar de Odoo)
- `website` (módulo estándar de Odoo)
- `portal` (módulo estándar de Odoo)
- `mail` (módulo estándar de Odoo)
- `qrcode` (librería Python)

## Instalación

1. Instalar la librería Python requerida:
   ```bash
   pip install qrcode[pil]
   ```

2. Copiar el módulo a la carpeta de addons de Odoo

3. Actualizar la lista de aplicaciones en Odoo

4. Buscar e instalar "Mantenimiento - QR Equipos"

## Uso

### Generar QR de un equipo

1. Ir a **Mantenimiento > Equipos**
2. Abrir un equipo existente o crear uno nuevo
3. Ir a la pestaña **"Código QR"**
4. El QR se genera automáticamente
5. Usar el botón **"Imprimir QR"** para obtener una versión imprimible
6. Pegar el QR impreso en el equipo físico

### Crear solicitud desde QR

1. Escanear el código QR del equipo con el celular
2. Si no está logueado, el sistema redirige al login
3. Completar el formulario:
   - Datos de contacto (prellenados)
   - Prioridad (Baja/Normal/Urgente)
   - Descripción del problema (obligatorio)
   - Fotos del problema (opcional)
4. Enviar la solicitud
5. El equipo de mantenimiento recibe notificación por email

### Ver mis solicitudes

1. Ir al portal: **Mi cuenta > Solicitudes de Mantenimiento**
2. Ver listado de solicitudes propias
3. Click en una solicitud para ver el detalle

## Rutas Web

| Ruta | Auth | Descripción |
|------|------|-------------|
| `/maintenance/equipment/<id>/request` | Usuario | Formulario de solicitud |
| `/maintenance/equipment/<id>/request/submit` | Usuario | POST para crear solicitud |
| `/maintenance/equipment/<id>/qr/print` | Usuario | Página para imprimir QR |
| `/my/maintenance/requests` | Usuario | Portal: Mis solicitudes |
| `/my/maintenance/request/<id>` | Usuario | Portal: Detalle de solicitud |

## Estructura del módulo

```
maintenance_equipment_qr/
├── __init__.py
├── __manifest__.py
├── README.md
├── controllers/
│   ├── __init__.py
│   ├── main.py              # Controladores de formulario y QR
│   └── portal.py            # Controladores del portal
├── data/
│   └── mail_template_data.xml   # Template de email
├── models/
│   ├── __init__.py
│   ├── maintenance_equipment.py  # Extensión con QR
│   └── maintenance_request.py    # Extensión con campos adicionales
├── security/
│   └── ir.model.access.csv
├── static/
│   └── description/
└── views/
    ├── maintenance_equipment_views.xml   # Vista del formulario equipo
    ├── maintenance_request_views.xml     # Vista del formulario solicitud
    ├── portal_templates.xml              # Templates del portal
    └── request_form_templates.xml        # Formulario web y página QR
```

## Campos agregados

### `maintenance.equipment`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `qr_code` | Binary | Imagen del código QR (computado) |
| `qr_code_url` | Char | URL que codifica el QR (computado) |

### `maintenance.request`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `reporter_user_id` | Many2one | Usuario que reportó el problema |
| `reporter_phone` | Char | Teléfono de contacto |
| `reporter_email` | Char | Email de contacto |
| `priority_level` | Selection | Prioridad (low/normal/urgent) |
| `attachment_ids` | Many2many | Fotos del problema |
| `created_from_qr` | Boolean | Indica si fue creado desde QR |

## Flujo de Notificaciones

1. Usuario crea solicitud desde QR
2. Se marca `created_from_qr = True`
3. Se asigna automáticamente el `maintenance_team_id` del equipo
4. Se envía email a todos los miembros del equipo de mantenimiento
5. El email incluye: datos del equipo, reportante, prioridad, descripción y link a Odoo

## Autor

**Grupo Orange**

## Licencia

LGPL-3
