# -*- coding: utf-8 -*-
from odoo import models, fields, api


class MedicalIndication(models.Model):
    _name = 'medical.indication'
    _description = 'Indicación Médica'
    _order = 'date desc, id desc'

    episode_id = fields.Many2one(
        'medical.episode',
        string='Episodio',
        required=True,
        ondelete='cascade',
        index=True,
    )
    patient_id = fields.Many2one(
        related='episode_id.patient_id',
        store=True,
        string='Paciente',
    )
    indication_type = fields.Selection(
        selection=[
            ('medication', 'Medicación'),
            ('solution', 'Solución / Infusión'),
            ('diet', 'Dieta'),
            ('care', 'Cuidados'),
            ('activity', 'Actividad / Reposo'),
            ('monitoring', 'Monitoreo / Control'),
            ('study', 'Estudios'),
            ('other', 'Otro'),
        ],
        string='Tipo',
        default='medication',
        required=True,
    )
    description = fields.Text(
        string='Descripción',
        required=True,
    )
    date = fields.Datetime(
        string='Fecha/Hora',
        default=fields.Datetime.now,
        required=True,
    )
    valid_until = fields.Datetime(
        string='Vigente Hasta',
    )
    state = fields.Selection(
        selection=[
            ('active', 'Activa'),
            ('suspended', 'Suspendida'),
            ('completed', 'Cumplida'),
            ('cancelled', 'Anulada'),
        ],
        string='Estado',
        default='active',
    )
    author_id = fields.Many2one(
        'res.users',
        string='Autor',
        default=lambda self: self.env.user,
        required=True,
        readonly=True,
    )

    # ── Medicación detallada (visible cuando tipo = medication o solution) ──
    drug_name = fields.Char(
        string='Medicamento / Droga',
        help='Nombre genérico o comercial del medicamento',
    )
    dose = fields.Char(
        string='Dosis',
        help='Ej: 500mg, 1g, 10ml, 2 comprimidos',
    )
    route = fields.Selection([
        ('oral', 'Vía Oral'),
        ('iv', 'Endovenosa (EV)'),
        ('im', 'Intramuscular (IM)'),
        ('sc', 'Subcutánea (SC)'),
        ('sl', 'Sublingual'),
        ('topical', 'Tópica'),
        ('inhalation', 'Inhalatoria'),
        ('rectal', 'Rectal'),
        ('ophthalmic', 'Oftálmica'),
        ('otic', 'Ótica'),
        ('nasal', 'Nasal'),
        ('transdermal', 'Transdérmica'),
        ('other', 'Otra'),
    ], string='Vía de Administración')
    frequency = fields.Selection([
        ('stat', 'STAT (única vez)'),
        ('1h', 'Cada 1 hora'),
        ('2h', 'Cada 2 horas'),
        ('4h', 'Cada 4 horas'),
        ('6h', 'Cada 6 horas'),
        ('8h', 'Cada 8 horas'),
        ('12h', 'Cada 12 horas'),
        ('24h', 'Cada 24 horas'),
        ('prn', 'SOS / PRN (si necesita)'),
        ('other', 'Otra'),
    ], string='Frecuencia')
    frequency_other = fields.Char(
        string='Frecuencia (detalle)',
        help='Especificar si la frecuencia es "Otra"',
    )
    infusion_rate = fields.Char(
        string='Velocidad de Infusión',
        help='Ej: 21 gotas/min, 80 ml/h (solo para soluciones/infusiones)',
    )
    dilution = fields.Char(
        string='Dilución',
        help='Ej: en 100ml SF, en 250ml Dx5%',
    )

    # ── Dieta ──
    diet_type = fields.Selection([
        ('npo', 'Nada por Boca (NPO)'),
        ('liquid', 'Líquida'),
        ('soft', 'Blanda'),
        ('general', 'General'),
        ('diabetic', 'Diabética'),
        ('hyposodic', 'Hiposódica'),
        ('hyperproteic', 'Hiperproteica'),
        ('enteral', 'Enteral'),
        ('parenteral', 'Parenteral'),
        ('other', 'Otra'),
    ], string='Tipo de Dieta')

    # ── Suspensión ──
    suspended_date = fields.Datetime(
        string='Fecha de Suspensión',
    )
    suspended_by_id = fields.Many2one(
        'res.users',
        string='Suspendido por',
    )
    suspension_reason = fields.Text(
        string='Motivo de Suspensión',
    )

    # ── Prioridad ──
    priority = fields.Selection([
        ('normal', 'Normal'),
        ('urgent', 'Urgente'),
    ], string='Prioridad', default='normal')

    notes = fields.Text(string='Observaciones')

    def action_suspend(self):
        for rec in self:
            rec.write({
                'state': 'suspended',
                'suspended_date': fields.Datetime.now(),
                'suspended_by_id': self.env.user.id,
            })

    def action_complete(self):
        for rec in self:
            rec.write({'state': 'completed'})

    def action_cancel(self):
        for rec in self:
            rec.write({'state': 'cancelled'})

    def action_reactivate(self):
        for rec in self:
            rec.write({
                'state': 'active',
                'suspended_date': False,
                'suspended_by_id': False,
                'suspension_reason': False,
            })
