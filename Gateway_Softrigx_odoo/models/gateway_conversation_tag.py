from odoo import fields, models


class GatewayConversationTag(models.Model):
    _name = 'gateway.conversation.tag'
    _description = 'Gateway Conversation Tag'
    _order = 'name'

    name = fields.Char(string="Name", required=True)
    color = fields.Integer(string="Color")
