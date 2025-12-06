#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
CSV Import Script for Odoo 17
Imports generated CSV files into Odoo database.
"""

import xmlrpc.client
import csv
import os
import base64
import time

# Odoo connection
URL = "http://localhost:8069"
DB = "odoo_db"
USERNAME = "admin@test.com"
PASSWORD = "password"

CSV_DIR = "/tmp/odoo_csv_data"


def connect():
    """Connect to Odoo"""
    print("\n" + "="*70)
    print("Connecting to Odoo...")
    print("="*70)
    
    common = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/common')
    uid = common.authenticate(DB, USERNAME, PASSWORD, {})
    
    if not uid:
        print("❌ Authentication failed!")
        return None, None
    
    print(f"✓ Connected (User ID: {uid})\n")
    
    models = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/object')
    return uid, models


def import_csv(models, uid, model_name, csv_file, description, transform_fn=None):
    """Import a CSV file to Odoo model"""
    print(f"Importing {description}...")
    print(f"  Model: {model_name}")
    print(f"  File: {csv_file}")
    
    if not os.path.exists(csv_file):
        print(f"  ❌ File not found: {csv_file}\n")
        return False
    
    try:
        # Read CSV file
        import csv as csv_module
        with open(csv_file, 'r', encoding='utf-8') as f:
            csv_reader = csv_module.reader(f)
            headers = next(csv_reader)  # First row is headers
            data_rows = list(csv_reader)  # Rest are data rows
        
        # Apply transformation if provided
        if transform_fn:
            headers, data_rows = transform_fn(models, uid, headers, data_rows)
        
        # Import via load method (pass headers and data separately)
        result = models.execute_kw(
            DB, uid, PASSWORD,
            model_name, 'load',
            [headers, data_rows],
            {'context': {'tracking_disable': True}}
        )
        
        if result.get('ids'):
            print(f"  ✓ Imported {len(result['ids'])} records\n")
            return True
        elif result.get('messages'):
            print(f"  ⚠️ Import completed with warnings:")
            for msg in result['messages']:
                print(f"    - {msg}")
            print()
            return True
        else:
            print(f"  ❌ Import failed: {result}\n")
            return False
            
    except Exception as e:
        print(f"  ❌ Error: {e}\n")
        return False


def transform_order_lines(models, uid, headers, data_rows):
    """
    Transform order lines CSV to use product_id/.id instead of product_id/id
    Maps product template external IDs to product variant database IDs
    """
    print("  → Transforming product references...")
    
    # Build mapping of template external IDs to product variant IDs
    product_map = {}
    
    # Get all product template external IDs
    template_ext_ids = models.execute_kw(
        DB, uid, PASSWORD,
        'ir.model.data', 'search_read',
        [[['model', '=', 'product.template'], ['module', '=', '__import__']]],
        {'fields': ['name', 'res_id']}
    )
    
    # For each template, get its product.product variant
    for ext_id_record in template_ext_ids:
        template_id = ext_id_record['res_id']
        ext_id = ext_id_record['name']
        
        # Get product.product variant
        variants = models.execute_kw(
            DB, uid, PASSWORD,
            'product.product', 'search',
            [[['product_tmpl_id', '=', template_id]]],
            {'limit': 1}
        )
        
        if variants:
            product_map[ext_id] = variants[0]
    
    print(f"  → Mapped {len(product_map)} products")
    
    # Update headers: change product_id/id to product_id/.id
    new_headers = []
    product_col_idx = None
    for idx, header in enumerate(headers):
        if header == 'product_id/id':
            new_headers.append('product_id/.id')
            product_col_idx = idx
        else:
            new_headers.append(header)
    
    # Update data rows: replace external IDs with database IDs
    new_data_rows = []
    for row in data_rows:
        new_row = list(row)
        if product_col_idx is not None:
            product_ext_id = row[product_col_idx]
            if product_ext_id in product_map:
                new_row[product_col_idx] = str(product_map[product_ext_id])
            else:
                print(f"  ⚠️ Warning: Product {product_ext_id} not found in mapping")
        new_data_rows.append(new_row)
    
    return new_headers, new_data_rows


def verify_import(models, uid):
    """Verify imported data"""
    print("\n" + "="*70)
    print("Verifying Imported Data")
    print("="*70 + "\n")
    
    checks = [
        ('res.company', 'Companies'),
        ('account.tax', 'Taxes'),
        ('product.category', 'Categories'),
        ('product.template', 'Products'),
        ('res.users', 'Employees'),
        ('res.partner', 'Contacts'),
        ('crm.lead', 'CRM Leads/Opportunities'),
        ('sale.order', 'Sales Orders'),
        ('sale.order.line', 'Order Lines'),
        ('account.move', 'Invoices'),
        ('account.move.line', 'Invoice Lines'),
        ('account.payment', 'Payments'),
    ]
    
    for model, description in checks:
        try:
            count = models.execute_kw(
                DB, uid, PASSWORD,
                model, 'search_count',
                [[]]
            )
            print(f"  ✓ {description}: {count} records")
        except Exception as e:
            print(f"  ❌ {description}: Error - {e}")
    
    print()


def main():
    """Main import workflow"""
    print("\n" + "="*70)
    print("CSV Import Script for Odoo 17")
    print("="*70)
    
    # Connect
    uid, models = connect()
    if not uid:
        return
    
    # Import sequence (order matters!)
    imports = [
        ('res.company', '01_companies.csv', 'Companies'),
        ('account.tax', '02_taxes.csv', 'Taxes'),
        ('product.category', '03_categories.csv', 'Product Categories'),
        ('product.template', '04_products.csv', 'Products'),
        ('res.users', '05_employees.csv', 'Employees'),
        ('res.partner', '06_contacts.csv', 'Contacts'),
        ('crm.lead', '06_crm_leads.csv', 'CRM Leads/Opportunities'),
        ('sale.order', '07_sales_orders.csv', 'Sales Orders'),
        ('sale.order.line', '08_order_lines.csv', 'Order Lines'),
        ('account.move', '09_invoices.csv', 'Invoices'),
        ('account.move.line', '10_invoice_lines.csv', 'Invoice Lines'),
        ('account.payment', '11_payments.csv', 'Payments'),
    ]
    
    print("="*70)
    print("Starting CSV Import")
    print("="*70 + "\n")
    
    success_count = 0
    for model, filename, description in imports:
        csv_file = os.path.join(CSV_DIR, filename)
        
        # Special handling for order lines
        transform_fn = None
        if filename == '08_order_lines.csv':
            transform_fn = transform_order_lines
        
        if import_csv(models, uid, model, csv_file, description, transform_fn):
            success_count += 1
        time.sleep(1)  # Brief pause between imports
    
    print("="*70)
    print(f"Import Complete: {success_count}/{len(imports)} successful")
    print("="*70)
    
    # Verify
    verify_import(models, uid)
    
    print("="*70)
    print("Import process finished!")
    print("Run verify_data.py for detailed verification report.")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
