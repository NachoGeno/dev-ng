# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError
import re


class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # Campos básicos
    dni = fields.Char(
        string='DNI',
        index=True,
        copy=False,
        help='Documento Nacional de Identidad'
    )
    
    is_patient = fields.Boolean(
        string='Es Paciente',
        default=False,
        help='Marcar si este contacto es un paciente'
    )
    
    is_doctor = fields.Boolean(
        string='Es Médico',
        default=False,
        help='Marcar si este contacto es un médico'
    )
    
    birthdate = fields.Date(
        string='Fecha de Nacimiento'
    )
    
    gender = fields.Selection([
        ('male', 'Masculino'),
        ('female', 'Femenino'),
        ('other', 'Otro')
    ], string='Género')
    
    # Relaciones médico-paciente
    authorized_doctor_ids = fields.Many2many(
        'res.partner',
        'medical_patient_doctor_access_rel',
        'patient_id',
        'doctor_id',
        string='Médicos Autorizados',
        domain=[('is_doctor', '=', True)],
        help='Médicos con acceso autorizado a los estudios de este paciente'
    )
    
    authorized_patient_ids = fields.Many2many(
        'res.partner',
        'medical_patient_doctor_access_rel',
        'doctor_id',
        'patient_id',
        string='Pacientes Autorizados',
        domain=[('is_patient', '=', True)],
        help='Pacientes que han autorizado a este médico para ver sus estudios'
    )
    
    # Estadísticas
    patient_access_count = fields.Integer(
        string='Accesos a Estudios',
        compute='_compute_access_count'
    )
    
    last_study_access = fields.Datetime(
        string='Último Acceso a Estudios',
        compute='_compute_last_access',
        store=True
    )
    
    # Configuración portal
    portal_user_id = fields.Many2one(
        'res.users',
        string='Usuario Portal',
        compute='_compute_portal_user',
        store=True
    )
    
    @api.depends('user_ids')
    def _compute_portal_user(self):
        for partner in self:
            portal_user = False
            if partner.user_ids:
                try:
                    # Buscar usuario portal usando el external ID
                    portal_group_id = self.env.ref('base.group_portal').id
                    self.env.cr.execute("""
                        SELECT u.id 
                        FROM res_users u
                        JOIN res_groups_users_rel gur ON gur.uid = u.id
                        WHERE u.partner_id = %s 
                        AND gur.gid = %s
                        LIMIT 1
                    """, (partner.id, portal_group_id))
                    
                    result = self.env.cr.fetchone()
                    if result:
                        portal_user = self.env['res.users'].browse(result[0])
                except Exception:
                    # Si hay error, simplemente no asignar usuario portal
                    pass
            
            partner.portal_user_id = portal_user
    
    @api.depends('is_patient')
    def _compute_access_count(self):
        AccessLog = self.env['medical.study.access.log']
        for partner in self:
            if partner.is_patient:
                partner.patient_access_count = AccessLog.search_count([
                    ('partner_id', '=', partner.id),
                    ('success', '=', True)
                ])
            else:
                partner.patient_access_count = 0
    
    @api.depends('is_patient')
    def _compute_last_access(self):
        AccessLog = self.env['medical.study.access.log']
        for partner in self:
            if partner.is_patient:
                last_log = AccessLog.search([
                    ('partner_id', '=', partner.id),
                    ('success', '=', True)
                ], order='create_date desc', limit=1)
                partner.last_study_access = last_log.create_date if last_log else False
            else:
                partner.last_study_access = False
    
    @api.constrains('dni')
    def _check_dni(self):
        for partner in self:
            if partner.dni:
                # Validar formato DNI (solo números, 7-8 dígitos)
                if not re.match(r'^\d{7,8}$', partner.dni):
                    raise ValidationError('El DNI debe contener entre 7 y 8 dígitos numéricos.')
                
                # Validar unicidad
                duplicate = self.search([
                    ('dni', '=', partner.dni),
                    ('id', '!=', partner.id)
                ], limit=1)
                if duplicate:
                    raise ValidationError(f'El DNI {partner.dni} ya está registrado en el sistema.')
    
    @api.constrains('is_patient', 'is_doctor')
    def _check_patient_doctor(self):
        for partner in self:
            if partner.is_patient and partner.is_doctor:
                raise ValidationError('Un contacto no puede ser paciente y médico al mismo tiempo.')
    
    def action_authorize_doctor(self, doctor_id):
        """Autoriza a un médico para ver los estudios del paciente"""
        self.ensure_one()
        if not self.is_patient:
            raise ValidationError('Esta acción solo está disponible para pacientes.')
        
        doctor = self.browse(doctor_id)
        if not doctor.is_doctor:
            raise ValidationError('El contacto seleccionado no es un médico.')
        
        self.authorized_doctor_ids = [(4, doctor_id)]
        
        # Crear log de autorización
        self.env['medical.study.access.log'].create({
            'partner_id': self.id,
            'dni': self.dni,
            'success': True,
            'log_type': 'authorization',
            'description': f'Paciente {self.name} autorizó al Dr. {doctor.name}'
        })
        
        # Enviar notificación al médico
        if doctor.email:
            template = self.env.ref('medical_portal.mail_template_doctor_authorized', raise_if_not_found=False)
            if template:
                template.send_mail(doctor.id, force_send=True, email_values={
                    'email_to': doctor.email,
                    'subject': f'Nuevo acceso autorizado - Paciente: {self.name}'
                })
        
        return True
    
    def action_revoke_doctor(self, doctor_id):
        """Revoca la autorización de un médico"""
        self.ensure_one()
        if not self.is_patient:
            raise ValidationError('Esta acción solo está disponible para pacientes.')
        
        doctor = self.browse(doctor_id)
        self.authorized_doctor_ids = [(3, doctor_id)]
        
        # Crear log de revocación
        self.env['medical.study.access.log'].create({
            'partner_id': self.id,
            'dni': self.dni,
            'success': True,
            'log_type': 'revocation',
            'description': f'Paciente {self.name} revocó acceso al Dr. {doctor.name}'
        })
        
        return True
    
    def action_view_access_logs(self):
        """Ver logs de acceso del paciente"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Accesos de {self.name}',
            'view_mode': 'tree,form',
            'res_model': 'medical.study.access.log',
            'domain': [('partner_id', '=', self.id)],
            'context': {'default_partner_id': self.id}
        }
    
    @api.model
    def create_portal_user(self, partner_id, email=None):
        """
        Crea un usuario portal para el partner
        """
        partner = self.browse(partner_id)
        if not partner:
            return False
        
        # Verificar que no tenga usuario
        if partner.user_ids:
            return partner.user_ids[0]
        
        # Crear usuario portal
        portal_group = self.env.ref('base.group_portal')
        user_values = {
            'partner_id': partner.id,
            'login': email or partner.email or f"user_{partner.id}@portal.local",
            'name': partner.name,
            'groups_id': [(6, 0, [portal_group.id])],
            'share': True,
        }
        
        user = self.env['res.users'].sudo().create(user_values)
        
        # Preparar signup
        partner.signup_prepare()
        
        return user
