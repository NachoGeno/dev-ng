#!/bin/bash

###############################################################################
# Script de Actualización de Módulos Personalizados
# Instancia: dev-mtg
# Base de datos: dev-mtg-production
###############################################################################

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuración de la instancia
ODOO_BIN="/home/go/apps/develop/odoo/dev-mtg/venv/bin/python3 /home/go/apps/develop/odoo/dev-mtg/odoo-server/odoo-bin"
ODOO_CONF="/home/go/apps/develop/odoo/dev-mtg/odoo.conf"
DB_NAME="dev-mtg-production"
CUSTOM_ADDONS="/home/go/apps/develop/odoo/dev-mtg/custom_addons"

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
echo -e "${BLUE}║   Actualización de Módulos Personalizados - dev-mtg       ║${NC}"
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

# Función para actualizar un módulo
update_module() {
    local module=$1
    echo -e "${BLUE}[→]${NC} Actualizando módulo: ${GREEN}${module}${NC}"
    
    # Ejecutar actualización
    $ODOO_BIN -c $ODOO_CONF -d $DB_NAME -u $module --stop-after-init --no-http 2>&1 | tee /tmp/odoo-update-${module}.log
    
    if [ ${PIPESTATUS[0]} -eq 0 ]; then
        echo -e "${GREEN}[✓]${NC} Módulo ${module} actualizado correctamente"
        return 0
    else
        echo -e "${RED}[✗]${NC} Error al actualizar módulo ${module}"
        echo -e "${YELLOW}[!]${NC} Ver log: /tmp/odoo-update-${module}.log"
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
        echo -e "${YELLOW}[⊘]${NC} Módulo ${module} no está instalado - OMITIDO"
        ((skipped_count++))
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
        echo -e "${BLUE}[→]${NC} Reiniciando servicio odoo19e-dev-mtg..."
        sudo systemctl restart odoo19e-dev-mtg
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}[✓]${NC} Servicio reiniciado correctamente"
            echo -e "${BLUE}[i]${NC} Esperando 8 segundos para que el servicio inicie..."
            sleep 8
            echo -e "${GREEN}[✓]${NC} Listo! Puede acceder a: https://dev-mtg.hospitalprivadosalta.ar"
        else
            echo -e "${RED}[✗]${NC} Error al reiniciar el servicio"
        fi
    fi
fi

echo ""
echo -e "${GREEN}[✓]${NC} Proceso completado"
