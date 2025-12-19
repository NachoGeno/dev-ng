{
    'name': 'Obras Sociales',
    'version': '19.0.1.0.0',
    'category': 'Healthcare',
    'summary': 'Gestión de Obras Sociales y Prepagas',
    'description': """
        Módulo para la gestión de obras sociales, prepagas y planes médicos.
        
        Funcionalidades:
        - CRUD de prestadoras
        - Gestión de planes médicos
        - Integración con sistema de turnos
    """,
    'author': 'Tu Empresa',
    'website': 'https://www.tuempresa.com',
    'license': 'LGPL-3',
    'depends': [
        'extranet',
        'mail',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/medical_prestadora_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
