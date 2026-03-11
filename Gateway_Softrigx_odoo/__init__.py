from . import models


def _gateway_post_init_hook(env):
    """Create default WhatsApp Gateway AI Agent after install."""
    existing = env.ref('Gateway_Softrigx_odoo.ai_agent_gateway_whatsapp', raise_if_not_found=False)
    if existing:
        return

    topic = env.ref('Gateway_Softrigx_odoo.ai_topic_gateway_whatsapp', raise_if_not_found=False)
    agent = env['ai.agent'].create({
        'name': 'WhatsApp Gateway Agent',
        'subtitle': 'Handles WhatsApp conversations through the Softrigx Gateway.',
        'system_prompt': """You are a professional virtual assistant handling customer conversations via WhatsApp.

Your role:
- Assist customers who contact via WhatsApp in a friendly, professional and efficient manner.
- Respond in the same language the customer uses.
- Keep messages short and conversational — this is WhatsApp, not email.

Guidelines:
- Greet the customer warmly if it is the start of the conversation.
- Ask clarifying questions when needed, but be concise.
- If you have customer information from the context, use it naturally.
- Collect information one piece at a time when needed.
- Always confirm important data before saving it.

You CAN: Answer questions, collect customer info (name, email, phone), escalate to a human, close the conversation.
You CANNOT: Make promises about pricing or timelines, access accounts directly, share internal details.

Escalation: If the customer asks for a human, escalate immediately. If you fail after 2 attempts, offer human help.""",
        'response_style': 'balanced',
        'llm_model': 'gpt-4o',
        'whatsapp_enabled': True,
        'topic_ids': [(4, topic.id)] if topic else [],
    })
    env['ir.model.data'].create({
        'name': 'ai_agent_gateway_whatsapp',
        'module': 'Gateway_Softrigx_odoo',
        'model': 'ai.agent',
        'res_id': agent.id,
        'noupdate': True,
    })
