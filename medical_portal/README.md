# 🏥 Medical Portal - Portal Médico para Odoo 19

Sistema integral de gestión de estudios médicos con integración PACS Philips Vue Motion para IMAC Salta.

## 📋 Descripción

Este módulo proporciona un portal completo para pacientes y médicos, permitiendo el acceso seguro a estudios médicos almacenados en un servidor PACS (Picture Archiving and Communication System).

## ✨ Características

### Portal de Pacientes
- 🔐 Registro y autenticación segura
- 📋 Acceso a estudios médicos vía integración PACS
- 👨‍⚕️ Gestión de médicos autorizados
- 📊 Historial de accesos
- 👤 Perfil personalizable

### Portal de Médicos  
- 🏥 Dashboard con estadísticas
- 👥 Gestión de pacientes autorizados
- 🔍 Búsqueda rápida de pacientes
- 📈 Análisis de accesos
- 📱 Interfaz responsive

### Portal Público
- 🆔 Acceso con DNI + Código
- 🔄 Redirección automática a PACS
- 📝 Logging completo
- 🎯 UX optimizada para adultos mayores

## 🛠️ Instalación

### Requisitos Previos
- Odoo 19 Enterprise
- Python 3.10+
- Módulo `requests` de Python
- Acceso al servidor PACS

### Pasos de Instalación

1. **Copiar el módulo a custom_addons**
```bash
cp -r medical_portal /path/to/odoo/custom_addons/
```

2. **Actualizar lista de módulos en Odoo**
```bash
python odoo-bin -c odoo.conf -d database -u medical_portal --stop-after-init
```

3. **Instalar desde la interfaz**
- Ir a Apps → Actualizar lista
- Buscar "Medical Portal"
- Instalar

4. **Configurar PACS**
- Settings → Portal Médico → Configuración PACS
- Ingresar URL, usuario y contraseña del PACS

## ⚙️ Configuración

### Parámetros PACS
| Parámetro | Valor por Defecto | Descripción |
|-----------|------------------|-------------|
| URL Base | https://pacsph.imacsalta.com:777/portal | URL del servidor PACS |
| Usuario | pegasus | Usuario de autenticación |
| Contraseña | pegasus1 | Contraseña de autenticación |
| Timeout | 10 segundos | Tiempo máximo de espera |

### Código de Acceso Inicial
- **Código**: 1234
- **Configurar en**: Portal Médico → Configuración → Códigos de Acceso

## 🔐 Seguridad

### Grupos de Usuarios
- `Usuario Portal Médico`: Acceso básico al sistema
- `Administrador Portal Médico`: Acceso completo

### Permisos
- Pacientes: Solo pueden ver sus propios datos
- Médicos: Solo pueden ver pacientes autorizados
- Administradores: Acceso completo

## 📱 URLs del Sistema

### Portal Público
- `/my/studies` - Consulta con DNI + Código

### Portal Pacientes
- `/medical/register/patient` - Registro de pacientes
- `/my/patient/dashboard` - Dashboard del paciente
- `/my/patient/studies` - Ver estudios
- `/my/patient/doctors` - Gestionar médicos

### Portal Médicos
- `/medical/register/doctor` - Registro de médicos
- `/my/doctor/dashboard` - Dashboard del médico
- `/my/doctor/patients` - Ver pacientes
- `/my/doctor/patient/{id}` - Detalle de paciente

## 🎨 Personalización

### CSS
El archivo `static/src/css/portal.css` contiene todos los estilos personalizables:
- Variables de colores
- Tamaños de fuente para adultos mayores
- Estilos responsive

### JavaScript
El archivo `static/src/js/portal.js` contiene:
- Validación en tiempo real
- Búsqueda AJAX
- Auto-guardado de formularios
- Mejoras de accesibilidad

## 📊 Modelos de Datos

### res.partner (Extendido)
- `dni` - Documento Nacional de Identidad
- `is_patient` - Es paciente
- `is_doctor` - Es médico
- `authorized_doctor_ids` - Médicos autorizados
- `authorized_patient_ids` - Pacientes autorizados

### medical.study.access.code
- `name` - Nombre descriptivo
- `code` - Código de acceso
- `valid_from` - Fecha inicio validez
- `valid_to` - Fecha fin validez
- `usage_count` - Contador de uso

### medical.study.access.log
- `partner_id` - Usuario que accedió
- `dni` - DNI consultado
- `access_code` - Código usado
- `success` - Si fue exitoso
- `ip_address` - Dirección IP

## 📧 Templates de Email

El módulo incluye 6 templates de email profesionales:
- Bienvenida paciente
- Bienvenida médico
- Autorización médica
- Magic link paciente
- Magic link médico
- Notificación admin

## 🐛 Solución de Problemas

### Error al instalar
```bash
# Verificar logs
tail -f /var/log/odoo/odoo.log

# Reinstalar módulo
python odoo-bin -c odoo.conf -d database -u medical_portal --stop-after-init
```

### PACS no responde
1. Verificar configuración en Settings → Portal Médico
2. Probar conexión desde el modelo pacs.connector
3. Revisar logs de acceso

### Usuario no puede acceder
1. Verificar que el partner tenga `is_patient` o `is_doctor` marcado
2. Verificar que tenga usuario portal asociado
3. Revisar permisos y grupos

## 📝 Logs

Los logs se almacenan en:
- Sistema: `/var/log/odoo/odoo.log`
- Accesos: Modelo `medical.study.access.log`
- Configuración de retención: 90 días por defecto

## 🚀 Roadmap

### Versión 1.0 (Actual)
- ✅ Portal público con DNI + Código
- ✅ Portal pacientes completo
- ✅ Portal médicos completo
- ✅ Integración PACS básica

### Versión 2.0 (Planificada)
- ⏳ Integración WhatsApp para magic links
- ⏳ Visor DICOM integrado
- ⏳ Estadísticas avanzadas
- ⏳ App móvil

### Versión 3.0 (Futura)
- ⏳ IA para análisis de imágenes
- ⏳ Telemedicina integrada
- ⏳ Integración con wearables
- ⏳ Blockchain para auditoría

## 🤝 Contribuir

Para contribuir al desarrollo:
1. Fork el repositorio
2. Crear rama feature (`git checkout -b feature/NuevaCaracteristica`)
3. Commit cambios (`git commit -m 'Agregar característica'`)
4. Push a la rama (`git push origin feature/NuevaCaracteristica`)
5. Crear Pull Request

## 📄 Licencia

LGPL-3.0 - Ver archivo LICENSE para más detalles

## 👥 Autores

- **IMAC Salta** - Desarrollo inicial
- **Equipo de Desarrollo** - Mantenimiento y mejoras

## 📞 Soporte

- Email: soporte@imacsalta.com
- Teléfono: 0387-1234567
- Web: https://www.imacsalta.com

## 🙏 Agradecimientos

- Equipo de Odoo por el framework
- Philips por la integración PACS Vue Motion
- Comunidad open source

---

**Última actualización**: Noviembre 2024
**Versión**: 19.0.1.0.0
**Compatible con**: Odoo 19 Enterprise.
