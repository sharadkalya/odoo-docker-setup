# -*- coding: utf-8 -*-
"""
Product Template Generator
"""

import random
import logging
from datetime import datetime
from . import utils

_logger = logging.getLogger(__name__)


def generate_product_templates(env, count=100, company_ids=None):
    """
    Generate product templates with realistic data
    
    Args:
        env: Odoo environment
        count: Number of products to generate
        company_ids: List of company IDs - products will use taxes from these companies only
    
    Returns: (list of product template IDs, error message if any)
    """
    if count <= 0:
        _logger.info("Skipping product template generation (count=0)")
        return [], None
    
    _logger.info(f"Starting generation of {count:,} product templates...")
    
    start_time = datetime.now()
    ProductTemplate = env['product.template']
    all_template_ids = []
    failed_batches = 0
    
    # Get or create categories
    Category = env['product.category']
    categories = Category.search([])
    if not categories:
        _logger.warning("No categories found. Creating basic categories...")
        categories = Category.create([
            {'name': 'All Products'},
            {'name': 'Electronics'},
            {'name': 'Office Supplies'}
        ])
        env.cr.commit()
    
    # Get UOMs
    UOM = env['uom.uom']
    uom_unit = env.ref('uom.product_uom_unit', raise_if_not_found=False)
    if not uom_unit:
        uom_unit = UOM.search([], limit=1)
    
    # Use the same UOM for both sale and purchase to avoid category mismatch
    default_uom = uom_unit
    
    # Get taxes ONLY from specified companies (not all companies)
    # If companies don't have taxes, use shared taxes from base company
    Tax = env['account.tax']
    company_tax_map = {}
    
    # Try to get taxes from base company (usually ID 1) for shared use
    base_company_id = 1  # "My Company" which has accounting setup
    base_sale_taxes = Tax.search([
        ('company_id', '=', base_company_id),
        ('type_tax_use', '=', 'sale'),
        ('active', '=', True)
    ], limit=3)
    
    if base_sale_taxes:
        _logger.info(f"Found {len(base_sale_taxes)} sales taxes from base company for shared use")
        # Use these taxes for all products (shared taxes work across companies)
        shared_tax_ids = base_sale_taxes.ids
    else:
        _logger.warning("No taxes found! Products will be created without taxes.")
        _logger.warning("This will prevent sales orders from being generated properly.")
        shared_tax_ids = []
    
    if company_ids:
        # Map companies to shared taxes (fallback approach for bulk data)
        for company_id in company_ids:
            company_taxes = Tax.search([
                ('company_id', '=', company_id),
                ('type_tax_use', '=', 'sale'),
                ('active', '=', True)
            ], limit=5)
            if company_taxes:
                company_tax_map[company_id] = company_taxes.ids
                Company = env['res.company']
                company = Company.browse(company_id)
                _logger.info(f"Company '{company.name}' (ID: {company_id}) has {len(company_taxes)} sales taxes")
            elif shared_tax_ids:
                # Use shared taxes from base company
                company_tax_map[company_id] = shared_tax_ids
                Company = env['res.company']
                company = Company.browse(company_id)
                _logger.info(f"Company '{company.name}' (ID: {company_id}) will use {len(shared_tax_ids)} shared taxes")
    else:
        # Fallback: use all company taxes if no specific companies provided
        Company = env['res.company']
        companies = Company.search([])
        for company in companies:
            company_taxes = Tax.search([
                ('company_id', '=', company.id),
                ('type_tax_use', '=', 'sale'),
                ('active', '=', True)
            ], limit=5)
            if company_taxes:
                company_tax_map[company.id] = company_taxes.ids
                _logger.info(f"Company '{company.name}' (ID: {company.id}) has {len(company_taxes)} sales taxes")
            elif shared_tax_ids:
                company_tax_map[company.id] = shared_tax_ids
                _logger.info(f"Company '{company.name}' (ID: {company.id}) will use {len(shared_tax_ids)} shared taxes")
    
    if not company_tax_map:
        _logger.warning("No company-specific taxes found! Products will be created without taxes.")
        _logger.warning("This will prevent sales orders from being generated properly.")
    else:
        _logger.info(f"Will distribute products across {len(company_tax_map)} companies with taxes")
    
    # Get taxes
    Tax = env['account.tax']
    sale_taxes = Tax.search([('type_tax_use', '=', 'sale')], limit=3)
    purchase_taxes = Tax.search([('type_tax_use', '=', 'purchase')], limit=3)
    
    # Product types
    product_types = ['consu', 'service', 'product']
    
    # Realistic product names and descriptions
    product_data_pool = [
        ('Laptop Computer', 'consu', 800, 1500, 'High-performance laptop for business use'),
        ('Office Chair', 'product', 150, 350, 'Ergonomic office chair with lumbar support'),
        ('Standing Desk', 'product', 400, 800, 'Adjustable height standing desk'),
        ('Monitor 27"', 'product', 200, 400, '27-inch LED monitor with full HD resolution'),
        ('Wireless Mouse', 'consu', 15, 35, 'Wireless optical mouse with ergonomic design'),
        ('Mechanical Keyboard', 'consu', 50, 120, 'Mechanical keyboard with RGB backlighting'),
        ('Desk Lamp', 'consu', 25, 60, 'LED desk lamp with adjustable brightness'),
        ('Filing Cabinet', 'product', 100, 250, '4-drawer filing cabinet for documents'),
        ('Consulting Hours', 'service', 80, 200, 'Professional consulting services per hour'),
        ('Software License', 'service', 100, 500, 'Annual software license subscription'),
        ('Training Session', 'service', 150, 400, 'Professional training session per day'),
        ('Support Package', 'service', 200, 600, 'Monthly technical support package'),
        ('Printer Paper', 'consu', 5, 15, 'A4 printer paper, 500 sheets per ream'),
        ('USB Cable', 'consu', 5, 12, 'USB-C to USB-A cable, 6 feet'),
        ('Network Switch', 'product', 80, 200, '8-port gigabit network switch'),
        ('Conference Phone', 'product', 150, 400, 'VoIP conference phone with HD audio'),
        ('Whiteboard', 'product', 50, 150, 'Magnetic whiteboard with aluminum frame'),
        ('Projector', 'product', 300, 800, 'Full HD business projector, 3000 lumens'),
        ('Meeting Table', 'product', 400, 1200, 'Conference table for 8-10 people'),
        ('Ergonomic Keyboard', 'consu', 60, 140, 'Split ergonomic keyboard for comfort'),
        ('Webcam HD', 'consu', 50, 120, '1080p HD webcam with microphone'),
        ('Headset', 'consu', 40, 100, 'Wireless headset with noise cancellation'),
        ('Docking Station', 'product', 100, 250, 'Universal laptop docking station'),
        ('External Drive', 'consu', 60, 150, '1TB external hard drive, USB 3.0'),
        ('Cloud Storage', 'service', 10, 50, 'Cloud storage subscription per month'),
        ('Mobile Device', 'consu', 300, 800, 'Business smartphone with security features'),
        ('Tablet', 'consu', 250, 600, '10-inch tablet for business use'),
        ('Smart Display', 'product', 200, 500, 'Interactive smart display for meetings'),
        ('Cable Management', 'consu', 15, 35, 'Cable management system for desks'),
        ('Power Strip', 'consu', 20, 45, 'Surge-protected power strip, 6 outlets'),
        ('Monitor Arm', 'product', 80, 180, 'Adjustable monitor arm with gas spring'),
        ('Laptop Stand', 'consu', 30, 70, 'Adjustable laptop stand with cooling'),
        ('Notebook Set', 'consu', 10, 25, 'Professional notebook set, 3 pack'),
        ('Pen Set', 'consu', 15, 35, 'Premium pen set for business'),
        ('Calculator', 'consu', 15, 40, 'Scientific calculator for accounting'),
        ('Stapler', 'consu', 8, 20, 'Heavy-duty stapler for office use'),
        ('Paper Shredder', 'product', 80, 200, 'Cross-cut paper shredder for security'),
        ('Label Maker', 'consu', 40, 90, 'Electronic label maker with tape'),
        ('Laminator', 'product', 50, 120, 'Thermal laminator for documents'),
        ('Scanner', 'product', 100, 300, 'Document scanner with automatic feeder'),
        ('Coffee Maker', 'product', 60, 150, 'Office coffee maker, 12-cup capacity'),
        ('Water Cooler', 'product', 100, 300, 'Hot and cold water cooler dispenser'),
        ('Microwave', 'product', 80, 180, 'Commercial microwave for office kitchen'),
        ('Mini Fridge', 'product', 120, 280, 'Compact refrigerator for office'),
        ('Air Purifier', 'product', 100, 250, 'HEPA air purifier for office spaces'),
        ('Fan', 'consu', 30, 80, 'Oscillating desk fan, 3-speed'),
        ('Heater', 'product', 50, 120, 'Portable space heater for office'),
        ('Desk Organizer', 'consu', 15, 40, 'Multi-compartment desk organizer'),
        ('Bookshelf', 'product', 80, 200, '5-shelf bookshelf for office'),
        ('Storage Box', 'consu', 10, 30, 'Document storage box with lid'),
    ]
    
    batch_size = min(utils.PRODUCT_BATCH_SIZE, count)
    
    for i in range(0, count, batch_size):
        batch_count = min(batch_size, count - i)
        progress = utils.get_progress_string(i, count, start_time)
        _logger.info(f"{progress} Creating product templates...")
        
        try:
            batch_templates = []
            for j in range(batch_count):
                # Select product data (reuse if needed)
                product_info = random.choice(product_data_pool)
                name, product_type, min_price, max_price, description = product_info
                
                # Add variation to name to avoid duplicates
                if j >= len(product_data_pool):
                    variation_suffix = f' - Model {random.choice(["A", "B", "C", "Pro", "Plus", "Premium"])}'
                    name = name + variation_suffix
                
                # Generate prices with variation
                list_price = random.uniform(min_price, max_price)
                standard_price = list_price * random.uniform(0.4, 0.7)  # Cost is 40-70% of sale price
                
                # Randomly select category
                category = random.choice(categories)
                
                # Generate product template data
                template_data = {
                    'name': name,
                    'type': product_type,
                    'categ_id': category.id,
                    'list_price': round(list_price, 2),
                    'standard_price': round(standard_price, 2),
                    'uom_id': default_uom.id,
                    'uom_po_id': default_uom.id,
                    'sale_ok': True,
                    'purchase_ok': True,
                    'active': True,
                    'default_code': f'PROD-{i+j+1:05d}',  # SKU/Internal reference
                    'barcode': f'{random.randint(1000000000000, 9999999999999)}' if random.random() < 0.6 else False,
                    'description': description,
                    'description_sale': f'{description}. Perfect for modern businesses.',
                    'description_purchase': f'Purchase {name.lower()} - Reliable supplier.',
                    'weight': round(random.uniform(0.1, 50), 2) if product_type != 'service' else 0,
                    'volume': round(random.uniform(0.01, 2), 3) if product_type != 'service' else 0,
                }
                
                # Assign taxes from a specific company to enable realistic multi-company testing
                # Each product gets taxes from ONE company, so orders must use matching products
                if company_tax_map:
                    # Pick a random company and assign ALL its taxes to this product
                    selected_company_id = random.choice(list(company_tax_map.keys()))
                    company_tax_ids = company_tax_map[selected_company_id]
                    # Assign all taxes from this company (typically 1-3 taxes per company)
                    template_data['taxes_id'] = [(6, 0, company_tax_ids)]
                else:
                    # No taxes available - product will have no taxes
                    template_data['taxes_id'] = False
                
                template_data['supplier_taxes_id'] = False  # Keep supplier taxes off for simplicity
                # Force invoice_policy='order' so invoices can be created without deliveries
                # (delivery-based invoicing requires processing stock moves which adds complexity)
                template_data['invoice_policy'] = 'order'
                
                batch_templates.append(template_data)
            
            # Create batch
            templates = ProductTemplate.create(batch_templates)
            all_template_ids.extend(templates.ids)
            env.cr.commit()
            
        except Exception as e:
            _logger.error(f"Batch {i//batch_size + 1} failed: {e}. Continuing with next batch...")
            failed_batches += 1
            try:
                env.cr.rollback()
            except:
                pass
    
    # Update timestamps for successfully created records
    if all_template_ids:
        utils.update_timestamps_sql(env, 'product.template', all_template_ids, days_back=365)
    
    error_msg = f"{failed_batches} batches failed" if failed_batches > 0 else None
    _logger.info(f"✓ Generated {len(all_template_ids):,} product templates ({failed_batches} batches failed)")
    return all_template_ids, error_msg
