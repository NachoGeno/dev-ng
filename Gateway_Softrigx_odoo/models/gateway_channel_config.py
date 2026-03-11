import logging

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)


class GatewayChannelConfig(models.Model):
    _name = 'gateway.channel.config'
    _description = 'Gateway Channel Configuration'
    _order = 'sequence, name'

    name = fields.Char(string="Name", required=True)
    active = fields.Boolean(default=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        'res.company', string="Company",
        default=lambda self: self.env.company, required=True,
    )

    # Channel type
    channel_type = fields.Selection([
        ('whatsapp', 'WhatsApp'),
        ('livechat', 'LiveChat'),
    ], string="Channel Type", required=True, default='whatsapp')

    # WhatsApp config
    wa_account_id = fields.Many2one(
        'whatsapp.account', string="WhatsApp Account",
        help="WhatsApp Business Account to use for this gateway channel.",
    )

    # LiveChat config
    livechat_channel_id = fields.Many2one(
        'im_livechat.channel', string="LiveChat Channel",
    )

    # AI config
    ai_agent_id = fields.Many2one(
        'ai.agent', string="AI Agent",
        help="AI Agent that will handle incoming messages on this channel.",
    )
    chatbot_script_id = fields.Many2one(
        'chatbot.script', string="Chatbot Script (Fallback)",
        help="Scripted chatbot to use as fallback when AI agent cannot handle.",
    )

    # Behavior
    welcome_message = fields.Text(
        string="Welcome Message",
        help="Message sent when a new conversation starts. Leave empty to skip.",
    )
    fallback_action = fields.Selection([
        ('transfer_human', 'Transfer to Human Operator'),
        ('send_message', 'Send Fallback Message'),
        ('close', 'Close Conversation'),
    ], string="Fallback Action", default='transfer_human',
        help="Action to take when AI agent cannot handle the conversation.",
    )
    fallback_message = fields.Text(
        string="Fallback Message",
        default="I'm sorry, I couldn't help with that. Let me connect you with a human operator.",
    )
    auto_close_hours = fields.Float(
        string="Auto-close After (hours)", default=24.0,
        help="Automatically close conversations after this many hours of inactivity. 0 = never.",
    )

    # Routing
    routing_rule_ids = fields.One2many(
        'gateway.routing.rule', 'config_id', string="Routing Rules",
    )

    # Stats
    conversation_count = fields.Integer(
        string="Conversations", compute='_compute_conversation_count',
    )
    active_conversation_count = fields.Integer(
        string="Active Conversations", compute='_compute_conversation_count',
    )

    @api.depends('channel_type')
    def _compute_conversation_count(self):
        counts = {}
        active_counts = {}
        if self.ids:
            data = self.env['gateway.conversation']._read_group(
                [('channel_config_id', 'in', self.ids)],
                ['channel_config_id'],
                ['__count'],
            )
            counts = {config.id: count for config, count in data}
            data_active = self.env['gateway.conversation']._read_group(
                [('channel_config_id', 'in', self.ids), ('state', '=', 'active')],
                ['channel_config_id'],
                ['__count'],
            )
            active_counts = {config.id: count for config, count in data_active}
        for rec in self:
            rec.conversation_count = counts.get(rec.id, 0)
            rec.active_conversation_count = active_counts.get(rec.id, 0)

    @api.constrains('channel_type', 'wa_account_id')
    def _check_whatsapp_account(self):
        for rec in self:
            if rec.channel_type == 'whatsapp' and not rec.wa_account_id:
                raise ValidationError(
                    _("A WhatsApp Account is required for WhatsApp channel type.")
                )

    @api.constrains('channel_type', 'livechat_channel_id')
    def _check_livechat_channel(self):
        for rec in self:
            if rec.channel_type == 'livechat' and not rec.livechat_channel_id:
                raise ValidationError(
                    _("A LiveChat Channel is required for LiveChat channel type.")
                )

    def _process_incoming_message(self, channel, message_data):
        """Process an incoming message through the gateway.

        This is the main entry point called from the whatsapp.account override.
        It finds or creates a conversation and triggers AI processing.

        :param channel: discuss.channel record
        :param message_data: dict with message payload from WhatsApp webhook
        """
        self.ensure_one()
        conversation = self._find_or_create_conversation(channel)
        if conversation:
            conversation._handle_incoming_message(message_data)

    def _find_or_create_conversation(self, channel):
        """Find an active conversation for this channel or create a new one."""
        self.ensure_one()
        Conversation = self.env['gateway.conversation'].sudo()

        # Search for active conversation on this discuss channel
        conversation = Conversation.search([
            ('discuss_channel_id', '=', channel.id),
            ('channel_config_id', '=', self.id),
            ('state', 'in', ['active', 'waiting_human']),
        ], limit=1, order='create_date desc')

        if not conversation:
            partner = channel.whatsapp_partner_id if hasattr(channel, 'whatsapp_partner_id') else False
            conversation = Conversation.create({
                'channel_config_id': self.id,
                'discuss_channel_id': channel.id,
                'partner_id': partner.id if partner else False,
                'ai_agent_id': self.ai_agent_id.id if self.ai_agent_id else False,
                'state': 'active',
            })
            _logger.info(
                "Gateway: Created conversation %s for channel %s (config: %s)",
                conversation.name, channel.id, self.name,
            )

            # Send welcome message if configured
            if self.welcome_message and channel:
                channel.with_context(gateway_no_ai=True).message_post(
                    body=self.welcome_message,
                    message_type='comment',
                    subtype_xmlid='mail.mt_comment',
                    author_id=self.ai_agent_id.partner_id.id if self.ai_agent_id and self.ai_agent_id.partner_id else self.env.ref('base.partner_root').id,
                )

        return conversation

    def action_view_conversations(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _("Conversations - %s", self.name),
            'res_model': 'gateway.conversation',
            'view_mode': 'list,form',
            'domain': [('channel_config_id', '=', self.id)],
            'context': {'default_channel_config_id': self.id},
        }
