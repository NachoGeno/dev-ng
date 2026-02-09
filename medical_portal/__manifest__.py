# -*- coding: utf-8 -*-
{
    'name': 'Portal Dxi',
    'version': '19.0.1.0.0',
    'category': 'Healthcare',
    'summary': 'Portal Dxi - Gestión de Estudios Médicos',
    'description': """
Portal Dxi - Sistema de Gestión de Estudios Médicos
===================================================
Portal integral para gestión de estudios médicos con integración PACS.
    """,

    'author': 'Grupo Orange SRL',
    'website': 'https://www.grupoorange.com.ar',
    'license': 'LGPL-3',

    'depends': [
        'base',
        'mail',
        'contacts',
        'website',
        'portal',
        'web',
        'auth_signup',
    ],

    # Dependencias externas reales
    'external_dependencies': {
        'python': ['qrcode', 'reportlab', 'requests'],
    },

    'data': [
        'data/study_access_code_data.xml',
        'security/ir.model.access.csv',

        # Vistas QR
        'views/qr_views.xml',

        # Menú y vistas básicas
        'views/menu_basic.xml',

        # Portal simple y portal extendido
        'views/portal_studies_clean.xml',
        'views/portal_studies_qr_simple.xml',
    ],

    'assets': {
        'web.assets_frontend': [
            'medical_portal/static/src/css/portal.css',
        ],
        'web.assets_backend': [
            'medical_portal/static/src/css/qr_views.css',
        ],
    },

    'installable': True,
    'application': True,
    'auto_install': False,

    'images': [
        'static/description/banner.png',
        'static/description/icon.png',
    ],
}