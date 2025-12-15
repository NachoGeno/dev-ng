# -*- coding: utf-8 -*-
from odoo import models, api

class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # Aquí se puede agregar lógica específica de administrativos en el futuro
    # Por ahora, solo hereda la funcionalidad base
