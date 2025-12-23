#!/bin/bash

###############################################################################
# Script de Actualización de Módulos Personalizados
# Instancia: dev-ng
# Base de datos: dev-ng-production
###############################################################################

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuración de la instancia
ODOO_BIN="/home/go/apps/develop/odoo/dev-ng/venv/bin/python3 /home/go/apps/develop/odoo/dev-ng/odoo-server/odoo-bin"
ODOO_CONF="/home/go/apps/develop/odoo/dev-ng/odoo.conf"
DB_NAME="dev-ng-production"
CUSTOM_ADDONS="/home/go/apps/develop/odoo/dev-ng/custom_addons"

# Lista de módulos a actualizar (en orden de dependencias)
MODULES=(
    "extranet"
    "medical_prestadora"
    "my_center"
    "extranet_patient"
    "extranet_doctor"
    "extranet_admin"
    "medical_turnos"
    "medical_reception"
    "medical_appointment_portal"
)

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Actualización de Módulos Personalizados - dev-ng        ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Menú de selección
echo -e "${YELLOW}Seleccione una opción:${NC}"
echo -e "  ${GREEN}1)${NC} Actualizar TODOS los módulos"
echo -e "  ${GREEN}2)${NC} Seleccionar módulos específicos"
echo -e "  ${GREEN}3)${NC} Salir"
echo ""
read -p "Opción: " menu_option

case $menu_option in
    1)
        echo -e "${BLUE}[i]${NC} Actualizando todos los módulos..."
        SELECTED_MODULES=("${MODULES[@]}")
        ;;
    2)
        echo -e "${BLUE}[i]${NC} Seleccione los módulos a actualizar (separados por espacio):"
        echo ""
        for i in "${!MODULES[@]}"; do
            echo -e "  ${GREEN}$((i+1)))${NC} ${MODULES[$i]}"
        done
        echo ""
        read -p "Números de módulos (ej: 1 3 5): " module_numbers
        
        # Convertir números a módulos
        SELECTED_MODULES=()
        for num in $module_numbers; do
            if [[ $num =~ ^[0-9]+$ ]] && [ $num -ge 1 ] && [ $num -le ${#MODULES[@]} ]; then
                SELECTED_MODULES+=("${MODULES[$((num-1))]}")
            else
                echo -e "${RED}[!]${NC} Número inválido: $num"
            fi
        done
        
        if [ ${#SELECTED_MODULES[@]} -eq 0 ]; then
            echo -e "${RED}[✗]${NC} No se seleccionaron módulos válidos"
            exit 1
        fi
        
        echo -e "${BLUE}[i]${NC} Módulos seleccionados: ${SELECTED_MODULES[*]}"
        ;;
    3)
        echo -e "${YELLOW}[i]${NC} Saliendo..."
        exit 0
        ;;
    *)
        echo -e "${RED}[✗]${NC} Opción inválida"
        exit 1
        ;;
esac

echo ""

# Preguntar si cargar datos demo
echo -e "${YELLOW}[?]${NC} ¿Cargar/actualizar datos demo? (s/n)"
read -r load_demo_response
if [[ "$load_demo_response" =~ ^[Ss]$ ]]; then
    LOAD_DEMO_DATA="yes"
    echo -e "${BLUE}[i]${NC} Se cargarán datos demo durante la actualización"
    echo -e "${YELLOW}[!]${NC} NOTA: Esto reinstalará el módulo para cargar los demos"
else
    LOAD_DEMO_DATA="no"
    echo -e "${BLUE}[i]${NC} Solo se actualizará el código"
fi

echo ""

# Preguntar si instalar módulos faltantes automáticamente
echo -e "${YELLOW}[?]${NC} ¿Instalar automáticamente todos los módulos que no estén instalados? (s/n)"
read -r auto_install_response
if [[ "$auto_install_response" =~ ^[Ss]$ ]]; then
    AUTO_INSTALL="yes"
    echo -e "${BLUE}[i]${NC} Se instalarán automáticamente todos los módulos faltantes"
else
    AUTO_INSTALL="no"
    echo -e "${BLUE}[i]${NC} Se preguntará por cada módulo no instalado"
fi

echo ""

# Función para verificar si un módulo está instalado
check_module_installed() {
    local module=$1
    echo -e "${YELLOW}[INFO]${NC} Verificando módulo: ${module}"
    
    result=$($ODOO_BIN shell -c $ODOO_CONF -d $DB_NAME --no-http << EOF 2>&1
import sys
try:
    module = env['ir.module.module'].search([('name', '=', '${module}'), ('state', '=', 'installed')], limit=1)
    if module:
        print("INSTALLED")
    else:
        print("NOT_INSTALLED")
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)
EOF
)
    
    if echo "$result" | grep -q "INSTALLED"; then
        return 0
    else
        return 1
    fi
}

# Función para instalar un módulo
install_module() {
    local module=$1
    echo -e "${BLUE}[→]${NC} Instalando módulo: ${GREEN}${module}${NC}"
    
    # Instalar módulo (siempre carga demos en instalación)
    LOG_FILE="/tmp/ng-update/odoo-install-${module}.log"
    $ODOO_BIN -c $ODOO_CONF -d $DB_NAME -i $module --stop-after-init --no-http --logfile="$LOG_FILE" 2>&1
    echo -e "${BLUE}[i]${NC} Log guardado en: $LOG_FILE"
    
    if [ ${PIPESTATUS[0]} -eq 0 ]; then
        echo -e "${GREEN}[✓]${NC} Módulo ${module} instalado correctamente"
        return 0
    else
        echo -e "${RED}[✗]${NC} Error al instalar módulo ${module}"
        echo -e "${YELLOW}[!]${NC} Ver log: /tmp/ng-update/odoo-install-${module}.log"
        return 1
    fi
}

# Función para actualizar un módulo
update_module() {
    local module=$1
    echo -e "${BLUE}[→]${NC} Actualizando módulo: ${GREEN}${module}${NC}"
    
    # Ejecutar actualización
    if [ "$LOAD_DEMO_DATA" = "yes" ]; then
        # Reinstalar para cargar demos (usando Python API)
        echo -e "${YELLOW}[i]${NC} Reinstalando ${module} con datos demo..."
        LOG_FILE="/tmp/ng-update/odoo-update-${module}.log"
        $ODOO_BIN shell -c $ODOO_CONF -d $DB_NAME --no-http --logfile="$LOG_FILE" << EOF 2>&1
import sys
try:
    # Buscar módulo
    module = env['ir.module.module'].search([('name', '=', '${module}'), ('state', '=', 'installed')], limit=1)
    if module:
        # Desinstalar
        module.button_immediate_uninstall()
        env.cr.commit()
        # Reinstalar
        module = env['ir.module.module'].search([('name', '=', '${module}'), ('state', '=', 'uninstalled')], limit=1)
        module.button_immediate_install()
        env.cr.commit()
        print("SUCCESS")
    else:
        print("ERROR: Module not found")
        sys.exit(1)
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)
EOF
        echo -e "${BLUE}[i]${NC} Log guardado en: $LOG_FILE"
    else
        # Solo actualizar sin demos
        LOG_FILE="/tmp/ng-update/odoo-update-${module}.log"
        $ODOO_BIN -c $ODOO_CONF -d $DB_NAME -u $module --stop-after-init --no-http --logfile="$LOG_FILE" 2>&1
        echo -e "${BLUE}[i]${NC} Log guardado en: $LOG_FILE"
    fi
    
    if [ ${PIPESTATUS[0]} -eq 0 ]; then
        echo -e "${GREEN}[✓]${NC} Módulo ${module} actualizado correctamente"
        return 0
    else
        echo -e "${RED}[✗]${NC} Error al actualizar módulo ${module}"
        echo -e "${YELLOW}[!]${NC} Ver log: /tmp/ng-update/odoo-update-${module}.log"
        return 1
    fi
}

# Contador de módulos
total_modules=${#SELECTED_MODULES[@]}
updated_count=0
skipped_count=0
error_count=0

echo -e "${BLUE}Total de módulos a procesar: ${total_modules}${NC}"
echo ""

# Procesar cada módulo
for module in "${SELECTED_MODULES[@]}"; do
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    
    # Verificar si el módulo existe en custom_addons
    if [ ! -d "${CUSTOM_ADDONS}/${module}" ]; then
        echo -e "${YELLOW}[⊘]${NC} Módulo ${module} no encontrado en custom_addons - OMITIDO"
        ((skipped_count++))
        continue
    fi
    
    # Verificar si está instalado
    if check_module_installed "$module"; then
        # Actualizar módulo
        if update_module "$module"; then
            ((updated_count++))
        else
            ((error_count++))
            echo -e "${RED}[!]${NC} ¿Continuar con el siguiente módulo? (s/n)"
            read -r response
            if [[ ! "$response" =~ ^[Ss]$ ]]; then
                echo -e "${RED}[✗]${NC} Actualización cancelada por el usuario"
                exit 1
            fi
        fi
    else
        echo -e "${YELLOW}[⊘]${NC} Módulo ${module} no está instalado"
        
        # Decidir si instalar automáticamente o preguntar
        should_install="no"
        if [ "$AUTO_INSTALL" = "yes" ]; then
            should_install="yes"
            echo -e "${BLUE}[i]${NC} Instalando automáticamente..."
        else
            echo -e "${YELLOW}[?]${NC} ¿Desea instalarlo ahora? (s/n)"
            read -r install_response
            if [[ "$install_response" =~ ^[Ss]$ ]]; then
                should_install="yes"
            fi
        fi
        
        if [ "$should_install" = "yes" ]; then
            if install_module "$module"; then
                ((updated_count++))
            else
                ((error_count++))
                echo -e "${RED}[!]${NC} ¿Continuar con el siguiente módulo? (s/n)"
                read -r response
                if [[ ! "$response" =~ ^[Ss]$ ]]; then
                    echo -e "${RED}[✗]${NC} Proceso cancelado por el usuario"
                    exit 1
                fi
            fi
        else
            echo -e "${YELLOW}[⊘]${NC} Módulo ${module} omitido"
            ((skipped_count++))
        fi
    fi
    
    echo ""
done

# Resumen final
echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║                    RESUMEN DE ACTUALIZACIÓN                ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo -e "${GREEN}✓ Actualizados:${NC} ${updated_count}"
echo -e "${YELLOW}⊘ Omitidos:${NC} ${skipped_count}"
echo -e "${RED}✗ Errores:${NC} ${error_count}"
echo ""

# Reiniciar servicio si hubo actualizaciones exitosas
if [ $updated_count -gt 0 ]; then
    echo -e "${YELLOW}[?]${NC} ¿Desea reiniciar el servicio Odoo? (s/n)"
    read -r restart_response
    if [[ "$restart_response" =~ ^[Ss]$ ]]; then
        echo -e "${BLUE}[→]${NC} Reiniciando servicio odoo19e-dev-ng..."
        sudo systemctl restart odoo19e-dev-ng
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}[✓]${NC} Servicio reiniciado correctamente"
            echo -e "${BLUE}[i]${NC} Esperando 8 segundos para que el servicio inicie..."
            sleep 8
            echo -e "${GREEN}[✓]${NC} Listo! Puede acceder a: https://dev-ng.hospitalprivadosalta.ar"
        else
            echo -e "${RED}[✗]${NC} Error al reiniciar el servicio"
        fi
    fi
fi

echo ""
echo -e "${GREEN}[✓]${NC} Proceso completado"
