# -*- coding: utf-8 -*-
{
    'name': 'Medical Portal',
    'version': '19.0.1.0.0',
    'category': 'Healthcare',
    'summary': 'Portal para Pacientes y Médicos - Integración PACS Philips Vue Motion',
    'description': """
Medical Portal - Sistema de Gestión de Estudios Médicos
========================================================

Portal integral para gestión de estudios médicos con integración PACS:

Funcionalidades principales:
-----------------------------
* Portal público para consulta de estudios (DNI + código)
* Portal de pacientes con gestión de autorizaciones
* Portal de médicos con acceso controlado a pacientes
* Integración con PACS Philips Vue Motion
* Sistema de Magic Links para acceso seguro
* UX optimizada para adultos mayores

Flujos de acceso:
-----------------
1. **Consulta Pública**: DNI + Código de estudio → Redirección a PACS
2. **Portal Paciente**: Registro → Login → Ver estudios → Autorizar médicos
3. **Portal Médico**: Registro → Aprobación → Ver pacientes autorizados

Seguridad:
----------
* Usuarios portal (sin costo de licencia)
* Logging completo de accesos
* Tokens temporales para visualización
* Control granular de permisos médico-paciente
    """,
    'author': 'IMAC Salta',
    'website': 'https://www.imacsalta.com',
    'license': 'LGPL-3',
    
    # Dependencias
    'depends': [
        'base', 
        'mail', 
        'contacts', 
        'website', 
        'portal',        # Sistema portal
        'mail',          # Emails y notificaciones
        'web',           # Framework web
        'auth_signup',   # Sistema de registro
    ],
    
    # Dependencias externas de Python
    'external_dependencies': {
        'python': ['qrcode', 'reportlab'],
    },
    
    'data': [
        # Datos iniciales - deben ir antes de security
        'data/study_access_code_data.xml',
        
        # Security - debe ir después de los datos
        'security/ir.model.access.csv',
        
        # Vistas QR (deben ir antes del menú)
        'views/qr_views.xml',
        
        # Menú básico
        'views/menu_basic.xml',
        
        # Templates del portal
        'views/portal_templates_basic.xml',
        'views/portal_studies_clean.xml',
        'views/portal_studies_qr_simple.xml',
        
        # Menú del website
        'views/website_menu.xml',
    ],
    
    'assets': {
        'web.assets_frontend': [
            'medical_portal/static/src/css/portal.css',
            # 'medical_portal/static/src/js/portal.js',  # Temporalmente deshabilitado
        ],
        'web.assets_backend': [
            'medical_portal/static/src/css/qr_views.css',
        ],
    },
    
    'demo': [],
    
    'installable': True,
    'application': True,
    'auto_install': False,
    
    'images': [
        'static/description/banner.png',
        'static/description/icon.png',
    ],
    
    'external_dependencies': {
        'python': ['requests'],
    },
}
