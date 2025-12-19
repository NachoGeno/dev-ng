from odoo import models, fields, api
from odoo.exceptions import ValidationError
import re


class MedicalPrestadora(models.Model):
    _name = 'medical.prestadora'
    _description = 'Obra Social / Prepaga'
    # _inherit = ['mail.thread', 'mail.activity.mixin']  # Temporarily disabled
    _order = 'name'

    # Identificación
    name = fields.Char(
        string='Nombre',
        required=True,
        tracking=True,
        help='Denominación completa de la obra social o prepaga'
    )
    rnos = fields.Char(
        string='RNOS',
        tracking=True,
        index=True,
        help='Registro Nacional de Obras Sociales'
    )
    code = fields.Char(
        string='Código Interno',
        tracking=True,
        index=True,
        help='Código interno del sistema'
    )
    sigla = fields.Char(
        string='Sigla',
        help='Sigla o abreviatura de la obra social'
    )
    active = fields.Boolean(
        string='Activo',
        default=True,
        tracking=True
    )
    
    # Tipo y clasificación
    tipo_cobertura = fields.Selection([
        ('obra_social', 'Obra Social'),
        ('prepaga', 'Prepaga'),
        ('mutual', 'Mutual'),
        ('plan_publico', 'Plan o Seguro Público'),
        ('otro', 'Otro')
    ], string='Tipo de Cobertura', tracking=True)
    
    tipo_agente = fields.Selection([
        ('1', 'Personal de Servicio Doméstico'),
        ('2', 'Empleados de Monotributistas'),
        ('3', 'Monotributistas'),
        ('4', 'Régimen de Adherentes'),
        ('5', 'Jubilados y Pensionados'),
        ('6', 'Otra Naturaleza'),
        ('7', 'Sindicales'),
        ('8', 'Estatales'),
        ('9', 'Por Convenio'),
        ('10', 'Personal de Dirección'),
        ('11', 'Administración Mixta'),
        ('12', 'Asociaciones (A.D.O.S.)'),
        ('13', 'Ley 21.476'),
        ('14', 'Empresas'),
        ('15', 'Federaciones'),
        ('16', 'Mutuales'),
        ('17', 'Universitarios'),
        ('18', 'Por Adhesión'),
        ('19', 'Ley 23.660, Art.1°, inc. i)')
    ], string='Tipo de Agente')
    
    # Ubicación
    provincia = fields.Char(
        string='Provincia',
        help='Provincia donde está registrada'
    )
    localidad = fields.Char(
        string='Localidad',
        help='Localidad o ciudad'
    )
    domicilio = fields.Char(
        string='Domicilio',
        help='Dirección completa'
    )
    cp = fields.Char(
        string='Código Postal',
        help='Código postal'
    )
    
    # Contacto
    phone = fields.Char(
        string='Teléfono Principal',
        help='Teléfono principal de contacto'
    )
    phone_2 = fields.Char(
        string='Teléfono Secundario',
        help='Teléfono secundario'
    )
    other_phones = fields.Text(
        string='Otros Teléfonos',
        help='Otros números de teléfono (uno por línea)'
    )
    email = fields.Char(
        string='Email Principal',
        help='Email principal de contacto'
    )
    other_emails = fields.Text(
        string='Otros Emails',
        help='Otros emails de contacto (uno por línea)'
    )
    website = fields.Char(
        string='Sitio Web',
        help='URL del sitio web oficial'
    )
    
    # Información adicional
    notes = fields.Text(
        string='Notas',
        help='Observaciones y notas adicionales'
    )
    data_source = fields.Char(
        string='Fuente de Datos',
        help='Origen de los datos (SISA, SSSalud, Manual)'
    )
    last_update = fields.Datetime(
        string='Última Actualización',
        help='Fecha de última actualización de datos'
    )
    
    # Campos computados
    display_name_complete = fields.Char(
        string='Nombre Completo',
        compute='_compute_display_name_complete',
        store=True
    )
    
    @api.depends('rnos', 'name', 'sigla')
    def _compute_display_name_complete(self):
        for record in self:
            parts = []
            if record.rnos:
                parts.append(f"[{record.rnos}]")
            if record.sigla:
                parts.append(record.sigla)
            parts.append(record.name or '')
            record.display_name_complete = ' '.join(parts)
    
    @api.constrains('rnos')
    def _check_rnos_format(self):
        """Validar formato de RNOS (solo números)"""
        for record in self:
            if record.rnos and not record.rnos.isdigit():
                raise ValidationError('El RNOS debe contener solo números.')
    
    @api.constrains('email')
    def _check_email_format(self):
        """Validar formato de email"""
        for record in self:
            if record.email:
                email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                if not re.match(email_pattern, record.email):
                    raise ValidationError('El formato del email no es válido.')
    
    def action_update_from_official_sources(self):
        """Acción para actualizar datos desde fuentes oficiales"""
        self.ensure_one()
        return {
            'name': 'Actualizar desde Fuentes Oficiales',
            'type': 'ir.actions.act_window',
            'res_model': 'prestadora.update.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_prestadora_id': self.id,
                'default_update_type': 'single',
            }
        }
    
    _sql_constraints = [
        ('rnos_unique', 'unique(rnos)', 'Ya existe una prestadora con este RNOS.'),
        ('code_unique', 'unique(code)', 'Ya existe una prestadora con este código interno.')
    ]
