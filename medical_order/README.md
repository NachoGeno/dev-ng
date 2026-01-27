# Órdenes Médicas

Módulo base para la gestión de órdenes médicas en Odoo 19.

## Descripción

Este módulo proporciona la estructura base para registrar y gestionar órdenes médicas emitidas por obras sociales. Sirve como base para módulos específicos como rehabilitación, laboratorio e imágenes.

## Características

- **Registro de órdenes**: Número secuencial, paciente, obra social, médico prescriptor
- **Control de sesiones**: Autorizadas, consumidas, pendientes, perdidas
- **Vencimiento automático**: Configurable (default 30 días)
- **Documentos adjuntos**: Escaneo de la orden médica
- **Tipos de orden**: Rehabilitación, Laboratorio, Imágenes, Otro
- **Estados**: Borrador → Activa → Completada / Vencida / Cancelada
- **Trazabilidad**: Integración con mail.thread para seguimiento

## Dependencias

- `base`
- `mail`
- `extranet_patient` (para campo `is_patient` en res.partner)
- `medical_prestadora` (para obras sociales)

## Modelos

### `medical.order`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `name` | Char | Número de orden (secuencia OM-XXXXX) |
| `patient_id` | Many2one | Paciente |
| `prestadora_id` | Many2one | Obra social |
| `prescriber_id` | Many2one | Médico que emitió la orden |
| `diagnosis` | Text | Diagnóstico |
| `treatment` | Char | Tratamiento/práctica indicada |
| `order_type` | Selection | Tipo: rehabilitation, laboratory, imaging, other |
| `date_issued` | Date | Fecha de emisión |
| `date_expiry` | Date | Fecha de vencimiento (computed) |
| `expiry_days` | Integer | Días de validez (default: 30) |
| `sessions_authorized` | Integer | Sesiones autorizadas |
| `sessions_consumed` | Integer | Sesiones consumidas (computed) |
| `sessions_pending` | Integer | Sesiones pendientes (computed) |
| `sessions_lost` | Integer | Sesiones perdidas (computed) |
| `attachment_ids` | Many2many | Documentos adjuntos |
| `state` | Selection | Estado de la orden |

## Estados

```
draft (Borrador)
    ↓ action_activate()
active (Activa)
    ↓ action_complete() | cron_check_expiry()
completed (Completada) | expired (Vencida)

* canceled (Cancelada) → puede volver a draft
```

## Uso

1. **Crear orden**: Recepción crea la orden con datos del paciente y obra social
2. **Adjuntar escaneo**: Subir el documento escaneado
3. **Activar**: Cambiar estado a "Activa" para habilitar su uso
4. **Consumir sesiones**: Los módulos específicos (rehabilitación, etc.) consumen las sesiones
5. **Completar/Vencer**: La orden se completa al usar todas las sesiones o vence automáticamente

## Extensibilidad

Este módulo está diseñado para ser extendido. Los métodos `_compute_sessions` y `_compute_appointment_count` son base y deben ser sobrescritos por módulos específicos que vinculen turnos a las órdenes.

## Autor

Grupo Orange

## Licencia

LGPL-3
