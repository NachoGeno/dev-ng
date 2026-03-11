from odoo import fields, models


class GatewayConversationSlot(models.Model):
    _name = 'gateway.conversation.slot'
    _description = 'Gateway Conversation Slot'
    _order = 'conversation_id, name'

    conversation_id = fields.Many2one(
        'gateway.conversation', string="Conversation",
        required=True, ondelete='cascade', index=True,
    )
    name = fields.Char(string="Slot Name", required=True)
    value = fields.Text(string="Value")
    slot_type = fields.Selection([
        ('text', 'Text'),
        ('date', 'Date'),
        ('email', 'Email'),
        ('phone', 'Phone'),
        ('number', 'Number'),
        ('selection', 'Selection'),
    ], string="Type", default='text', required=True)
    confirmed = fields.Boolean(string="Confirmed", default=False)
