import logging
import re

from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


class GatewayRoutingRule(models.Model):
    _name = 'gateway.routing.rule'
    _description = 'Gateway Routing Rule'
    _order = 'sequence, id'

    name = fields.Char(string="Name", required=True)
    config_id = fields.Many2one(
        'gateway.channel.config', string="Channel Config",
        required=True, ondelete='cascade', index=True,
    )
    active = fields.Boolean(default=True)
    sequence = fields.Integer(default=10)

    # Condition
    condition_type = fields.Selection([
        ('always', 'Always Match'),
        ('keyword', 'Keyword Match'),
        ('regex', 'Regex Match'),
    ], string="Condition Type", required=True, default='always')
    condition_value = fields.Char(
        string="Condition Value",
        help="Keyword(s) or regex pattern to match against incoming messages.",
    )

    # Target action
    target_action = fields.Selection([
        ('ai_agent', 'Route to AI Agent'),
        ('chatbot_script', 'Route to Chatbot Script'),
        ('transfer_human', 'Transfer to Human'),
    ], string="Action", required=True, default='ai_agent')

    target_agent_id = fields.Many2one(
        'ai.agent', string="AI Agent",
        help="AI Agent to route to when this rule matches.",
    )
    target_chatbot_id = fields.Many2one(
        'chatbot.script', string="Chatbot Script",
        help="Chatbot script to execute when this rule matches.",
    )

    def _match_message(self, message_text):
        """Check if this rule matches the given message text.

        :param str message_text: The incoming message text
        :returns: True if the rule matches
        :rtype: bool
        """
        self.ensure_one()
        if not message_text:
            return self.condition_type == 'always'

        if self.condition_type == 'always':
            return True

        if self.condition_type == 'keyword':
            if not self.condition_value:
                return False
            keywords = [kw.strip().lower() for kw in self.condition_value.split(',')]
            msg_lower = message_text.lower()
            return any(kw in msg_lower for kw in keywords if kw)

        if self.condition_type == 'regex':
            if not self.condition_value:
                return False
            try:
                return bool(re.search(self.condition_value, message_text, re.IGNORECASE))
            except re.error:
                _logger.warning(
                    "Gateway: Invalid regex pattern in routing rule %s: %s",
                    self.name, self.condition_value,
                )
                return False

        return False
