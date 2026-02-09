# -*- coding: utf-8 -*-
{
    'name': 'ExtraNet',
    'version': '19.0.1.0.3',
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
    'author': 'Grupo Orange SRL',
    'depends': ['base', 'contacts', 'portal', 'l10n_ar'],
    'data': [
        'views/menu_root.xml',
        'views/res_partner_views.xml',
        'views/portal_layout.xml',
    ],
    # 'images': ['static/description/icon.png'],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
