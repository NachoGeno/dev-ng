# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name': 'Gateway Softrigx - AI Messaging Gateway',
    'version': '19.0.6.0.0',
    'category': 'Productivity/WhatsApp',
    'summary': 'AI-powered messaging gateway for WhatsApp and LiveChat',
    'description': """
Gateway Softrigx — Módulo Gateway Inteligente de Mensajería
============================================================

Bridges Odoo 19 AI Agents with WhatsApp and LiveChat channels.

Features:
- AI Agent integration with WhatsApp channels
- Intelligent message routing (keyword, intent, regex)
- Conversation session management with slots/context
- Chatbot scripted fallback
- Analytics and audit logging
- Multi-channel support (WhatsApp, LiveChat, Web Widget)

Dependencies:
- whatsapp (Enterprise): WhatsApp messaging
- ai_app (Enterprise): AI agents, topics, RAG
- im_livechat: LiveChat + chatbot scripted
- ai_livechat (Enterprise): AI ↔ LiveChat bridge
    """,
    'author': 'Softrigx',
    'website': 'https://www.softrigx.com',
    'license': 'OEEL-1',
    'depends': [
        'whatsapp',
        'ai_app',
        'im_livechat',
        'ai_livechat',
    ],
    'data': [
        # Security
        'security/gateway_security.xml',
        'security/ir.model.access.csv',
        # Data (order matters: tools → topic → agent)
        'data/ir_sequence_data.xml',
        'data/ir_actions_server_data.xml',
        'data/ai_topic_data.xml',
        'data/ai_agent_data.xml',
        'data/ir_cron_data.xml',
        # Views
        'views/gateway_channel_config_views.xml',
        'views/gateway_routing_rule_views.xml',
        'views/gateway_conversation_views.xml',
        'views/whatsapp_account_views.xml',
        'views/ai_agent_views.xml',
        'views/gateway_analytics_views.xml',
        'views/gateway_menus.xml',
        'views/res_config_settings_views.xml',
    ],
    'assets': {},
    'post_init_hook': '_gateway_post_init_hook',
    'installable': True,
    'application': True,
    'auto_install': False,
}
