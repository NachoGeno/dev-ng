{
    'name': 'Órdenes Médicas',
    'version': '19.0.1.0.0',
    'category': 'Healthcare',
    'summary': 'Gestión de órdenes médicas para prestaciones',
    'description': """
        Módulo base para la gestión de órdenes médicas.
        
        Funcionalidades:
        - Registro de órdenes médicas con escaneo adjunto
        - Control de sesiones autorizadas/consumidas/pendientes
        - Vencimiento automático a 30 días
        - Vinculación con paciente y obra social
        - Estados: borrador → activa → completada → vencida → cancelada
        - Base para módulos específicos (rehabilitación, laboratorio, imágenes)
    """,
    'author': 'Grupo Orange',
    'website': '',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
        'extranet_patient',
        'medical_prestadora',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_sequence.xml',
        'views/medical_order_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
