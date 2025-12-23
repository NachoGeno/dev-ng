# Scripts de Desarrollo

Scripts auxiliares para facilitar el desarrollo en las instancias de Odoo.

---

## 📜 Scripts Disponibles

### `mtg-update-modules.sh`
Script para actualizar todos los módulos personalizados instalados en la instancia **dev-mtg**.

### `ng-update-modules.sh`
Script para actualizar todos los módulos personalizados instalados en la instancia **dev-ng**.

#### Uso

**Para dev-mtg:**
```bash
cd /home/go/apps/develop/odoo/dev-mtg/custom_addons/script-dev
./mtg-update-modules.sh
```

**Para dev-ng:**
```bash
cd /home/go/apps/develop/odoo/dev-mtg/custom_addons/script-dev
./ng-update-modules.sh
```

El script mostrará un menú interactivo:
```
Seleccione una opción:
  1) Actualizar TODOS los módulos
  2) Seleccionar módulos específicos
  3) Salir

Opción: 1

[?] ¿Cargar/actualizar datos demo? (s/n)
```

**Nota sobre datos demo:**
- Si responde **"s"**, se cargarán/actualizarán los datos demo de los módulos
- Si responde **"n"**, solo se actualizará el código sin tocar datos demo
- Los datos demo son útiles para desarrollo y testing

#### Características
- ✅ **Menú interactivo** para seleccionar todos o módulos específicos
- ✅ Actualiza módulos en orden de dependencias
- ✅ Verifica si cada módulo está instalado antes de actualizar
- ✅ Muestra progreso en tiempo real con colores
- ✅ **Logs organizados** en directorios dedicados:
  - dev-mtg: `/tmp/mtg-update/odoo-update-{modulo}.log` y `/tmp/mtg-update/odoo-install-{modulo}.log`
  - dev-ng: `/tmp/ng-update/odoo-update-{modulo}.log` y `/tmp/ng-update/odoo-install-{modulo}.log`
  - Los logs contienen toda la salida de Odoo (warnings, errores, info de instalación)
- ✅ Resumen final con estadísticas
- ✅ Opción para reiniciar servicio automáticamente
- ✅ Manejo de errores con opción de continuar o cancelar

#### Módulos que Actualiza (en orden)
1. `extranet` - Módulo base de extranet
2. `medical_prestadora` - Obras sociales
3. `my_center` - Configuración del centro médico
4. `extranet_patient` - Portal de pacientes
5. `extranet_doctor` - Portal de médicos
6. `extranet_admin` - Portal administrativo
7. `medical_turnos` - Sistema de turnos
8. `medical_reception` - Recepción
9. `medical_appointment_portal` - Portal web de reservas

#### Ejemplo de Salida

**Opción 1: Actualizar todos los módulos**
```
╔════════════════════════════════════════════════════════════╗
║   Actualización de Módulos Personalizados - dev-mtg       ║
╚════════════════════════════════════════════════════════════╝

Seleccione una opción:
  1) Actualizar TODOS los módulos
  2) Seleccionar módulos específicos
  3) Salir

Opción: 1
[i] Actualizando todos los módulos...

Total de módulos a procesar: 9

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[INFO] Verificando módulo: extranet
[→] Actualizando módulo: extranet
[✓] Módulo extranet actualizado correctamente
...
```

**Opción 2: Seleccionar módulos específicos**
```
Seleccione una opción:
  1) Actualizar TODOS los módulos
  2) Seleccionar módulos específicos
  3) Salir

Opción: 2
[i] Seleccione los módulos a actualizar (separados por espacio):

  1) extranet
  2) medical_prestadora
  3) my_center
  4) extranet_patient
  5) extranet_doctor
  6) extranet_admin
  7) medical_turnos
  8) medical_reception
  9) medical_appointment_portal

Números de módulos (ej: 1 3 5): 4 5 9
[i] Módulos seleccionados: extranet_patient extranet_doctor medical_appointment_portal

Total de módulos a procesar: 3
...
```

---

## 🔧 Configuración

### Instancia dev-mtg
- **Nombre**: dev-mtg
- **Base de datos**: dev-mtg-production
- **Puerto**: 3100
- **Dominio**: https://dev-mtg.hospitalprivadosalta.ar
- **Servicio**: odoo19e-dev-mtg
- **Custom addons**: `/home/go/apps/develop/odoo/dev-mtg/custom_addons`

### Instancia dev-ng
- **Nombre**: dev-ng
- **Base de datos**: dev-ng-production
- **Puerto**: 3101
- **Dominio**: https://dev-ng.hospitalprivadosalta.ar
- **Servicio**: odoo19e-dev-ng
- **Custom addons**: `/home/go/apps/develop/odoo/dev-ng/custom_addons`

---

## 📝 Logs

Los logs de actualización se guardan en:
- **dev-mtg**: `/tmp/odoo-update-{nombre_modulo}.log`
- **dev-ng**: `/tmp/odoo-update-ng-{nombre_modulo}.log`

Para ver logs del servicio:
```bash
# dev-mtg
sudo journalctl -u odoo19e-dev-mtg -n 50 --no-pager

# dev-ng
sudo journalctl -u odoo19e-dev-ng -n 50 --no-pager
```

---

## 🚀 Comandos Útiles

### Reiniciar servicio manualmente
```bash
# dev-mtg
sudo systemctl restart odoo19e-dev-mtg

# dev-ng
sudo systemctl restart odoo19e-dev-ng
```

### Ver estado del servicio
```bash
# dev-mtg
sudo systemctl status odoo19e-dev-mtg

# dev-ng
sudo systemctl status odoo19e-dev-ng
```

### Actualizar un módulo específico manualmente

**dev-mtg:**
```bash
/home/go/apps/develop/odoo/dev-mtg/venv/bin/python3 \
  /home/go/apps/develop/odoo/dev-mtg/odoo-server/odoo-bin \
  -c /home/go/apps/develop/odoo/dev-mtg/odoo.conf \
  -d dev-mtg-production \
  -u nombre_modulo \
  --stop-after-init \
  --no-http
```

**dev-ng:**
```bash
/home/go/apps/develop/odoo/dev-ng/venv/bin/python3 \
  /home/go/apps/develop/odoo/dev-ng/odoo-server/odoo-bin \
  -c /home/go/apps/develop/odoo/dev-ng/odoo.conf \
  -d dev-ng-production \
  -u nombre_modulo \
  --stop-after-init \
  --no-http
```

---

## ⚠️ Notas Importantes

1. **Orden de actualización**: Los módulos se actualizan en orden de dependencias para evitar errores.

2. **Módulos no instalados**: Si un módulo no está instalado, se omite automáticamente.

3. **Errores**: Si hay un error en un módulo, el script pregunta si desea continuar con los siguientes.

4. **Reinicio del servicio**: Después de actualizar, se recomienda reiniciar el servicio para aplicar los cambios.

5. **Logs**: Revise los logs en `/tmp/` si hay errores durante la actualización.

---

## 🔄 Agregar Nuevos Módulos

Para agregar un nuevo módulo al script de actualización:

1. Editar `update-modules.sh`
2. Agregar el nombre del módulo al array `MODULES` en el orden correcto según dependencias
3. Guardar y ejecutar

Ejemplo:
```bash
MODULES=(
    "extranet"
    "medical_prestadora"
    "my_center"
    "mi_nuevo_modulo"  # ← Agregar aquí
    "extranet_patient"
    ...
)
```

---

**Última actualización**: Diciembre 2024
