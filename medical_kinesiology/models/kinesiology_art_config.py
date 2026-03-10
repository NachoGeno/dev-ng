from odoo import models, fields, api
from odoo.exceptions import ValidationError


class KinesiologyArtConfig(models.Model):
    _name = 'kinesiology.art.config'
    _description = 'Configuración de ART para Kinesiología'
    _order = 'prestadora_id'

    prestadora_id = fields.Many2one(
        'medical.prestadora', string='ART / Obra Social',
        required=True, ondelete='restrict',
    )
    unit_price = fields.Float(
        'Importe Unitario', digits=(12, 2), required=True,
        help='Importe unitario por sesión para esta ART',
    )
    service_code = fields.Char(
        'Código de Prestación',
        help='Código de prestación a usar en el Excel para esta ART',
    )
    active = fields.Boolean('Activo', default=True)
    notes = fields.Text('Observaciones')

    # ─── Columnas del Excel ─────────────────────────────────────────
    col_apellido_nombre = fields.Boolean('Apellido y Nombre', default=True)
    col_fecha_prestacion = fields.Boolean('Fecha Prestación', default=True)
    col_dni = fields.Boolean('DNI', default=True)
    col_siniestro = fields.Boolean('N° Siniestro', default=True)
    col_cod_prestacion = fields.Boolean('Cód. Prestación', default=True)
    col_nro_autorizacion = fields.Boolean('N° Autorización', default=True)
    col_primera_sesion = fields.Boolean('1ra Sesión', default=True)
    col_ultima_sesion = fields.Boolean('Última Sesión', default=True)
    col_cantidad = fields.Boolean('Cantidad', default=True)
    col_importe_unitario = fields.Boolean('Importe Unitario', default=True)
    col_total = fields.Boolean('Total', default=True)

    _sql_constraints = [
        ('prestadora_uniq', 'UNIQUE(prestadora_id)',
         'Ya existe una configuración para esta ART/Obra Social.'),
    ]

    @api.constrains('unit_price')
    def _check_unit_price(self):
        for rec in self:
            if rec.unit_price < 0:
                raise ValidationError('El importe unitario no puede ser negativo.')
