from odoo import fields, models


class GatewayConversationMetric(models.Model):
    _name = 'gateway.conversation.metric'
    _description = 'Gateway Conversation Metric'
    _order = 'timestamp desc'

    conversation_id = fields.Many2one(
        'gateway.conversation', string="Conversation",
        required=True, ondelete='cascade', index=True,
    )
    metric_type = fields.Selection([
        ('response_time', 'Response Time (seconds)'),
        ('tokens_used', 'Tokens Used'),
        ('satisfaction', 'Satisfaction Rating'),
        ('resolution', 'Resolution'),
        ('escalation', 'Escalation'),
    ], string="Metric Type", required=True, index=True)
    value = fields.Float(string="Value")
    timestamp = fields.Datetime(
        string="Timestamp", default=fields.Datetime.now, required=True,
    )
    details = fields.Json(string="Details")

    # Related fields for analytics grouping
    channel_config_id = fields.Many2one(
        related='conversation_id.channel_config_id', store=True,
        string="Channel Config",
    )
    channel_type = fields.Selection(
        related='conversation_id.channel_type', store=True,
    )
    ai_agent_id = fields.Many2one(
        related='conversation_id.ai_agent_id', store=True,
        string="AI Agent",
    )
    metric_date = fields.Date(
        string="Date", compute='_compute_metric_date', store=True,
    )

    def _compute_metric_date(self):
        for rec in self:
            rec.metric_date = rec.timestamp.date() if rec.timestamp else False
