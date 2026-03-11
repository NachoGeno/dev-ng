from odoo import api, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    gateway_anthropic_key = fields.Char(
        string="Anthropic API Key",
        config_parameter='gateway.anthropic_key',
        help="API key for Anthropic Claude models. Get one at https://console.anthropic.com/",
    )
    gateway_ollama_base_url = fields.Char(
        string="Ollama Base URL",
        config_parameter='gateway.ollama_base_url',
        default="http://localhost:11434",
        help="Base URL for Ollama server (e.g. http://localhost:11434).",
    )

    # Security settings
    gateway_rate_limit_rpm = fields.Integer(
        string="Rate Limit (msg/min)",
        config_parameter='gateway.rate_limit_rpm',
        default=30,
        help="Maximum messages per minute per partner/channel. 0 = no limit.",
    )
    gateway_prompt_injection_detection = fields.Boolean(
        string="Prompt Injection Detection",
        config_parameter='gateway.prompt_injection_detection',
        default=True,
        help="Block messages containing prompt-injection patterns.",
    )
    gateway_mask_pii_audit = fields.Boolean(
        string="Mask PII in Audit Logs",
        config_parameter='gateway.mask_pii_audit',
        default=True,
        help="Mask sensitive data (emails, phone numbers, card numbers) in audit log details.",
    )
    gateway_max_message_length = fields.Integer(
        string="Max Message Length",
        config_parameter='gateway.max_message_length',
        default=4096,
        help="Maximum character length for incoming messages. Longer messages are truncated.",
    )
