# -*- coding: utf-8 -*-
{
    'name': 'Data Generator v2',
    'version': '17.0.2.0.0',
    'category': 'Tools',
    'summary': 'User-centric test data generator with company isolation',
    'description': """
        Data Generator v2
        =================
        Complete rewrite of bulk data generator with focus on:
        
        - Explicit user control over company creation
        - Clear company selection for data generation
        - True data isolation per company
        - Modular, testable components
        - Simple, predictable behavior
        
        Phase 1 Features:
        - Create companies with complete tax infrastructure
        - Automatic journal setup
        - Validation of company setup
        
        Future Phases:
        - Generate partners, products, leads
        - Generate sales orders, purchase orders
        - Generate invoices and payments
        - Full test suite
    """,
    'author': 'Your Company',
    'website': 'https://www.yourcompany.com',
    'license': 'LGPL-3',
    'depends': ['base', 'account', 'sale', 'purchase', 'crm'],
    'data': [
        'security/ir.model.access.csv',
        'views/data_generator_wizard_views.xml',
        'views/company_creator_views.xml',
        'views/menu.xml',
    ],
    'images': ['static/description/icon.png'],
    'installable': True,
    'application': True,
    'auto_install': False,
}
