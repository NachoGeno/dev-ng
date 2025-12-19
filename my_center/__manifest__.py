{
    'name': 'My Center',
    'version': '19.0.1.1.1',
    'category': 'Healthcare',
    'summary': 'Gestión del Centro Médico',
    'description': """
        Módulo para la gestión centralizada del centro médico.
        
        Funcionalidades:
        - Sucursales (direcciones, horarios de atención)
        - Consultorios vinculados a sucursales
        - Información centralizada del centro médico
    """,
    'author': 'Tu Empresa',
    'website': 'https://www.tuempresa.com',
    'license': 'LGPL-3',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/medical_specialty_views.xml',
        'views/medical_branch_views.xml',
        'views/medical_office_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
