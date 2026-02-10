{
    'name': 'Turnos Médicos',
    'version': '19.0.3.1.0',
    'category': 'Healthcare',
    'summary': 'Sistema completo de gestión de turnos médicos',
    'description': """
        Sistema completo de gestión de turnos médicos.
        
        Funcionalidades:
        - Gestión de agendas médicas
        - Bloqueos de agenda
        - Gestión de turnos médicos
        - Estados y transiciones
        - Confirmación y recordatorios
        - Reserva web pública
        - Generación masiva de turnos
    """,
    'author': 'Grupo Orange SRL',
    'website': 'https://www.grupoorange.com.ar',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'extranet',
        'extranet_doctor',
        'extranet_patient',
        'my_center',
        'medical_prestadora',
        'mail',
        'portal',
        'web_gantt',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_sequence.xml',
        'views/medical_agenda_views.xml',
        'views/medical_agenda_block_views.xml',
        'views/medical_appointment_views.xml',
        'wizard/medical_agenda_generate_wizard_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
