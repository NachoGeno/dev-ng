# Guía de Configuración — Gateway Softrigx AI

## Índice
1. [Paso 1: Configurar la API Key del proveedor de IA](#paso-1-configurar-la-api-key-del-proveedor-de-ia)
2. [Paso 2: Configurar la cuenta de WhatsApp Business](#paso-2-configurar-la-cuenta-de-whatsapp-business)
3. [Paso 3: Crear el AI Agent (Agente de IA)](#paso-3-crear-el-ai-agent)
4. [Paso 4: Crear el Gateway Channel (Canal Gateway)](#paso-4-crear-el-gateway-channel)
5. [Paso 5: Probar el flujo completo](#paso-5-probar-el-flujo-completo)
6. [Paso 6 (Opcional): Configurar LiveChat](#paso-6-opcional-configurar-livechat)
7. [Configuración de Seguridad](#configuración-de-seguridad)
8. [Solución de Problemas](#solución-de-problemas)

---

## Paso 1: Configurar la API Key del proveedor de IA

El módulo soporta 4 proveedores de IA. Solo necesitás configurar **uno**:

### Opción A: OpenAI (GPT-4o, GPT-4.1, GPT-5)

1. Ir a **Ajustes → General → AI**
2. En la sección **OpenAI**, activar "Enable custom OpenAI API key"
3. Pegar tu API Key de OpenAI (la obtenés en https://platform.openai.com/api-keys)
4. Guardar

### Opción B: Google Gemini

1. Ir a **Ajustes → General → AI**
2. En la sección **Google**, activar "Enable custom Google API key"
3. Pegar tu API Key de Google AI (la obtenés en https://aistudio.google.com/apikey)
4. Guardar

### Opción C: Anthropic Claude

1. Ir a **Ajustes → Gateway AI → LLM Providers**
2. En "Anthropic Claude", pegar tu API Key (la obtenés en https://console.anthropic.com/)
3. Guardar

### Opción D: Ollama (Modelos locales gratuitos)

1. Instalar Ollama en tu servidor: `curl -fsSL https://ollama.com/install.sh | sh`
2. Descargar un modelo: `ollama pull llama3.1` (o `mistral`, `gemma2`, etc.)
3. Ir a **Ajustes → Gateway AI → LLM Providers**
4. En "Ollama", poner la URL del servidor (por defecto `http://localhost:11434`)
5. Guardar

> **¿Cuál elegir?** Para producción: OpenAI o Google. Para desarrollo/pruebas sin costo: Ollama.

---

## Paso 2: Configurar la cuenta de WhatsApp Business

### 2.1 Crear la App en Meta for Developers

1. Ir a https://developers.facebook.com/
2. Crear una nueva App → Tipo: **Business**
3. Agregar el producto **WhatsApp** a la app
4. En WhatsApp → Getting Started, anotar:
   - **Phone Number ID** (ej: `123456789012345`)
   - **WhatsApp Business Account ID** (ej: `987654321098765`)
   - **Temporary Access Token** (para pruebas; después generás uno permanente)
5. En Basic Settings → anotar:
   - **App ID** (ej: `1234567890`)
   - **App Secret** (ej: `00112233445566778899aabbccddeeff`)

### 2.2 Configurar en Odoo

1. Ir a **WhatsApp → Configuración → Cuentas de WhatsApp**
2. Crear nueva cuenta:

| Campo | Valor | Dónde lo obtengo |
|-------|-------|-------------------|
| **Name** | Mi Empresa WhatsApp | Nombre libre |
| **App ID** | `1234567890` | Meta → App Dashboard → Basic Settings |
| **App Secret** | `00112233...` | Meta → App Dashboard → Basic Settings |
| **Account ID** | `987654321098765` | Meta → WhatsApp → Getting Started |
| **Phone Number ID** | `123456789012345` | Meta → WhatsApp → Getting Started |
| **Access Token** | `EAAxxxxxxxx...` | Meta → WhatsApp → API Setup → Generate Token |

3. Clic en **"Probar Conexión"** → debe mostrar "Credentials look good!"
4. Clic en **"Sincronizar Templates"** para importar plantillas existentes

### 2.3 Configurar el Webhook en Meta

1. En Odoo, copiar la **Callback URL** que se muestra en la cuenta
   - Formato: `https://tu-dominio.com/whatsapp/webhook`
2. Copiar el **Webhook Verify Token** (se genera automáticamente)
3. En Meta → WhatsApp → Configuration → Callback URL:
   - Pegar la Callback URL
   - Pegar el Verify Token
   - Clic en "Verify and Save"
4. Suscribirse al campo **messages**

> **IMPORTANTE:** Tu servidor Odoo debe ser accesible desde internet (HTTPS obligatorio).
> Si estás en desarrollo local, usá ngrok: `ngrok http 3100`

---

## Paso 3: Crear el AI Agent (Agente de IA)

### 3.1 Crear un Topic de Conocimiento

1. Ir a **AI → Topics** (o buscar "AI Topics" en la barra de búsqueda)
2. Crear nuevo Topic:
   - **Name:** Ej: "Soporte al Cliente"
   - **Content:** Pegar aquí toda la información que el agente necesita saber
     (FAQs, políticas, horarios, precios, etc.)
   - Podés agregar múltiples entradas al mismo topic

### 3.2 Crear el AI Agent

1. Ir a **AI → Agents** (o buscar "AI Agents")
2. Crear nuevo Agente:

| Campo | Valor recomendado |
|-------|-------------------|
| **Name** | Asistente de Soporte |
| **Provider** | OpenAI / Google / Anthropic / Ollama |
| **Model** | gpt-4o / gemini-2.5-flash / claude-3.5-sonnet / llama3.1 |
| **Temperature style** | Balanced (o Analytical para respuestas precisas) |
| **Greeting message** | ¡Hola! Soy el asistente virtual. ¿En qué puedo ayudarte? |
| **Instructions** | (ver ejemplo abajo) |
| **Topics** | Seleccionar el Topic creado en 3.1 |

**Ejemplo de Instructions:**
```
Sos un asistente virtual de atención al cliente para [Nombre de la Empresa].

Reglas:
- Respondé siempre en español
- Sé conciso y amable
- Si no sabés la respuesta, usá la herramienta "escalate_conversation" para derivar a un humano
- Si el cliente quiere agendar un turno, pedile nombre completo, DNI y motivo de consulta
- Usá "save_conversation_slot" para guardar los datos que te da el cliente
- Cuando hayas recopilado toda la info necesaria, confirmá los datos con el cliente

Horario de atención humana: Lunes a Viernes 8:00-18:00
```

### 3.3 Asignar las AI Tools del Gateway

En el agente, ir a la pestaña **Tools** y agregar:
- **Gateway: Escalar conversación** → Permite al agente derivar a un humano
- **Gateway: Guardar slot** → Permite al agente guardar datos del cliente
- **Gateway: Cerrar conversación** → Permite al agente finalizar la charla

> Estas 3 herramientas se crearon automáticamente al instalar el módulo.

---

## Paso 4: Crear el Gateway Channel (Canal Gateway)

1. Ir a **Gateway AI → Configuración → Gateway Channels**
2. Crear nuevo canal:

| Campo | Valor |
|-------|-------|
| **Name** | WhatsApp Soporte |
| **Channel Type** | WhatsApp |
| **WhatsApp Account** | (seleccionar la cuenta del Paso 2) |
| **AI Agent** | (seleccionar el agente del Paso 3) |
| **Welcome Message** | ¡Bienvenido! Soy un asistente virtual. ¿En qué puedo ayudarte? |
| **Fallback Action** | Transfer to Human Operator |
| **Fallback Message** | Lo siento, voy a conectarte con un operador humano. |
| **Auto-close After (hours)** | 24 |

3. (Opcional) Agregar **Routing Rules** para derivar mensajes específicos:
   - Ej: Keyword "urgente" → Transfer to Human Operator
   - Ej: Keyword "precio" → AI Agent: Agente de Ventas

4. Guardar

---

## Paso 5: Probar el flujo completo

### 5.1 Test rápido desde Meta

1. En Meta → WhatsApp → API Setup
2. Usar la sección "Send and receive messages"
3. Enviar un mensaje de prueba al número configurado
4. Verificar en Odoo:
   - **Gateway AI → Conversations** → debe aparecer la nueva conversación
   - La conversación debe mostrar estado "Active"
   - Los mensajes de IA deben aparecer en el hilo de discuss

### 5.2 Test desde WhatsApp real

1. Desde tu celular, enviar un mensaje al número de WhatsApp Business
2. El agente de IA debe responder automáticamente
3. Probar:
   - Hacer una pregunta que el agente pueda responder (basado en el Topic)
   - Escribir "quiero hablar con un humano" → debe escalar
   - Dar datos personales → deben guardarse como Slots en la conversación

### 5.3 Verificar en el dashboard

1. **Gateway AI → Conversations** → ver la conversación creada
2. Abrir la conversación:
   - Pestaña **Slots**: datos recopilados
   - Pestaña **Metrics**: tiempos de respuesta
   - Pestaña **Audit Logs**: todas las acciones registradas
3. **Gateway AI → Analytics → Conversation Analytics** → gráficos

### 5.4 Verificar logs del servidor (si algo no funciona)

```bash
# Ver logs en tiempo real
sudo journalctl -u odoo19e-dev-mtg -f | grep -i gateway

# O si usás log file:
tail -f /var/log/odoo/odoo-server.log | grep -i gateway
```

---

## Paso 6 (Opcional): Configurar LiveChat

### 6.1 Crear canal de LiveChat nativo

1. Ir a **Live Chat → Canales**
2. Crear un nuevo canal (ej: "Soporte Web")
3. En la pestaña **Rules** agregar una regla:
   - **AI Agent**: seleccionar tu agente
   - **URL**: `/` (todas las páginas) o una URL específica
4. Guardar

### 6.2 Crear Gateway Channel para LiveChat

1. Ir a **Gateway AI → Configuración → Gateway Channels**
2. Crear nuevo canal:

| Campo | Valor |
|-------|-------|
| **Name** | LiveChat Soporte Web |
| **Channel Type** | LiveChat |
| **LiveChat Channel** | (seleccionar el canal del paso 6.1) |
| **AI Agent** | (seleccionar tu agente) |

3. Guardar

### 6.3 Probar

1. Ir al frontend de tu sitio web (la URL donde configuraste la regla)
2. Debe aparecer el botón de LiveChat
3. Escribir un mensaje → el AI Agent responde
4. Verificar que la conversación aparece en **Gateway AI → Conversations** con tipo "LiveChat"
5. La analítica ahora muestra WhatsApp + LiveChat juntos

---

## Configuración de Seguridad

Ir a **Ajustes → Gateway AI → Security**:

| Setting | Default | Descripción |
|---------|---------|-------------|
| **Rate Limit** | 30 msg/min | Máximo de mensajes por minuto por contacto. Previene spam. |
| **Prompt Injection Detection** | ✅ Activo | Bloquea mensajes que intentan hackear las instrucciones del AI. |
| **PII Masking** | ✅ Activo | Enmascara datos sensibles (emails, teléfonos, DNI) en logs de auditoría. |
| **Max Message Length** | 4096 chars | Mensajes más largos se truncan automáticamente. |

---

## Solución de Problemas

### "No AI agent configured for conversation"
→ Verificar que el Gateway Channel tenga un AI Agent asignado.

### "No API key set for provider"
→ Ir a Ajustes y verificar que la API key del proveedor esté configurada.

### El webhook no recibe mensajes
→ Verificar:
1. La Callback URL es accesible desde internet (HTTPS)
2. El Verify Token coincide
3. Está suscripto al campo "messages" en Meta

### El agente responde en inglés
→ Agregar en las Instructions del agente: "Respondé siempre en español"

### Rate limit exceeded
→ Aumentar el límite en Ajustes → Gateway AI → Security → Rate Limit.
→ O poner 0 para desactivar.

### Prompt injection blocked
→ Un usuario intentó inyectar instrucciones maliciosas. Se registra en Audit Logs.
→ Si es falso positivo, desactivar en Security settings (no recomendado).

---

## Resumen del flujo

```
                    ┌─────────────────┐
                    │  Meta WhatsApp   │
                    │   Cloud API      │
                    └────────┬────────┘
                             │ webhook POST
                             ▼
                    ┌─────────────────┐
                    │  Odoo WhatsApp   │
                    │  Account         │
                    │  (_process_msg)  │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Gateway Channel  │ ← Config: agent, fallback, routing
                    │ Config           │
                    └────────┬────────┘
                             │
            ┌────────────────┼────────────────┐
            ▼                ▼                ▼
    ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
    │ Rate Limit   │ │ Sanitize     │ │ Injection    │
    │ Check        │ │ Input        │ │ Detection    │
    └──────┬───────┘ └──────┬───────┘ └──────┬───────┘
            └────────────────┼────────────────┘
                             ▼
                    ┌─────────────────┐
                    │ Gateway          │ ← Conversation lifecycle
                    │ Conversation     │   Slots, audit, metrics
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  AI Agent        │ ← Tools: escalate, save slot, close
                    │  (Odoo native)   │   Topics: knowledge base
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  LLM Provider    │
                    │  (OpenAI/Google/ │
                    │   Claude/Ollama) │
                    └─────────────────┘
```
