{
    'name': 'Obras Sociales',
    'version': '19.0.1.1.1',
    'category': 'Healthcare',
    'summary': 'Gestión de Obras Sociales y Prepagas',
    'description': """
        Módulo para la gestión de obras sociales, prepagas y planes médicos.
        
        Basado en el repositorio obras-sociales-argentinas con datos oficiales de:
        - SISA (Sistema Integrado de Información Sanitaria Argentina)
        - SSSalud (Superintendencia de Servicios de Salud)
        
        Funcionalidades:
        - Gestión completa de prestadoras con datos oficiales
        - RNOS (Registro Nacional de Obras Sociales)
        - Clasificación por tipo de cobertura y agente
        - Información de contacto completa
        - Ubicación geográfica (provincia, localidad, domicilio)
        - Importación masiva desde fuentes oficiales
        - Búsqueda y filtrado avanzado
    """,
    'author': 'Grupo Orange SRL',
    'website': 'https://www.grupoorange.com.ar',
    'license': 'LGPL-3',
    'depends': [
        'extranet',
        'mail',
    ],
    'data': [
        'views/medical_prestadora_views.xml',
        'wizard/prestadora_update_wizard_views.xml',
        'views/menu.xml',
        'views/prestadora_update_action.xml',
        'security/ir.model.access.csv',
        # 'views/medical_prestadora_search_views.xml',  # Agregar después de actualizar
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
