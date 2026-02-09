# -*- coding: utf-8 -*-
{
    'name': 'ExtraNet - Pacientes',
    'version': '1.1.2',
    'category': 'Extra Tools',
    'summary': 'Portal y gestión de pacientes',
    'description': """
        Módulo de gestión de pacientes para ExtraNet.
        Proporciona menú, formulario y portal específico para pacientes.
    """,
    'author': 'Grupo Orange SRL',
    'website': 'https://www.grupoorange.com.ar',
    'depends': [
        'extranet',
        'medical_prestadora',
    ],
    'data': [
        'views/res_partner_patient_views.xml',
        'views/patient_menu.xml',
        'views/patient_portal.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
