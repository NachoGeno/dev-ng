from odoo import fields, models


class GatewayAuditLog(models.Model):
    _name = 'gateway.audit.log'
    _description = 'Gateway Audit Log'
    _order = 'timestamp desc'

    conversation_id = fields.Many2one(
        'gateway.conversation', string="Conversation",
        required=True, ondelete='cascade', index=True,
    )
    action = fields.Selection([
        ('message_in', 'Message Received'),
        ('message_out', 'Message Sent'),
        ('ai_response', 'AI Response Generated'),
        ('escalation', 'Escalated to Human'),
        ('slot_fill', 'Slot Filled'),
        ('routing', 'Routing Applied'),
        ('error', 'Error'),
        ('state_change', 'State Changed'),
    ], string="Action", required=True, index=True)
    timestamp = fields.Datetime(
        string="Timestamp", default=fields.Datetime.now, required=True,
    )
    details = fields.Text(string="Details")
    user_id = fields.Many2one('res.users', string="User")

    # Related fields for analytics grouping
    channel_config_id = fields.Many2one(
        related='conversation_id.channel_config_id', store=True,
        string="Channel Config",
    )
    channel_type = fields.Selection(
        related='conversation_id.channel_type', store=True,
    )
    partner_id = fields.Many2one(
        related='conversation_id.partner_id', store=True,
        string="Contact",
    )
    ai_agent_id = fields.Many2one(
        related='conversation_id.ai_agent_id', store=True,
        string="AI Agent",
    )
    log_date = fields.Date(
        string="Date", compute='_compute_log_date', store=True,
    )

    def _compute_log_date(self):
        for rec in self:
            rec.log_date = rec.timestamp.date() if rec.timestamp else False
