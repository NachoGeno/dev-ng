import logging

from odoo import fields, models
from odoo.tools import html2plaintext

from odoo.addons.Gateway_Softrigx_odoo.utils.security import (
    check_rate_limit,
    detect_prompt_injection,
    mask_sensitive_data,
    sanitize_input,
)

_logger = logging.getLogger(__name__)


class DiscussChannel(models.Model):
    _inherit = 'discuss.channel'

    gateway_conversation_id = fields.Many2one(
        'gateway.conversation', string="Gateway Conversation",
        index=True,
    )
    gateway_config_id = fields.Many2one(
        'gateway.channel.config', string="Gateway Config",
        index=True,
    )

    def _message_post_after_hook(self, message, msg_vals):
        """Hook into livechat message flow for gateway tracking.

        When a visitor posts a message on a livechat channel that is linked
        to a gateway config, we create/update the gateway.conversation for
        unified tracking, audit, and analytics.
        """
        result = super()._message_post_after_hook(message, msg_vals)

        if (
            self.channel_type == 'livechat'
            and not self.env.context.get('gateway_no_ai')
            and msg_vals.get('message_type') == 'comment'
        ):
            self._gateway_process_livechat_message(message, msg_vals)

        return result

    def _gateway_process_livechat_message(self, message, msg_vals):
        """Process a livechat message through the gateway pipeline.

        Finds the matching gateway.channel.config for this livechat channel,
        creates/updates the gateway.conversation, and logs the audit entry.
        The actual AI response is handled by the native ai_livechat flow.

        :param message: mail.message record just posted
        :param msg_vals: dict of message values
        """
        self.ensure_one()

        # Find gateway config for this livechat channel
        config = self.gateway_config_id
        if not config:
            livechat_channel = self.livechat_channel_id
            if not livechat_channel:
                return
            config = self.env['gateway.channel.config'].sudo().search([
                ('channel_type', '=', 'livechat'),
                ('livechat_channel_id', '=', livechat_channel.id),
                ('active', '=', True),
            ], limit=1)
            if config:
                self.sudo().gateway_config_id = config
            else:
                return

        # Determine if this message is from the visitor (not from the bot/agent)
        bot_partner = self.env.ref('base.partner_root', raise_if_not_found=False)
        ai_agent = self.sudo().ai_agent_id
        agent_partner = ai_agent.partner_id if ai_agent else False

        author_id = msg_vals.get('author_id')
        if author_id and (
            author_id == (bot_partner and bot_partner.id)
            or author_id == (agent_partner and agent_partner.id)
        ):
            return  # Skip bot/agent messages

        # Find or create gateway conversation
        conversation = self._gateway_find_or_create_livechat_conversation(config)
        if not conversation:
            return

        # Extract text
        body = msg_vals.get('body', '')
        text = html2plaintext(body).strip() if body else ''
        if not text:
            return

        # --- Security: rate limiting ---
        partner = conversation.partner_id
        rate_key = f'partner:{partner.id}' if partner else f'lc_channel:{self.id}'
        max_rpm = int(self.env['ir.config_parameter'].sudo().get_param(
            'gateway.rate_limit_rpm', '30',
        ))
        if check_rate_limit(rate_key, max_requests=max_rpm, window_seconds=60):
            _logger.warning(
                "Gateway: Rate limit exceeded for %s on livechat channel %s",
                rate_key, self.id,
            )
            conversation._log_audit('error', f'Rate limit exceeded ({rate_key})')
            return

        # --- Security: sanitize ---
        text = sanitize_input(text)
        if not text:
            return

        # --- Security: prompt-injection detection ---
        if self.env['ir.config_parameter'].sudo().get_param(
            'gateway.prompt_injection_detection', 'True',
        ).lower() in ('true', '1', 'yes'):
            is_suspicious, pattern_info = detect_prompt_injection(text)
            if is_suspicious:
                _logger.warning(
                    "Gateway: Prompt injection detected in livechat channel %s: %s",
                    self.id, pattern_info,
                )
                conversation._log_audit('error', f'Prompt injection blocked: {pattern_info}')
                return

        conversation._log_audit('message_in', text[:200])
        conversation.sudo().write({
            'last_message_at': fields.Datetime.now(),
            'message_count': conversation.message_count + 1,
        })

    def _gateway_find_or_create_livechat_conversation(self, config):
        """Find or create a gateway.conversation for this livechat channel.

        :param config: gateway.channel.config record
        :returns: gateway.conversation record
        """
        self.ensure_one()
        Conversation = self.env['gateway.conversation'].sudo()

        # Check if we already have a linked conversation
        if self.gateway_conversation_id and self.gateway_conversation_id.state in ('active', 'waiting_human'):
            return self.gateway_conversation_id

        # Search for existing active conversation
        conversation = Conversation.search([
            ('discuss_channel_id', '=', self.id),
            ('channel_config_id', '=', config.id),
            ('state', 'in', ['active', 'waiting_human']),
        ], limit=1, order='create_date desc')

        if not conversation:
            # Detect visitor partner
            partner = False
            for member in self.sudo().channel_member_ids:
                if getattr(member, 'livechat_member_type', '') == 'visitor' and member.partner_id:
                    partner = member.partner_id
                    break

            ai_agent = self.sudo().ai_agent_id or config.ai_agent_id
            conversation = Conversation.create({
                'channel_config_id': config.id,
                'discuss_channel_id': self.id,
                'partner_id': partner.id if partner else False,
                'ai_agent_id': ai_agent.id if ai_agent else False,
                'state': 'active',
            })
            self.sudo().gateway_conversation_id = conversation
            _logger.info(
                "Gateway: Created livechat conversation %s for channel %s (config: %s)",
                conversation.name, self.id, config.name,
            )

        return conversation
