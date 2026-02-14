{
    'name': 'My Center',
    'version': '19.0.1.6.0',
    'category': 'Healthcare',
    'summary': 'Gestión del Centro Médico',
    'description': """
        Módulo para la gestión centralizada del centro médico.
        
        Funcionalidades:
        - Sucursales (direcciones, horarios de atención)
        - Sectores y Áreas (organización jerárquica de ubicaciones)
        - Consultorios vinculados a sucursales, sectores y áreas
        - Especialidades médicas
        - Feriados y días no laborables
        - Modalidades médicas (tipos y equipos de diagnóstico)
        - Información centralizada del centro médico
    """,
    'author': 'Grupo Orange SRL',
    'website': 'https://www.grupoorange.com.ar',
    'license': 'LGPL-3',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'data/medical_specialty_data.xml',
        'data/medical_holiday_data.xml',
        'data/medical_modality_type_data.xml',
        'views/medical_specialty_views.xml',
        'views/medical_branch_views.xml',
        'views/medical_sector_views.xml',
        'views/medical_area_views.xml',
        'views/medical_office_views.xml',
        'views/medical_holiday_views.xml',
        'views/medical_modality_type_views.xml',
        'views/medical_modality_views.xml',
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
