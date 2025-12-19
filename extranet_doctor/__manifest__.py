# -*- coding: utf-8 -*-
{
    'name': 'ExtraNet - Médicos',
    'version': '1.1.4',
    'category': 'Extra Tools',
    'summary': 'Portal y gestión de médicos',
    'description': """
        Módulo de gestión de médicos para ExtraNet.
        Proporciona menú, formulario y portal específico para médicos.
    """,
    'author': 'Tu Empresa',
    'website': 'https://www.tuempresa.com',
    'depends': ['extranet', 'medical_prestadora'],
    'data': [
        'security/ir.model.access.csv',
        'views/medical_specialty_views.xml',
        'views/doctor_prestadora_rel_views.xml',
        'views/res_partner_doctor_views.xml',
        'views/doctor_menu.xml',
        'views/doctor_portal.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
