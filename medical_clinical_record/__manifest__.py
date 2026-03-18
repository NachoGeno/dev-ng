# -*- coding: utf-8 -*-
{
    'name': 'Historia Clínica Electrónica',
    'version': '19.0.5.0.0',
    'category': 'Healthcare',
    'summary': 'Módulo de Historia Clínica Electrónica (HCE)',
    'description': """
Historia Clínica Electrónica
============================

Módulo para la gestión de historias clínicas electrónicas.

Funcionalidades (Fase 1 - Fundamentos):
- Catálogo CIE-10
- Tipos de episodio configurables
- Tipos de antecedentes
- Grupos de seguridad por rol clínico
    """,
    'author': 'Grupo Orange SRL',
    'website': 'https://www.grupoorange.com.ar',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
        'extranet',
        'extranet_patient',
        'extranet_doctor',
        'medical_turnos',
        'medical_prestadora',
        'medical_resources',
        'my_center',
    ],
    'data': [
        'security/medical_clinical_record_groups.xml',
        'security/ir.model.access.csv',
        'data/medical_antecedent_type_data.xml',
        'data/medical_episode_type_data.xml',
        'data/medical_cie10_data.xml',
        'data/ir_sequence.xml',
        'views/medical_cie10_views.xml',
        'views/medical_clinical_record_views.xml',
        'views/medical_episode_views.xml',
        'views/medical_episode_type_views.xml',
        'views/medical_antecedent_type_views.xml',
        'views/res_partner_views.xml',
        'views/medical_order_views.xml',
        'views/medical_appointment_views.xml',
        'views/menu.xml',
        'data/ir_sequence_order.xml',
        'wizard/episode_escalate_wizard_views.xml',
        'wizard/episode_sign_wizard_views.xml',
        'wizard/interconsultation_request_wizard_views.xml',
        'report/report_clinical_record.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
