# Gateway Softrigx – Odoo WhatsApp AI Gateway

## Propósito del documento

Este documento define el **contexto inicial, arquitectura y lineamientos de desarrollo** para el módulo **Gateway Softrigx** que será desarrollado sobre **Odoo Enterprise 19**.

El objetivo del módulo es crear un **Gateway universal de mensajería inteligente** que conecte:

- WhatsApp Business API
- Odoo
- Motores de Inteligencia Artificial

Este módulo funcionará como **infraestructura base reutilizable** para múltiples industrias.

---

# Objetivo del módulo

Crear un **Gateway central de comunicación cliente‑empresa** que permita:

1. Recibir mensajes desde WhatsApp Business API
2. Procesar mensajes dentro de Odoo
3. Integrar motores de Inteligencia Artificial
4. Conectar con módulos internos de Odoo
5. Ejecutar lógica de negocio configurable
6. Registrar trazabilidad completa

Este módulo debe ser **agnóstico al rubro**.

Debe poder adaptarse a:

- centros médicos
- ecommerce
- soporte técnico
- reservas
- atención al cliente
- ventas
- CRM

La lógica específica de cada industria se implementará mediante **módulos adicionales**.

Ejemplo:

```
odoo_whatsapp_gateway (core)

odoo_whatsapp_medical
odoo_whatsapp_ecommerce
odoo_whatsapp_support
```

---

# Arquitectura conceptual

El sistema tendrá **4 capas principales**.

---

# 1. Gateway de Mensajería

Encargado de:

- recibir webhooks de WhatsApp
- normalizar mensajes
- gestionar sesiones
- enrutar conversaciones

Este gateway debe soportar:

- WhatsApp Business API
- BSPs (Twilio, 360dialog, etc)
- Meta Cloud API directa

El diseño debe permitir agregar **nuevos proveedores fácilmente**.

---

# 2. Motor Conversacional

Encargado de:

- interpretar mensajes
- identificar intención
- ejecutar flujos
- consultar IA cuando corresponda

Este motor debe permitir:

- flujos determinísticos
- flujos asistidos por IA
- workflows personalizados

---

# 3. Integración con Odoo

El sistema debe integrarse con:

- CRM
- Contacts
- Live Chat
- Helpdesk
- Sales
- Calendar
- Booking
- Marketing Automation

Debe poder:

- crear leads
- abrir tickets
- asignar operadores
- registrar conversaciones
- programar eventos

---

# 4. Motor de Inteligencia Artificial

El sistema debe poder conectarse con:

- OpenAI
- Gemini
- Claude
- modelos locales (Ollama, Mistral, LLaMA)

La IA se utilizará para:

- interpretar intención
- responder consultas
- guiar flujos conversacionales
- resumir conversaciones
- clasificar tickets

La IA **nunca ejecuta lógica de negocio directamente**.

La IA solo **asiste al motor conversacional**.

---

# Principios de diseño

## Modularidad

Todo debe ser extensible mediante:

- modelos
- hooks
- servicios
- plugins

---

## Desacople

No debe haber lógica médica dentro del core.

Las industrias se implementarán mediante módulos adicionales.

---

## Multi proveedor

Debe soportar:

- Twilio
- Meta Cloud API
- 360dialog
- Gupshup

Mediante **drivers de proveedor**.

---

## Seguridad

El sistema debe incluir:

- sanitización de mensajes
- protección contra prompt injection
- validación de payloads
- control de acceso
- auditoría completa

---

## Escalabilidad

El sistema debe poder manejar:

- miles de conversaciones simultáneas
- múltiples empresas
- múltiples números de WhatsApp
- múltiples idiomas

---

# Flujo de comunicación

### Paso 1

Cliente envía mensaje por WhatsApp.

---

### Paso 2

Proveedor envía webhook a Odoo.

---

### Paso 3

Gateway procesa el mensaje:

- valida origen
- registra conversación
- normaliza payload

---

### Paso 4

Motor conversacional evalúa:

- intención
- contexto
- estado de conversación

---

### Paso 5

El motor decide:

1. responder directo
2. consultar IA
3. ejecutar acción Odoo
4. escalar a humano

---

### Paso 6

Respuesta enviada a WhatsApp.

---

# Gestión de conversaciones

El sistema debe manejar:

- sesiones de usuario
- contexto de conversación
- historial de mensajes
- estado de flujo

Cada conversación debe tener:

```
conversation_id
partner_id
channel
status
context
last_message
assigned_user
```

---

# Manejo de IA

Cuando se utilice IA:

El backend debe enviar:

- contexto de conversación
- instrucciones del agente
- reglas de seguridad
- datos relevantes de Odoo

La IA devuelve texto.

El backend valida respuesta antes de enviarla.

---

# Seguridad contra Prompt Injection

El sistema debe implementar:

- filtrado de inputs
- reglas de conversación
- limitación de comandos
- verificación de salida de IA

El usuario nunca debe poder:

- modificar comportamiento del agente
- acceder a prompts
- ejecutar instrucciones del sistema

---

# Trazabilidad

Todo evento debe registrarse:

```
mensaje recibido
mensaje procesado
respuesta IA
acción ejecutada
usuario asignado
timestamp
```

Esto permitirá:

- auditoría
- debugging
- entrenamiento de flujos

---

# Soporte de mensajes

El gateway debe soportar:

- texto
- audio
- imágenes
- documentos
- botones interactivos
- templates

Para audio:

- transcripción antes de procesar

---

# Administración desde Odoo

Debe existir interfaz de configuración.

## Configuración de WhatsApp

- número
- proveedor
- tokens
- webhooks

---

## Configuración IA

- proveedor
- modelo
- temperatura
- tokens

---

## Configuración flujos

- reglas
- triggers
- acciones

---

# Modelos sugeridos en Odoo

```
whatsapp.gateway
whatsapp.provider
whatsapp.conversation
whatsapp.message
whatsapp.session
whatsapp.flow
whatsapp.intent
whatsapp.ai.config
```

---

# Funcionalidades clave del módulo

El core debe permitir:

1. recibir mensajes WhatsApp
2. responder mensajes
3. registrar conversaciones
4. integrar IA
5. ejecutar acciones Odoo
6. escalar a operador humano
7. crear leads CRM
8. abrir tickets helpdesk

---

# Casos de uso iniciales

## Atención al cliente

respuestas automáticas

---

## Creación de leads

si detecta intención de compra

---

## Soporte técnico

abrir ticket

---

## Reservas

calendar booking

---

# Resultado esperado

Este módulo debe convertirse en una **infraestructura de comunicación inteligente para Odoo**, reutilizable en múltiples industrias.

WhatsApp será el **canal principal de interacción cliente‑empresa**.

El sistema debe ser:

- robusto
- escalable
- seguro
- extensible
- preparado para producción

---

# Estado de Implementación

## Fase 1: Core Foundation — ✅ Completada (v19.0.1.0.0)

**Modelos creados (7 nuevos + 3 extensiones):**

| Modelo | Tipo | Descripción |
|--------|------|-------------|
| `gateway.channel.config` | Nuevo | Configuración de canal (WA/livechat), agente IA, chatbot fallback, reglas routing |
| `gateway.routing.rule` | Nuevo | Reglas: always/keyword/regex → ai_agent/chatbot/human |
| `gateway.conversation` | Nuevo | Sesión: estado (active/waiting_human/escalated/closed), slots, context JSON |
| `gateway.conversation.slot` | Nuevo | Datos recolectados (text/date/email/phone/number/selection) con confirmación |
| `gateway.conversation.tag` | Nuevo | Etiquetas con color |
| `gateway.conversation.metric` | Nuevo | Métricas (response_time, tokens, satisfaction, etc.) |
| `gateway.audit.log` | Nuevo | Auditoría (message_in/out, ai_response, escalation, error, state_change) |
| `whatsapp.account` | Heredado | + gateway_enabled, override _process_messages() |
| `discuss.channel` | Heredado | + gateway_conversation_id, gateway_config_id |
| `ai.agent` | Heredado | + whatsapp_enabled, max_concurrent_conversations |

**Hook principal:** `whatsapp.account._process_messages()` → intercepta mensajes WA → gateway processing

**Vistas:** Form/list/kanban/search para todos los modelos, herencias en WA account y AI agent, menú raíz "Gateway IA"

**Seguridad:** `res.groups.privilege` (patrón Odoo 19) + 14 reglas ACL + record rules multi-company

---

## Fase 2: AI Integration — ✅ Completada (v19.0.2.0.0)

**AI Topic:** `ai_topic_gateway_whatsapp` con instrucciones detalladas para comunicación WhatsApp

**AI Tools (3 ir.actions.server):**
- `Gateway: Escalate to Human` — escala conversación con motivo
- `Gateway: Save Collected Data` — guarda slots (nombre, email, teléfono, etc.)
- `Gateway: Close Conversation` — cierra conversación cuando se resuelve

**AI Agent:** `WhatsApp Gateway Agent` — creado via post_init_hook, usa gpt-4o, estilo balanced

**Cron:** Auto-cierre de conversaciones inactivas (configurable por canal, cada 1 hora)

**Audit:** Logging automático en message_in, ai_response, escalation, close, state_change

**Traducciones:** Archivo `i18n/es.po` completo con ~180 entradas en español

**Flujo AI completo:**
```
WA Message → _process_messages() override
  → config._process_incoming_message(channel, msg)
    → _find_or_create_conversation()
    → conversation._handle_incoming_message()
      → _log_audit('message_in')
      → _apply_routing_rules() → asigna ai_agent
      → _generate_ai_response()
        → agent._retrieve_chat_history(channel)
        → agent._generate_response(prompt, history, gateway_context)
          → LLM API + tool calls (escalate/save_slot/close)
        → agent._post_ai_response(channel, message)
        → _log_audit('ai_response')
```

---

## Fase 3: Multi-Provider LLM — ✅ Completada (v19.0.3.0.0)

**Proveedores añadidos:**

| Proveedor | Modelos | API |
|-----------|---------|-----|
| **Anthropic** | Claude Sonnet 4, Claude 3.7 Sonnet, Claude 3.5 Sonnet v2, Claude 3.5 Haiku, Claude 3 Opus | Messages API nativa |
| **Ollama (Local)** | Llama 3.3, Llama 3.1, Mistral, Mixtral, Qwen 2.5, DeepSeek R1, Phi-4, Gemma 2 | OpenAI Chat Completions compatible |

**Arquitectura:**
- `GatewayLLMApiService` extiende `LLMApiService` nativo de Odoo 19
- Registra providers en la lista global `PROVIDERS` al cargar el módulo (idempotente)
- `_request_llm_anthropic()` — implementa Anthropic Messages API con soporte de tools
- `_request_llm_ollama()` — implementa Chat Completions para Ollama local, timeout extendido
- Override de `ai.agent._generate_response()` — despacha a `GatewayLLMApiService` para providers gateway
- Override de `ai.agent._get_llm_model_selection()` — incluye modelos Anthropic/Ollama en dropdown

**Configuración (Settings → Gateway AI):**
- `gateway.anthropic_key` — Clave API Anthropic (también via env `GATEWAY_ANTHROPIC_TOKEN`)
- `gateway.ollama_base_url` — URL del servidor Ollama (default: `http://localhost:11434`, también via env `GATEWAY_OLLAMA_URL`)

**Archivos nuevos:**
- `utils/__init__.py` + `utils/llm_service.py` — `GatewayLLMApiService` + `register_gateway_providers()`
- `models/res_config_settings.py` — campos de configuración
- `views/res_config_settings_views.xml` — UI Settings

**Traducciones:** es.po actualizado con entradas de Fase 3

---

## Fase 4: Analytics & Admin — ✅ Completada (v19.0.4.0.0)

**Campos analíticos computados en `gateway.conversation`:**
- `duration_minutes` — duración en minutos (stored, basado en started_at/ended_at)
- `is_escalated` — flag booleano si fue escalada a humano
- `is_resolved_by_ai` — flag booleano si fue cerrada sin escalación con AI
- `started_date` — fecha para agrupación en reportes
- `metric_ids` / `audit_log_ids` — O2M hacia métricas y auditoría

**Campos relacionados para groupby en audit log y métricas:**
- `channel_config_id`, `channel_type`, `ai_agent_id`, `partner_id`, `log_date` / `metric_date`

**Vistas analíticas (3 modelos × 3 tipos):**

| Modelo | Vistas | Descripción |
|--------|--------|-------------|
| `gateway.conversation` | pivot, graph, search (analytics) | Conversaciones por estado/fecha/canal/agente |
| `gateway.audit.log` | list, pivot, graph, search | Acciones por tipo/fecha con decoraciones por color |
| `gateway.conversation.metric` | list, pivot, graph, search | Métricas de rendimiento (response_time, tokens, satisfaction) |

**Menú Analytics (Gateway AI → Analytics):**
- Conversation Analytics (graph → pivot → list)
- Metrics (pivot → graph → list)
- Audit Log (list → pivot → graph)

**Tabs en formulario de conversación:** Metrics + Audit Log

**Traducciones:** es.po actualizado (~240 entradas)

---

## Fase 5: LiveChat Web Integration — ✅ Completada (v19.0.5.0.0)

**Arquitectura:** Hooks into native `ai_livechat` flow via `discuss.channel._message_post_after_hook`.
The gateway does NOT replace AI response generation — it provides a unified tracking layer.

**Hook principal:** `discuss.channel._message_post_after_hook()` → detecta livechat + gateway config → crea/actualiza `gateway.conversation` → audit log

**Flujo LiveChat completo:**
```
Visitor message → discuss.channel.message_post()
  → _message_post_after_hook() [im_livechat: chatbot handling]
  → _message_post_after_hook() [gateway: tracking]
    → _gateway_process_livechat_message()
      → Find gateway.channel.config by livechat_channel_id
      → Filter: skip bot/agent messages, only track visitor
      → _gateway_find_or_create_livechat_conversation()
        → Detect visitor partner from channel members
        → Link discuss_channel ↔ gateway_conversation
      → _log_audit('message_in')
      → Update message_count + last_message_at
  → AI response handled by native ai_livechat (ai.agent._generate_response_for_channel)
```

**Cambios en modelos:**
- `discuss.channel` — override `_message_post_after_hook`, nuevos métodos `_gateway_process_livechat_message` y `_gateway_find_or_create_livechat_conversation`
- `gateway.channel.config` — constraint `_check_livechat_channel` + required en vista

**Vistas actualizadas:**
- `gateway_channel_config_views.xml` — `livechat_channel_id` con `required` condicional + columna en list view

**Beneficios:**
- Conversaciones WhatsApp y LiveChat en la misma analítica
- Audit log unificado para ambos canales
- Slots y tags compartidos
- Auto-close cron aplica a ambos tipos

---

## Fase 6: Security Hardening — ✅ Completada (v19.0.6.0.0)

**Nuevo módulo `utils/security.py`:**

| Componente | Función | Descripción |
|-----------|---------|-------------|
| Anti-prompt-injection | `detect_prompt_injection()` | 15+ regex patterns: instruction override, role hijacking, system prompt extraction, delimiter injection, encoding bypass |
| Input sanitization | `sanitize_input()` | Strip control chars, collapse whitespace, truncate to max length |
| Rate limiting | `check_rate_limit()` / `RateLimiter` | Sliding window in-memory per worker; configurable RPM per partner/channel |
| PII masking | `mask_sensitive_data()` | Credit cards, emails, phones, DNI/CUIT argentino |

**Integración en pipeline de mensajes:**
- `gateway_conversation._handle_incoming_message()` — rate limit → sanitize → injection detect → audit (PII masked)
- `discuss_channel._gateway_process_livechat_message()` — misma cadena de seguridad
- `gateway_conversation._log_audit()` — PII masking centralizado (configurable)

**Configuración (Settings → Gateway AI → Security):**
- `gateway.rate_limit_rpm` — Máx mensajes/minuto (default 30)
- `gateway.prompt_injection_detection` — Activar/desactivar (default True)
- `gateway.mask_pii_audit` — Enmascarar PII en auditoría (default True)
- `gateway.max_message_length` — Longitud máxima de mensaje (default 4096)

**Record rules reforzadas (6 reglas multi-company):**
- `gateway.conversation` — por `company_id`
- `gateway.channel.config` — por `company_id`
- `gateway.routing.rule` — por `config_id.company_id`
- `gateway.conversation.slot` — por `conversation_id.company_id`
- `gateway.conversation.metric` — por `conversation_id.company_id`
- `gateway.audit.log` — por `conversation_id.company_id` + read-only para users

---

## Todas las Fases Completadas ✅

| Fase | Versión | Descripción |
|------|---------|-------------|
| 1. Core | v19.0.1.0.0 | Modelos base, WA hook, vistas, seguridad |
| 2. AI Integration | v19.0.2.0.0 | AI tools, topic, agent, cron, audit |
| 3. Multi-Provider LLM | v19.0.3.0.0 | Anthropic, Ollama, GatewayLLMApiService |
| 4. Analytics | v19.0.4.0.0 | Pivot/graph/list views, computed fields |
| 5. LiveChat Web | v19.0.5.0.0 | _message_post_after_hook, tracking unificado |
| 6. Security Hardening | v19.0.6.0.0 | Anti-injection, rate limit, PII masking, record rules |

---

## Estructura de Archivos

```
Gateway_Softrigx_odoo/
├── __init__.py                          # post_init_hook para crear AI agent
├── __manifest__.py                      # v19.0.6.0.0
├── data/
│   ├── ir_sequence_data.xml             # Secuencia GW-XXXXX
│   ├── ir_actions_server_data.xml       # 3 AI tools
│   ├── ai_topic_data.xml               # Topic WhatsApp Gateway
│   ├── ai_agent_data.xml               # (placeholder, agent via hook)
│   └── ir_cron_data.xml                # Auto-close cron
├── i18n/
│   └── es.po                           # ~280 traducciones español
├── models/
│   ├── __init__.py
│   ├── gateway_channel_config.py
│   ├── gateway_routing_rule.py
│   ├── gateway_conversation.py
│   ├── gateway_conversation_slot.py
│   ├── gateway_conversation_tag.py
│   ├── gateway_conversation_metric.py
│   ├── gateway_audit_log.py
│   ├── whatsapp_account.py
│   ├── discuss_channel.py
│   ├── ai_agent.py
│   └── res_config_settings.py          # Settings: API keys, Ollama URL
├── security/
│   ├── gateway_security.xml             # Privilege + Groups (Odoo 19)
│   └── ir.model.access.csv             # 14 reglas ACL
├── static/description/
│   └── icon.png
├── utils/
│   ├── __init__.py
│   ├── llm_service.py                  # GatewayLLMApiService (Anthropic + Ollama)
│   └── security.py                     # Anti-injection, rate limiter, PII masking
└── views/
    ├── gateway_channel_config_views.xml
    ├── gateway_routing_rule_views.xml
    ├── gateway_conversation_views.xml   # + Metrics/Audit tabs
    ├── gateway_analytics_views.xml      # Pivot/Graph/Search for analytics
    ├── whatsapp_account_views.xml
    ├── ai_agent_views.xml
    ├── gateway_menus.xml                # + Analytics menu section
    └── res_config_settings_views.xml    # Settings UI
```
