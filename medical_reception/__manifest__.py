{
    'name': 'Medical Reception',
    'version': '19.0.1.0.2',
    'category': 'Healthcare',
    'summary': 'Gestión de Recepción de Pacientes',
    'description': """
        Módulo para la gestión de recepción de pacientes.
        
        Funcionalidades:
        - Registro de llegada de pacientes
        - Estados operativos (waiting, in_attention, done, no_show)
        - Métricas de tiempo de espera
    """,
    'author': 'Grupo Orange SRL',
    'website': 'https://www.grupoorange.com.ar',
    'license': 'LGPL-3',
    'depends': [
        'medical_turnos',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/medical_reception_event_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
