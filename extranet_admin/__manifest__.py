# -*- coding: utf-8 -*-
{
    'name': 'ExtraNet - Administrativos',
    'version': '1.0',
    'category': 'Extra Tools',
    'summary': 'Portal y gestión de administrativos',
    'description': """
        Módulo de gestión de administrativos para ExtraNet.
        Proporciona menú, formulario y portal específico para administrativos.
    """,
    'author': 'Grupo Orange SRL',
    'website': 'https://www.grupoorange.com.ar',
    'depends': ['extranet'],
    'data': [
        'views/admin_menu.xml',
        'views/admin_portal.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
