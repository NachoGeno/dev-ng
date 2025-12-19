{
    'name': 'Medical Doctor Prestadora',
    'version': '19.0.1.0.0',
    'category': 'Healthcare',
    'summary': 'Relación Médico-Prestadora con Plus',
    'description': """
        Módulo que define la relación contractual entre médicos y prestadoras.
        
        Funcionalidades:
        - Relación médico-prestadora
        - Gestión de plus (fijo o porcentaje)
        - Vigencia de convenios
    """,
    'author': 'Tu Empresa',
    'website': 'https://www.tuempresa.com',
    'license': 'LGPL-3',
    'depends': [
        'medical_prestadora',
        'extranet_doctor',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/medical_doctor_prestadora_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
