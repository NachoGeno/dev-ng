# -*- coding: utf-8 -*-
{
    'name': 'ExtraNet Admin - Medical Portal Integration',
    'version': '1.0',
    'category': 'Extra Tools',
    'summary': 'Integración de Medical Portal con ExtraNet Admin',
    'description': """
        Módulo Puente: ExtraNet Admin + Medical Portal
        ===============================================
        
        Este módulo conecta el portal administrativo de ExtraNet con el 
        módulo Medical Portal, agregando acceso al generador de códigos QR
        directamente desde el portal administrativo.
        
        Características:
        - Acceso al generador QR desde el portal admin
        - Integración transparente sin modificar módulos base
        - Patrón reutilizable para futuras integraciones
    """,
    'author': 'Tu Empresa',
    'website': 'https://www.tuempresa.com',
    'depends': [
        'extranet_admin',      # Portal administrativo base
        'medical_portal',      # ABM de códigos QR
    ],
    'data': [
        'views/admin_portal_medical.xml',
        'views/qr_portal_templates.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
