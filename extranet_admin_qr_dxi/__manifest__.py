# -*- coding: utf-8 -*-
{
    'name': 'Extranet Admin QR DXI',
    'version': '1.0',
    'category': 'Extra Tools',
    'summary': 'Integración de QR DXI con ExtraNet Admin',
    'description': """
        Módulo Puente: ExtraNet Admin + QR DXI
        =======================================
        
        Este módulo conecta el portal administrativo de ExtraNet con el 
        módulo Medical Portal (QR DXI), agregando acceso al generador de códigos QR
        directamente desde el portal administrativo.
        
        Características:
        - Acceso al generador QR desde el portal admin
        - Integración transparente sin modificar módulos base
        - Patrón reutilizable para futuras integraciones
    """,
    'author': 'Grupo Orange SRL',
    'website': 'https://www.grupoorange.com.ar',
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
