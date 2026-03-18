# -*- coding: utf-8 -*-
{
    'name': 'Medical Doctor Panel',
    'version': '19.0.1.0.0',
    'category': 'Medical',
    'summary': 'Panel web para médicos - acceso sin licencia',
    'depends': [
        'portal',
        'extranet_doctor',
        'medical_clinical_record',
        'medical_turnos',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/portal_templates.xml',
    ],
    'installable': True,
    'application': False,
}
