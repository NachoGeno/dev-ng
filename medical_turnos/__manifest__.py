{
    'name': 'Medical Appointment',
    'version': '19.0.1.1.3',
    'category': 'Healthcare',
    'summary': 'Gestión de Turnos Médicos',
    'description': """
        Módulo principal para la gestión de turnos médicos.
        
        Funcionalidades:
        - Gestión de turnos médicos
        - Estados y transiciones
        - Confirmación y recordatorios
        - Reserva web pública
    """,
    'author': 'Tu Empresa',
    'website': 'https://www.tuempresa.com',
    'license': 'LGPL-3',
    'depends': [
        'medical_turnos_core',
        'medical_prestadora',
        'mail',
        'portal',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_sequence.xml',
        'wizard/medical_agenda_generate_wizard_views.xml',
        'views/medical_appointment_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
