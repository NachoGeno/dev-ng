{
    'name': 'Medical Resources',
    'version': '19.0.2.0.0',
    'category': 'Healthcare',
    'summary': 'Gestión de Recursos Físicos y Ocupación Hospitalaria',
    'description': """
        Módulo para la gestión de recursos físicos del hospital y su ocupación.
        
        Funcionalidades:
        - Catálogo de tipos de recurso (habitaciones, camas, quirófanos, boxes, UTI, etc.)
        - Gestión de recursos físicos con jerarquía padre/hijo
        - Ubicación jerárquica (sucursal > sector > área)
        - Estado operativo (en servicio / mantenimiento / fuera de servicio)
        - Estado de ocupación automático (disponible / ocupado)
        - Registro de ocupación con histórico completo
        - Vista Gantt de ocupaciones
    """,
    'author': 'Grupo Orange SRL',
    'website': 'https://www.grupoorange.com.ar',
    'license': 'LGPL-3',
    'depends': [
        'my_center',
        'extranet_patient',
        'extranet_doctor',
        'mail',
        'web_gantt',
    ],
    'data': [
        'security/medical_resources_groups.xml',
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'data/medical_resource_type_data.xml',
        'views/medical_resource_type_views.xml',
        'views/medical_resource_floor_views.xml',
        'views/medical_resource_views.xml',
        'views/medical_resource_occupation_views.xml',
        'views/medical_cleaning_order_views.xml',
        'views/medical_cleaning_round_views.xml',
        'wizards/medical_resource_transfer_views.xml',
        'views/menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'medical_resources/static/src/floor_plan/**/*',
            'medical_resources/static/src/dashboard/**/*',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
