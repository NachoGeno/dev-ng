{
    'name': 'My Center',
    'version': '19.0.1.4.1',
    'category': 'Healthcare',
    'summary': 'Gestión del Centro Médico',
    'description': """
        Módulo para la gestión centralizada del centro médico.
        
        Funcionalidades:
        - Sucursales (direcciones, horarios de atención)
        - Consultorios vinculados a sucursales
        - Especialidades médicas
        - Feriados y días no laborables
        - Información centralizada del centro médico
    """,
    'author': 'Grupo Orange',
    'website': 'https://www.tuempresa.com',
    'license': 'LGPL-3',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'data/medical_specialty_data.xml',
        'data/medical_holiday_data.xml',
        'views/medical_specialty_views.xml',
        'views/medical_branch_views.xml',
        'views/medical_office_views.xml',
        'views/medical_holiday_views.xml',
        'views/menu.xml',
    ],
    'demo': [
        'demo/medical_branch_demo.xml',
        'demo/medical_office_demo.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
