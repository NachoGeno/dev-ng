# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MedicalClinicalRecord(models.Model):
    _name = 'medical.clinical.record'
    _description = 'Historia Clínica del Paciente'
    _inherit = ['mail.thread']
    _order = 'patient_id'

    patient_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        required=True,
        domain=[('is_patient', '=', True)],
        index=True,
        ondelete='cascade',
    )

    # Datos del paciente (acceso rápido)
    patient_birth_date = fields.Date(
        related='patient_id.patient_birth_date',
        string='Fecha de Nacimiento',
    )
    patient_age = fields.Integer(
        related='patient_id.patient_age',
        string='Edad',
    )
    patient_sex = fields.Selection(
        related='patient_id.patient_sex',
        string='Sexo Biológico',
    )
    patient_blood_type = fields.Selection(
        related='patient_id.patient_blood_type',
        string='Grupo Sanguíneo',
    )
    patient_prestadora_id = fields.Many2one(
        related='patient_id.patient_prestadora_id',
        string='Obra Social',
    )

    # Relaciones clínicas
    event_ids = fields.One2many(
        'medical.patient.event',
        'clinical_record_id',
        string='Timeline de Eventos',
    )
    episode_ids = fields.One2many(
        'medical.episode',
        'clinical_record_id',
        string='Episodios',
    )
    antecedent_ids = fields.One2many(
        related='patient_id.antecedent_ids',
        string='Antecedentes',
        readonly=False,
    )
    allergy_ids = fields.One2many(
        related='patient_id.allergy_ids',
        string='Alergias',
        readonly=False,
    )
    chronic_medication_ids = fields.One2many(
        related='patient_id.chronic_medication_ids',
        string='Medicación Crónica',
        readonly=False,
    )

    # Contadores
    event_count = fields.Integer(compute='_compute_counts')
    episode_count = fields.Integer(compute='_compute_counts')
    antecedent_count = fields.Integer(compute='_compute_counts')
    allergy_count = fields.Integer(compute='_compute_counts')

    def _compute_counts(self):
        for rec in self:
            rec.event_count = len(rec.event_ids)
            rec.episode_count = len(rec.episode_ids)
            rec.antecedent_count = len(rec.antecedent_ids)
            rec.allergy_count = len(rec.allergy_ids.filtered('active'))

    def _compute_display_name(self):
        for rec in self:
            rec.display_name = f"HC - {rec.patient_id.name}" if rec.patient_id else "HC - Nuevo"

    _sql_constraints = [
        ('patient_unique', 'UNIQUE(patient_id)',
         'Ya existe una Historia Clínica para este paciente.'),
    ]

    @api.model
    def get_or_create(self, patient_id):
        """Obtiene o crea la HC de un paciente."""
        record = self.search([('patient_id', '=', patient_id)], limit=1)
        if not record:
            record = self.create({'patient_id': patient_id})
        return record

    def action_new_episode(self):
        """Abre el formulario para crear un nuevo episodio pre-cargado con el paciente."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'medical.episode',
            'view_mode': 'form',
            'target': 'current',
            'context': {
                'default_patient_id': self.patient_id.id,
                'default_clinical_record_id': self.id,
            },
        }

    def action_view_episodes(self):
        """Abre la lista de episodios del paciente."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'medical.episode',
            'view_mode': 'list,form',
            'domain': [('clinical_record_id', '=', self.id)],
            'context': {
                'default_patient_id': self.patient_id.id,
                'default_clinical_record_id': self.id,
            },
            'name': f'Episodios - {self.patient_id.name}',
        }

    def action_print_clinical_record(self):
        """Imprime el PDF de la Historia Clínica completa."""
        self.ensure_one()
        return self.env.ref(
            'medical_clinical_record.action_report_clinical_record'
        ).report_action(self)

    def log_event(self, event_type, summary, description=False, ref_model=False, ref_id=False):
        """Registra un evento en el timeline de la HC."""
        self.ensure_one()
        return self.env['medical.patient.event'].create({
            'clinical_record_id': self.id,
            'patient_id': self.patient_id.id,
            'event_type': event_type,
            'summary': summary,
            'description': description or '',
            'ref_model': ref_model or '',
            'ref_id': ref_id or 0,
        })
