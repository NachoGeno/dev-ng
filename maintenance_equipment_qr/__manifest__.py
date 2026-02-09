{
    'name': 'Mantenimiento - QR Equipos',
    'version': '19.0.1.0.0',
    'category': 'Maintenance',
    'summary': 'Generación de QR para solicitudes de mantenimiento de equipos',
    'description': """
        Módulo para la gestión de solicitudes de mantenimiento mediante códigos QR.
        
        Funcionalidades:
        - Generación de código QR único por equipo
        - Formulario web para crear solicitudes (requiere login)
        - Adjuntar fotos del problema
        - Prioridad de solicitud (urgente, normal, baja)
        - Notificaciones al equipo de mantenimiento
        - Portal "Mis Solicitudes" para usuarios
    """,
    'author': 'Grupo Orange SRL',
    'website': '',
    'license': 'LGPL-3',
    'depends': [
        'maintenance',
        'hr_maintenance',
        'website',
        'portal',
        'mail',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/maintenance_equipment_views.xml',
        'views/maintenance_request_views.xml',
        'views/portal_templates.xml',
        'views/request_form_templates.xml',
        'views/auth_templates.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
