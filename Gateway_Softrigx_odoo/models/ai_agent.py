import logging

from odoo import api, fields, models
from odoo.addons.ai.models.ai_agent import TEMPERATURE_MAP
from odoo.addons.ai.utils.llm_providers import PROVIDERS, get_provider

from ..utils.llm_service import GatewayLLMApiService, register_gateway_providers

_logger = logging.getLogger(__name__)

# Register providers at import time so llm_model selection includes them
register_gateway_providers()


class AIAgent(models.Model):
    _inherit = 'ai.agent'

    gateway_config_ids = fields.One2many(
        'gateway.channel.config', 'ai_agent_id',
        string="Gateway Configurations",
    )
    whatsapp_enabled = fields.Boolean(
        string="Available for WhatsApp",
        help="Make this AI Agent available for WhatsApp gateway channels.",
    )
    max_concurrent_conversations = fields.Integer(
        string="Max Concurrent Conversations", default=0,
        help="Maximum number of concurrent conversations this agent can handle. 0 = unlimited.",
    )

    @api.model
    def _get_llm_model_selection(self):
        """Override to include gateway providers (Anthropic, Ollama)."""
        register_gateway_providers()
        return super()._get_llm_model_selection()

    def _get_provider(self):
        """Override to resolve gateway providers from extended PROVIDERS."""
        self.ensure_one()
        return get_provider(self.env, self.llm_model)

    def _generate_response(self, prompt, chat_history=None,
                           extra_system_context=""):
        """Override to use GatewayLLMApiService for extended providers."""
        self.ensure_one()
        provider_name = self._get_provider()
        if provider_name in ('anthropic', 'ollama'):
            _logger.debug("[AI Prompt via %s] %s", provider_name, prompt)
            system_messages = self._build_system_context(
                extra_system_context=extra_system_context)
            if rag_context := self._build_rag_context(prompt):
                system_messages.extend(rag_context)
            return GatewayLLMApiService(
                env=self.env, provider=provider_name,
            ).request_llm(
                self.llm_model,
                system_messages,
                [],
                inputs=(chat_history or []) + [
                    {'role': 'user', 'content': prompt}],
                tools=self.topic_ids.tool_ids._get_ai_tools(),
                temperature=TEMPERATURE_MAP[self.response_style],
            )
        return super()._generate_response(
            prompt, chat_history, extra_system_context)
