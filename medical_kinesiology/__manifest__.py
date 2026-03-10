{
    'name': 'Kinesiología - Sistema Integral de Turnos',
    'version': '19.0.2.0.0',
    'category': 'Healthcare',
    'summary': 'Gestión de órdenes médicas, turnos y presentaciones para kinesiología',
    'description': """
        Sistema integral de turnos para kinesiología.
        
        Funcionalidades:
        - Gestión de órdenes médicas con sesiones
        - Generación automática de turnos según agenda profesional
        - Cupo simultáneo por profesional (máx 3)
        - Control de asistencia real
        - Presentación documental a Obras Sociales y ART
        - Reportes operativos
    """,
    'author': 'Grupo Orange SRL',
    'website': 'https://www.grupoorange.com.ar',
    'license': 'LGPL-3',
    'depends': [
        'medical_turnos',
        'medical_prestadora',
        'extranet_patient',
        'mail',
    ],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/ir_sequence.xml',
        'views/kinesiology_service_views.xml',
        'views/kinesiology_art_config_views.xml',
        'views/kinesiology_order_views.xml',
        'views/kinesiology_appointment_views.xml',
        'views/kinesiology_submission_views.xml',
        'views/kinesiology_cashbox_views.xml',
        'views/medical_agenda_views.xml',
        'wizard/kinesiology_generate_wizard_views.xml',
        'wizard/kinesiology_submission_export_views.xml',
        'views/menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'medical_kinesiology/static/src/weekly_view/**/*',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}
