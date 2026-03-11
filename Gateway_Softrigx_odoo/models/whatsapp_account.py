import logging

from odoo import fields, models

_logger = logging.getLogger(__name__)


class WhatsappAccount(models.Model):
    _inherit = 'whatsapp.account'

    gateway_config_ids = fields.One2many(
        'gateway.channel.config', 'wa_account_id',
        string="Gateway Configurations",
    )
    gateway_enabled = fields.Boolean(
        string="Enable Gateway AI",
        help="When enabled, incoming WhatsApp messages will be processed by the Gateway AI engine.",
    )

    def _process_messages(self, value):
        """Override to intercept WhatsApp messages and route to Gateway AI.

        The native method posts the message into a discuss.channel.
        After that, we check if the gateway is enabled for this account
        and trigger AI processing on the matching conversation.
        """
        # Call original to ensure discuss.channel message posting works normally
        super()._process_messages(value)

        if not self.gateway_enabled:
            return

        # Normalize value structure (same logic as native)
        if 'messages' not in value and value.get('whatsapp_business_api_data', {}).get('messages'):
            value = value['whatsapp_business_api_data']

        for messages_data in value.get('messages', []):
            sender_mobile = messages_data.get('from', '')
            if not sender_mobile:
                continue

            try:
                # Find the discuss channel that was created/used by super()
                # Search by whatsapp_number + wa_account_id, same way native code works
                channel = self.env['discuss.channel'].sudo().search([
                    ('whatsapp_number', '=', sender_mobile),
                    ('wa_account_id', '=', self.id),
                    ('channel_type', '=', 'whatsapp'),
                ], limit=1, order='id desc')
                if not channel:
                    continue

                # Find the gateway config for this WA account
                config = self.gateway_config_ids.filtered('active')[:1]
                if not config:
                    continue

                # Link gateway config to channel if not set
                if not channel.gateway_config_id:
                    channel.gateway_config_id = config.id

                # Trigger gateway processing
                config._process_incoming_message(
                    channel=channel,
                    message_data=messages_data,
                )

            except Exception as e:
                _logger.error(
                    "Gateway: Error processing WA message from %s: %s",
                    sender_mobile, str(e), exc_info=True,
                )
