# -*- coding: utf-8 -*-
{
    'name': 'ExtraNet',
    'version': '19.0.1.0.0',
    'category': 'Tools',
    'summary': 'Módulo de gestión de Extranet para Pacientes, Médicos y Administrativos',
    'description': """
ExtraNet
========

Módulo para la gestión de:
- Pacientes
- Médicos
- Administrativos
    """,
    'author': 'User',
    'depends': ['base', 'contacts', 'sale', 'account', 'l10n_ar'],
    'data': [
        'views/res_partner_views.xml',
        'views/menu_views.xml',
        'views/portal_templates.xml',
        'views/go_portal.xml',
    ],
    # 'images': ['static/description/icon.png'],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
