{
    'name': 'Medical Appointment Portal',
    'version': '19.0.2.0.0',
    'category': 'Healthcare',
    'summary': 'Portal web público para reserva de turnos médicos',
    'description': """
        Portal de Reserva de Turnos Médicos
        
        Funcionalidades:
        - Búsqueda de turnos disponibles por especialidad y médico
        - Reserva online de turnos
        - Gestión de turnos del paciente
        - Confirmación por email
        - Cancelación de turnos
    """,
    'author': 'Grupo Orange SRL',
    'website': 'https://www.grupoorange.com.ar',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'portal',
        'mail',
        'medical_turnos',
        'extranet_patient',
        'my_center',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/mail_template.xml',
        'data/ir_cron.xml',
        'views/portal_templates.xml',
        'views/appointment_portal.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'medical_appointment_portal/static/src/css/appointment_portal.css',
            'medical_appointment_portal/static/src/js/appointment_booking.js',
        ],
    },
    'images': [
        'static/description/icon.png',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
