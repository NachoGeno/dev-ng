{
    'name': 'Turnos Médicos',
    'version': '19.0.1.2.5',
    'category': 'Healthcare',
    'summary': 'Sistema de gestión de turnos médicos',
    'description': """
        Módulo core que contiene los modelos base del sistema de turnos.
        
        Modelos:
        - medical.agenda (Agendas de médicos)
        - medical.agenda.block (Bloqueos de agenda)
    """,
    'author': 'Tu Empresa',
    'website': 'https://www.tuempresa.com',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'extranet',
        'extranet_doctor',
        'extranet_patient',
        'my_center',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/medical_agenda_views.xml',
        'views/medical_agenda_block_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
