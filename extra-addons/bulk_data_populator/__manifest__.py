# -*- coding: utf-8 -*-
{
    'name': 'Bulk Data Populator',
    'version': '17.0.1.0.0',
    'category': 'Tools',
    'summary': 'Generate large volumes of realistic ERP demo data using ORM',
    'description': """
        Bulk Data Populator
        ===================
        This module provides tools to generate very large volumes of demo data
        for testing and development purposes using pure Odoo ORM operations.
        
        Features:
        - Generate thousands of partner records (customers and vendors)
        - Generate CRM leads and opportunities
        - Generate hundreds of thousands of sales orders
        - Generate purchase orders linked to vendors
        - Generate customer invoices and vendor bills
        - Chunked processing to avoid memory issues
        - Realistic randomized data with proper relationships
        - UI wizard for easy data generation
        - Shell script support for automated population
        
        Perfect for:
        - Stress testing external sync and dashboard software
        - Creating realistic demo environments
        - Performance testing and optimization
        - Training and demonstration purposes
    """,
    'author': 'Your Company',
    'website': 'https://www.yourcompany.com',
    'license': 'LGPL-3',
    'depends': ['base', 'crm', 'sale', 'purchase', 'account'],
    'data': [
        'security/ir.model.access.csv',
        'data/bulk_data_populator_actions.xml',
        'data/bulk_data_populator_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
