from odoo import models, fields, api
from odoo.exceptions import UserError


class KinesiologyCashboxLine(models.Model):
    _name = 'kinesiology.cashbox.line'
    _description = 'Movimiento de Caja de Plus'
    _order = 'date desc, id desc'

    name = fields.Char(
        'Referencia', required=True, copy=False, readonly=True,
        default='Nuevo',
    )
    date = fields.Date(
        'Fecha', required=True, default=fields.Date.context_today,
        index=True,
    )
    move_type = fields.Selection([
        ('income', 'Ingreso'),
        ('expense', 'Egreso'),
    ], string='Tipo', required=True, default='income')

    origin = fields.Selection([
        ('differential', 'Diferencial Paciente'),
        ('extraordinary', 'Extraordinario'),
    ], string='Origen', required=True, default='differential')

    amount = fields.Float('Monto', required=True)

    patient_id = fields.Many2one(
        'res.partner', string='Paciente',
        domain=[('is_patient', '=', True)],
    )
    appointment_id = fields.Many2one(
        'kinesiology.appointment', string='Turno',
        help='Turno/sesión asociado al cobro del plus',
    )
    order_id = fields.Many2one(
        'kinesiology.order', string='Orden Médica',
        related='appointment_id.order_id', store=True, readonly=True,
    )
    therapist_id = fields.Many2one(
        'res.partner', string='Kinesiólogo',
        related='appointment_id.therapist_id', store=True, readonly=True,
    )

    concept = fields.Char('Concepto')
    notes = fields.Text('Observaciones')

    user_id = fields.Many2one(
        'res.users', string='Registrado por',
        default=lambda self: self.env.user, readonly=True,
    )

    closing_id = fields.Many2one(
        'kinesiology.cashbox.closing', string='Cierre',
        readonly=True, index=True,
        help='Cierre de caja al que pertenece este movimiento',
    )

    signed_amount = fields.Float(
        'Monto con Signo', compute='_compute_signed_amount', store=True,
    )

    # ─── Computed ─────────────────────────────────────────────────

    @api.depends('amount', 'move_type')
    def _compute_signed_amount(self):
        for rec in self:
            if rec.move_type == 'expense':
                rec.signed_amount = -abs(rec.amount)
            else:
                rec.signed_amount = abs(rec.amount)

    # ─── CRUD ─────────────────────────────────────────────────────

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'kinesiology.cashbox.line') or 'Nuevo'
        return super().create(vals_list)

    # ─── Constrains ───────────────────────────────────────────────

    @api.constrains('amount')
    def _check_amount(self):
        for rec in self:
            if rec.amount <= 0:
                raise UserError('El monto debe ser mayor a 0.')

    @api.constrains('closing_id')
    def _check_not_closed(self):
        for rec in self:
            if rec.closing_id and rec.closing_id.id != rec._origin.closing_id.id:
                raise UserError('No se puede modificar un movimiento que ya fue cerrado.')


class KinesiologyCashboxClosing(models.Model):
    _name = 'kinesiology.cashbox.closing'
    _description = 'Cierre de Caja de Plus'
    _order = 'date_closing desc, id desc'

    name = fields.Char(
        'Referencia', required=True, copy=False, readonly=True,
        default='Nuevo',
    )
    date_closing = fields.Datetime(
        'Fecha de Cierre', required=True,
        default=fields.Datetime.now, readonly=True,
    )
    user_id = fields.Many2one(
        'res.users', string='Cerrado por',
        default=lambda self: self.env.user, readonly=True,
    )

    state = fields.Selection([
        ('draft', 'Borrador'),
        ('closed', 'Cerrado'),
    ], string='Estado', default='draft', readonly=True)

    # ─── Montos ───────────────────────────────────────────────────
    previous_balance = fields.Float(
        'Saldo Anterior', readonly=True,
        help='Saldo al momento del cierre anterior',
    )
    total_income = fields.Float(
        'Total Ingresos', compute='_compute_totals', store=True,
    )
    total_expense = fields.Float(
        'Total Egresos', compute='_compute_totals', store=True,
    )
    balance = fields.Float(
        'Saldo Final', compute='_compute_totals', store=True,
    )
    move_count = fields.Integer(
        'Movimientos', compute='_compute_totals', store=True,
    )

    line_ids = fields.One2many(
        'kinesiology.cashbox.line', 'closing_id',
        string='Movimientos',
    )

    # ─── Preview (borrador) ──────────────────────────────────────
    pending_line_ids = fields.Many2many(
        'kinesiology.cashbox.line', string='Movimientos Pendientes',
        compute='_compute_pending_preview',
    )
    pending_count = fields.Integer(
        'Cant. Pendientes', compute='_compute_pending_preview',
    )
    pending_income = fields.Float(
        'Ingresos Pendientes', compute='_compute_pending_preview',
    )
    pending_expense = fields.Float(
        'Egresos Pendientes', compute='_compute_pending_preview',
    )
    pending_balance = fields.Float(
        'Saldo Estimado', compute='_compute_pending_preview',
    )
    preview_previous_balance = fields.Float(
        'Saldo Anterior', compute='_compute_pending_preview',
    )

    notes = fields.Text('Observaciones')

    # ─── Computed ─────────────────────────────────────────────────

    def _compute_pending_preview(self):
        for rec in self:
            if rec.state == 'draft':
                open_lines = self.env['kinesiology.cashbox.line'].search([
                    ('closing_id', '=', False),
                ])
                last_closing = self.search([
                    ('state', '=', 'closed'),
                    ('id', '!=', rec.id or 0),
                ], order='date_closing desc', limit=1)
                prev = last_closing.balance if last_closing else 0.0
                income = sum(open_lines.filtered(lambda l: l.move_type == 'income').mapped('amount'))
                expense = sum(open_lines.filtered(lambda l: l.move_type == 'expense').mapped('amount'))
                rec.pending_line_ids = open_lines
                rec.pending_count = len(open_lines)
                rec.pending_income = income
                rec.pending_expense = expense
                rec.preview_previous_balance = prev
                rec.pending_balance = prev + income - expense
            else:
                rec.pending_line_ids = self.env['kinesiology.cashbox.line']
                rec.pending_count = 0
                rec.pending_income = 0
                rec.pending_expense = 0
                rec.preview_previous_balance = 0
                rec.pending_balance = 0

    @api.depends('line_ids.signed_amount', 'line_ids.move_type', 'previous_balance')
    def _compute_totals(self):
        for rec in self:
            income = sum(rec.line_ids.filtered(
                lambda l: l.move_type == 'income'
            ).mapped('amount'))
            expense = sum(rec.line_ids.filtered(
                lambda l: l.move_type == 'expense'
            ).mapped('amount'))
            rec.total_income = income
            rec.total_expense = expense
            rec.balance = rec.previous_balance + income - expense
            rec.move_count = len(rec.line_ids)

    # ─── CRUD ─────────────────────────────────────────────────────

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'kinesiology.cashbox.closing') or 'Nuevo'
        return super().create(vals_list)

    # ─── Actions ──────────────────────────────────────────────────

    def action_close(self):
        """Ejecuta el cierre de caja: toma todos los movimientos sin cerrar."""
        self.ensure_one()
        if self.state == 'closed':
            raise UserError('Este cierre ya fue confirmado.')

        # Obtener saldo del último cierre confirmado
        last_closing = self.search([
            ('state', '=', 'closed'),
            ('id', '!=', self.id),
        ], order='date_closing desc', limit=1)
        previous_balance = last_closing.balance if last_closing else 0.0

        # Obtener movimientos sin cerrar
        open_lines = self.env['kinesiology.cashbox.line'].search([
            ('closing_id', '=', False),
        ])

        if not open_lines:
            raise UserError('No hay movimientos pendientes de cierre.')

        self.write({
            'previous_balance': previous_balance,
            'date_closing': fields.Datetime.now(),
        })
        open_lines.write({'closing_id': self.id})
        self.write({'state': 'closed'})
        return True
