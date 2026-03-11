import logging
import json

from odoo import api, fields, models, _

from odoo.addons.Gateway_Softrigx_odoo.utils.security import (
    check_rate_limit,
    detect_prompt_injection,
    mask_sensitive_data,
    sanitize_input,
)

_logger = logging.getLogger(__name__)


class GatewayConversation(models.Model):
    _name = 'gateway.conversation'
    _description = 'Gateway Conversation'
    _order = 'last_message_at desc, id desc'
    _inherit = ['mail.thread']

    name = fields.Char(
        string="Reference", readonly=True, copy=False,
        default=lambda self: _('New'),
    )
    channel_config_id = fields.Many2one(
        'gateway.channel.config', string="Channel Config",
        required=True, ondelete='restrict', index=True,
    )
    discuss_channel_id = fields.Many2one(
        'discuss.channel', string="Discuss Channel",
        ondelete='set null', index=True,
    )
    partner_id = fields.Many2one(
        'res.partner', string="Contact",
        index=True, tracking=True,
    )
    ai_agent_id = fields.Many2one(
        'ai.agent', string="AI Agent",
        tracking=True,
    )

    # State
    state = fields.Selection([
        ('active', 'Active'),
        ('waiting_human', 'Waiting for Human'),
        ('escalated', 'Escalated'),
        ('closed', 'Closed'),
    ], string="Status", default='active', required=True,
        tracking=True, index=True,
    )

    # Context
    context_data = fields.Json(
        string="Context Data",
        help="JSON data storing conversation state, extracted entities, etc.",
        default=dict,
    )

    # Timing
    started_at = fields.Datetime(
        string="Started At", default=fields.Datetime.now, readonly=True,
    )
    ended_at = fields.Datetime(string="Ended At", readonly=True)
    last_message_at = fields.Datetime(
        string="Last Message At", default=fields.Datetime.now,
    )

    # Counters
    message_count = fields.Integer(string="Total Messages", default=0)
    ai_message_count = fields.Integer(string="AI Messages", default=0)
    human_message_count = fields.Integer(string="Human Messages", default=0)

    # Escalation
    escalation_reason = fields.Text(string="Escalation Reason")

    # Satisfaction
    satisfaction_rating = fields.Selection([
        ('1', '1 - Very Bad'),
        ('2', '2 - Bad'),
        ('3', '3 - Neutral'),
        ('4', '4 - Good'),
        ('5', '5 - Excellent'),
    ], string="Satisfaction")

    # Tags
    tag_ids = fields.Many2many(
        'gateway.conversation.tag', string="Tags",
    )

    # Related
    channel_type = fields.Selection(
        related='channel_config_id.channel_type', store=True,
    )
    company_id = fields.Many2one(
        related='channel_config_id.company_id', store=True,
    )

    # Analytics computed fields
    duration_minutes = fields.Float(
        string="Duration (min)", compute='_compute_duration',
        store=True, help="Conversation duration in minutes.",
    )
    is_escalated = fields.Boolean(
        string="Was Escalated", compute='_compute_analytics_flags',
        store=True,
    )
    is_resolved_by_ai = fields.Boolean(
        string="Resolved by AI", compute='_compute_analytics_flags',
        store=True, help="Closed without human escalation.",
    )
    started_date = fields.Date(
        string="Date", compute='_compute_started_date',
        store=True, help="Date the conversation started (for grouping).",
    )

    # Slots
    slot_ids = fields.One2many(
        'gateway.conversation.slot', 'conversation_id', string="Slots",
    )

    # Metrics & Audit
    metric_ids = fields.One2many(
        'gateway.conversation.metric', 'conversation_id', string="Metrics",
    )
    audit_log_ids = fields.One2many(
        'gateway.audit.log', 'conversation_id', string="Audit Logs",
    )

    @api.depends('started_at', 'ended_at', 'last_message_at')
    def _compute_duration(self):
        for rec in self:
            if rec.started_at:
                end = rec.ended_at or rec.last_message_at or fields.Datetime.now()
                delta = end - rec.started_at
                rec.duration_minutes = round(delta.total_seconds() / 60.0, 1)
            else:
                rec.duration_minutes = 0.0

    @api.depends('state', 'escalation_reason')
    def _compute_analytics_flags(self):
        for rec in self:
            rec.is_escalated = rec.state == 'escalated' or bool(rec.escalation_reason)
            rec.is_resolved_by_ai = (
                rec.state == 'closed' and not rec.escalation_reason
                and rec.ai_message_count > 0
            )

    @api.depends('started_at')
    def _compute_started_date(self):
        for rec in self:
            rec.started_date = rec.started_at.date() if rec.started_at else False

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'gateway.conversation'
                ) or _('New')
        return super().create(vals_list)

    def action_close(self):
        """Close this conversation."""
        for rec in self:
            rec._log_audit('state_change', 'Conversation closed')
        self.write({
            'state': 'closed',
            'ended_at': fields.Datetime.now(),
        })

    def action_escalate(self, reason=None):
        """Escalate this conversation to a human operator."""
        reason_text = reason or _("Escalated by AI agent")
        for rec in self:
            rec._log_audit('escalation', reason_text)
        self.write({
            'state': 'escalated',
            'escalation_reason': reason_text,
        })

    def action_reopen(self):
        """Reopen a closed conversation."""
        self.write({
            'state': 'active',
            'ended_at': False,
        })

    def _handle_incoming_message(self, message_data):
        """Handle an incoming message in the context of this conversation.

        This is the core method that processes a message through the gateway:
        1. Security checks (rate limit, sanitize, prompt-injection)
        2. Update conversation stats
        3. Apply routing rules to determine the AI agent
        4. Trigger AI agent response generation

        :param dict message_data: Raw message data from the webhook
        """
        self.ensure_one()

        if self.state == 'closed':
            self.action_reopen()

        # Extract text from message
        message_text = self._extract_message_text(message_data)
        if not message_text:
            return

        # --- Security: rate limiting ---
        rate_key = f'partner:{self.partner_id.id}' if self.partner_id else f'channel:{self.discuss_channel_id.id}'
        max_rpm = int(self.env['ir.config_parameter'].sudo().get_param(
            'gateway.rate_limit_rpm', '30',
        ))
        if check_rate_limit(rate_key, max_requests=max_rpm, window_seconds=60):
            _logger.warning(
                "Gateway: Rate limit exceeded for %s on conversation %s",
                rate_key, self.name,
            )
            self._log_audit('error', f'Rate limit exceeded ({rate_key})')
            return

        # --- Security: sanitize input ---
        message_text = sanitize_input(message_text)
        if not message_text:
            return

        # --- Security: prompt-injection detection ---
        if self.env['ir.config_parameter'].sudo().get_param(
            'gateway.prompt_injection_detection', 'True',
        ).lower() in ('true', '1', 'yes'):
            is_suspicious, pattern_info = detect_prompt_injection(message_text)
            if is_suspicious:
                _logger.warning(
                    "Gateway: Prompt injection detected in conversation %s: %s",
                    self.name, pattern_info,
                )
                self._log_audit('error', f'Prompt injection blocked: {pattern_info}')
                return

        # Audit log (PII masking applied centrally in _log_audit)
        self._log_audit('message_in', message_text[:200])

        # Update stats
        self.write({
            'last_message_at': fields.Datetime.now(),
            'message_count': self.message_count + 1,
        })

        # Apply routing rules if no agent assigned yet, or if rules can override
        if not self.ai_agent_id:
            self._apply_routing_rules(message_text)

        # If we have an AI agent and state is active, generate response
        if self.ai_agent_id and self.state == 'active':
            self._generate_ai_response(message_text)
        elif self.state == 'active' and not self.ai_agent_id:
            _logger.warning(
                "Gateway: No AI agent configured for conversation %s",
                self.name,
            )

    def _extract_message_text(self, message_data):
        """Extract plain text from various message types.

        :param dict message_data: Raw WhatsApp message data
        :returns: Extracted text or empty string
        :rtype: str
        """
        msg_type = message_data.get('type', 'text')
        if msg_type == 'text':
            return message_data.get('text', {}).get('body', '')
        elif msg_type == 'button':
            return message_data.get('button', {}).get('text', '')
        elif msg_type == 'interactive':
            interactive = message_data.get('interactive', {})
            if interactive.get('type') == 'button_reply':
                return interactive.get('button_reply', {}).get('title', '')
            elif interactive.get('type') == 'list_reply':
                return interactive.get('list_reply', {}).get('title', '')
        return ''

    def _apply_routing_rules(self, message_text):
        """Apply routing rules to determine which AI agent should handle.

        :param str message_text: The incoming message text
        """
        self.ensure_one()
        config = self.channel_config_id

        # Check routing rules in sequence order
        for rule in config.routing_rule_ids.filtered('active'):
            if rule._match_message(message_text):
                if rule.target_action == 'ai_agent' and rule.target_agent_id:
                    self.ai_agent_id = rule.target_agent_id
                    _logger.info(
                        "Gateway: Rule '%s' matched → agent '%s' for %s",
                        rule.name, rule.target_agent_id.name, self.name,
                    )
                    return
                elif rule.target_action == 'transfer_human':
                    self.action_escalate(_("Routing rule: %s", rule.name))
                    return

        # Fallback to config's default AI agent
        if config.ai_agent_id:
            self.ai_agent_id = config.ai_agent_id

    def _generate_ai_response(self, message_text):
        """Generate an AI response for the given message.

        Uses the native ai.agent._generate_response() method, injecting
        gateway-specific context (slots, conversation state).
        Follows the same pattern as ai.agent._generate_response_for_channel().

        :param str message_text: The user's message text
        """
        self.ensure_one()
        agent = self.ai_agent_id
        channel = self.discuss_channel_id

        if not agent or not channel:
            return

        try:
            # Build extra context from gateway slots and conversation state
            extra_context = self._build_gateway_context()

            # Retrieve chat history from the discuss channel (same as native)
            chat_history = agent._retrieve_chat_history(channel)

            # Generate response using native AI engine with channel context
            # This enables tool calling (escalate, save slot, close) via topics
            responses = agent.with_context(
                discuss_channel=channel,
                active_channel_id=channel.id,
            )._generate_response(
                prompt=message_text,
                chat_history=chat_history,
                extra_system_context=extra_context,
            )

            # Post each response message to the channel (same pattern as native)
            for message in responses or []:
                agent._post_ai_response(channel, message)
                self.ai_message_count += 1
                self._log_audit('ai_response', str(message)[:200])

            if responses:
                _logger.info(
                    "Gateway: %d AI response(s) posted to conversation %s (agent: %s)",
                    len(responses), self.name, agent.name,
                )

        except Exception as e:
            _logger.error(
                "Gateway: AI response generation failed for %s: %s",
                self.name, str(e), exc_info=True,
            )
            # Execute fallback action
            self._execute_fallback(str(e))

    def _build_gateway_context(self):
        """Build extra system context from gateway conversation data.

        Includes active slots, conversation metadata, and channel info.

        :returns: Extra context string to inject into AI system prompt
        :rtype: str
        """
        self.ensure_one()
        parts = []

        parts.append("<gateway_context>")
        parts.append(f'  <conversation ref="{self.name}" state="{self.state}" '
                     f'channel_type="{self.channel_type}" '
                     f'messages="{self.message_count}"/>')

        if self.partner_id:
            partner = self.partner_id
            parts.append(f'  <customer name="{partner.name or ""}" '
                         f'phone="{partner.phone or ""}" '
                         f'email="{partner.email or ""}"/>')

        # Active slots
        active_slots = self.slot_ids.filtered(lambda s: s.value)
        if active_slots:
            parts.append('  <collected_data>')
            for slot in active_slots:
                confirmed = ' confirmed="true"' if slot.confirmed else ''
                parts.append(f'    <slot name="{slot.name}" '
                             f'type="{slot.slot_type}" '
                             f'value="{slot.value}"{confirmed}/>')
            parts.append('  </collected_data>')

        # Custom context data
        if self.context_data:
            ctx = json.dumps(self.context_data, ensure_ascii=False)
            parts.append(f'  <custom_context>{ctx}</custom_context>')

        parts.append("</gateway_context>")
        return "\n".join(parts)

    def _execute_fallback(self, error_msg=None):
        """Execute the fallback action when AI fails.

        :param str error_msg: Optional error message for logging
        """
        self.ensure_one()
        config = self.channel_config_id
        channel = self.discuss_channel_id

        if not channel:
            return

        if config.fallback_action == 'transfer_human':
            self.action_escalate(
                _("AI processing failed: %s", error_msg or "Unknown error")
            )
        elif config.fallback_action == 'send_message' and config.fallback_message:
            channel.with_context(gateway_no_ai=True).message_post(
                body=config.fallback_message,
                message_type='comment',
                subtype_xmlid='mail.mt_comment',
                author_id=self.env.ref('base.partner_root').id,
            )
        elif config.fallback_action == 'close':
            self.action_close()

    @api.model
    def _cron_auto_close_inactive(self):
        """Cron: auto-close conversations inactive beyond configured hours."""
        configs = self.env['gateway.channel.config'].search([
            ('auto_close_hours', '>', 0),
            ('active', '=', True),
        ])
        for config in configs:
            cutoff = fields.Datetime.subtract(
                fields.Datetime.now(), hours=int(config.auto_close_hours)
            )
            stale = self.search([
                ('channel_config_id', '=', config.id),
                ('state', 'in', ('active', 'waiting_human')),
                ('last_message_at', '<', cutoff),
            ])
            if stale:
                _logger.info(
                    "Gateway cron: auto-closing %d inactive conversations for %s",
                    len(stale), config.name,
                )
                for conv in stale:
                    conv._log_audit('state_change', 'Auto-closed due to inactivity')
                    conv.action_close()

    def _log_audit(self, action, details=''):
        """Create an audit log entry for this conversation.

        Applies PII masking if enabled in settings.

        :param str action: Action type (message_in, message_out, ai_response, etc.)
        :param str details: Additional details
        """
        self.ensure_one()
        if details and self.env['ir.config_parameter'].sudo().get_param(
            'gateway.mask_pii_audit', 'True',
        ).lower() in ('true', '1', 'yes'):
            details = mask_sensitive_data(details)
        self.env['gateway.audit.log'].sudo().create({
            'conversation_id': self.id,
            'action': action,
            'details': details,
            'user_id': self.env.uid,
        })

    def _set_slot(self, slot_name, value, slot_type='text', confirmed=False):
        """Set or update a conversation slot value.

        :param str slot_name: Name of the slot
        :param str value: Value to set
        :param str slot_type: Type of the slot (text, date, email, phone, etc.)
        :param bool confirmed: Whether the value has been confirmed by the user
        """
        self.ensure_one()
        existing = self.slot_ids.filtered(lambda s: s.name == slot_name)
        if existing:
            existing.write({'value': value, 'confirmed': confirmed})
        else:
            self.env['gateway.conversation.slot'].create({
                'conversation_id': self.id,
                'name': slot_name,
                'value': value,
                'slot_type': slot_type,
                'confirmed': confirmed,
            })
