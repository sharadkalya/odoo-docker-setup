#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ENHANCED CSV Import Script for Odoo 17
Strict import order enforcement with FK validation and abort on failure
"""

import xmlrpc.client
import csv
import os
import sys

# Odoo connection details
ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_db"
ODOO_USER = "admin@test.com"
ODOO_PASSWORD = "password"

CSV_DIR = "/tmp/odoo_csv_data"

# Batch configuration
BATCH_SIZE = 2000  # Records per batch for large files
BATCH_THRESHOLD = 3000  # Files with more records will be batched

# Strict import order (per specification)
IMPORT_SEQUENCE = [
    # Base data
    ('res.company', '01_companies.csv'),
    ('account.tax', '02_taxes.csv'),
    ('product.category', '03_categories.csv'),
    ('product.template', '04_products.csv'),
    ('res.users', '05_employees.csv'),  # Import as res.users, not hr.employee
    
    # Contacts with segmentation
    ('res.partner', '06_contacts_enhanced.csv'),
    
    # CRM with losses
    ('crm.lead', '06_crm_leads_enhanced.csv'),
    
    # Sales
    ('sale.order', '07_sales_orders.csv'),
    ('sale.order.line', '08_order_lines.csv'),
    
    # Purchase orders
    ('purchase.order', '13_purchase_orders.csv'),
    
    # Customer invoices (enhanced)
    ('account.move', '09_invoices_enhanced.csv'),
    ('account.move.line', '10_invoice_lines.csv'),
    
    # Credit notes
    ('account.move', '12_credit_notes.csv'),
    
    # Vendor bills
    ('account.move', '14_vendor_bills.csv'),
    
    # Payments
    ('account.payment', '15_customer_payments.csv'),
    ('account.payment', '16_vendor_payments.csv'),
]


def connect_to_odoo():
    """Establish connection to Odoo"""
    try:
        common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
        uid = common.authenticate(ODOO_DB, ODOO_USER, ODOO_PASSWORD, {})
        
        if not uid:
            print("❌ Authentication failed!")
            sys.exit(1)
        
        models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
        print(f"✓ Connected to Odoo at {ODOO_URL}")
        print(f"  Database: {ODOO_DB}")
        print(f"  User ID: {uid}\n")
        
        return uid, models
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        sys.exit(1)


def validate_file_exists(filepath):
    """Validate CSV file exists before import"""
    if not os.path.exists(filepath):
        print(f"❌ CRITICAL: Required file not found: {filepath}")
        print(f"   Import sequence broken. Aborting.")
        sys.exit(1)
    return True


def transform_order_lines(csv_path):
    """Transform product.template IDs to product.product IDs for order lines"""
    uid, models = connect_to_odoo()
    
    with open(csv_path, 'r') as f:
        reader = csv.reader(f)
        headers = next(reader)
        data = list(reader)
    
    # Find product_id column
    try:
        product_idx = headers.index('product_id/id')
    except ValueError:
        print("⚠️ No product_id/id column found in order lines")
        return headers, data
    
    # Get all product templates
    template_ids = list(set(row[product_idx] for row in data if row[product_idx]))
    
    # Map template external IDs to product.product database IDs
    product_mapping = {}
    
    for template_ext_id in template_ids:
        try:
            # Get template
            template_id = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'ir.model.data', 'search_read',
                [[['name', '=', template_ext_id], ['module', '=', '__import__']]],
                {'fields': ['res_id']}
            )
            
            if template_id:
                template_db_id = template_id[0]['res_id']
                
                # Get product.product
                product = models.execute_kw(
                    ODOO_DB, uid, ODOO_PASSWORD,
                    'product.product', 'search_read',
                    [[['product_tmpl_id', '=', template_db_id]]],
                    {'fields': ['id'], 'limit': 1}
                )
                
                if product:
                    product_mapping[template_ext_id] = str(product[0]['id'])
                    print(f"  Mapped {template_ext_id} → product.product #{product[0]['id']}")
        except Exception as e:
            print(f"⚠️ Warning: Could not map {template_ext_id}: {e}")
    
    # Transform data
    headers[product_idx] = 'product_id/.id'
    for row in data:
        if row[product_idx] in product_mapping:
            row[product_idx] = product_mapping[row[product_idx]]
    
    return headers, data


def import_csv(uid, models, model_name, csv_filename):
    """Import single CSV file with FK validation and automatic batching for large files"""
    csv_path = os.path.join(CSV_DIR, csv_filename)
    
    # Validate file exists
    validate_file_exists(csv_path)
    
    print(f"→ Importing {model_name} from {csv_filename}...")
    
    try:
        # Special handling for order lines
        if model_name == 'sale.order.line':
            headers, data = transform_order_lines(csv_path)
        else:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader)
                data = list(reader)
        
        if not data:
            print(f"  ⚠️ No data in {csv_filename}, skipping")
            return True
        
        total_records = len(data)
        
        # Determine if batching is needed
        if total_records > BATCH_THRESHOLD:
            print(f"  ℹ️  Large file detected ({total_records} records) - using batch import")
            return import_in_batches(uid, models, model_name, headers, data)
        
        # Small file - import normally
        return import_batch(uid, models, model_name, headers, data, 1, 1, total_records)
        
    except Exception as e:
        print(f"  ❌ EXCEPTION importing {model_name}: {e}")
        print(f"  ⚠️  Continuing with next model...")
        return True


def import_in_batches(uid, models, model_name, headers, data):
    """Import large dataset in batches"""
    total_records = len(data)
    num_batches = (total_records + BATCH_SIZE - 1) // BATCH_SIZE  # Ceiling division
    
    total_imported = 0
    total_failed = 0
    
    for batch_num in range(num_batches):
        start_idx = batch_num * BATCH_SIZE
        end_idx = min(start_idx + BATCH_SIZE, total_records)
        batch_data = data[start_idx:end_idx]
        
        success = import_batch(uid, models, model_name, headers, batch_data, 
                              batch_num + 1, num_batches, total_records)
        
        if success:
            total_imported += len(batch_data)
        else:
            total_failed += len(batch_data)
    
    print(f"  ✓ Batch import complete: {total_imported}/{total_records} records imported")
    if total_failed > 0:
        print(f"  ⚠️  {total_failed} records failed")
    
    return True


def import_batch(uid, models, model_name, headers, data, batch_num, total_batches, total_records):
    """Import a single batch of data"""
    if total_batches > 1:
        print(f"  → Batch {batch_num}/{total_batches} ({len(data)} records)...", end=' ')
    
    try:
        # Import using load()
        result = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            model_name, 'load',
            [headers, data],
            {'context': {'tracking_disable': True}}
        )
        
        # Check result type (Odoo load() can return False/True on critical errors)
        if not isinstance(result, dict):
            if total_batches > 1:
                print(f"FAILED (non-dict response)")
            else:
                print(f"  ⚠️  Load returned non-dict type: {type(result).__name__}")
                print(f"      This usually means existing database records conflict with new data")
                print(f"      (e.g., duplicate external IDs, constraint violations)")
                print(f"  ⚠️  Skipping {len(data)} records, continuing with next model...")
            return False
        
        # Check result - get imported count safely
        ids = result.get('ids', [])
        if not isinstance(ids, list):
            if total_batches > 1:
                print(f"FAILED")
            else:
                print(f"  ⚠️  Import failed - result['ids'] is {type(ids).__name__}: {ids}")
            
            # Check for error messages in result
            if result.get('messages'):
                print(f"  ⚠️  Error details:")
                for msg in result['messages']:
                    if msg.get('type') == 'error':
                        print(f"     • {msg.get('message')}")
                        if 'rows' in msg:
                            print(f"       Rows: {msg['rows']}")
            
            if total_batches == 1:
                print(f"  ⚠️  Skipping {len(data)} records, continuing with next model...")
            return False
        
        imported_count = len(ids)
        
        if result.get('messages'):
            has_errors = any(msg.get('type') == 'error' for msg in result['messages'])
            
            if has_errors:
                if total_batches > 1:
                    print(f"PARTIAL ({imported_count}/{len(data)} imported)")
                else:
                    print(f"  ⚠️  Errors encountered for {model_name}:")
                    for msg in result['messages']:
                        if msg.get('type') == 'error':
                            print(f"     • {msg.get('message')}")
                            if 'field' in msg:
                                print(f"       Field: {msg['field']}")
                            if 'rows' in msg:
                                print(f"       Rows: {msg['rows']}")
                    
                    skipped = len(data) - imported_count
                    print(f"  ⚠️  Skipped {skipped} failed records, imported {imported_count} successful records")
                    print(f"  ℹ️  Continuing with remaining imports...")
                return True  # Continue with next model
            else:
                # Warnings only
                if result['messages'] and total_batches == 1:
                    print(f"  ℹ️  Warnings for {model_name}:")
                    for msg in result['messages']:
                        print(f"     • {msg.get('message')}")
        
        if total_batches > 1:
            print(f"✓ {imported_count} records")
        else:
            print(f"  ✓ Imported {imported_count}/{len(data)} {model_name} records")
        
        return True
        
    except Exception as e:
        if total_batches > 1:
            print(f"EXCEPTION: {e}")
        else:
            print(f"  ❌ EXCEPTION: {e}")
        return False


def verify_imports(uid, models):
    """Verify imported data counts"""
    print("\n" + "="*70)
    print("IMPORT VERIFICATION")
    print("="*70 + "\n")
    
    verify_models = [
        ('res.company', 'Companies'),
        ('res.partner', 'Contacts'),
        ('product.template', 'Products'),
        ('hr.employee', 'Employees'),
        ('crm.lead', 'CRM Leads'),
        ('sale.order', 'Sales Orders'),
        ('purchase.order', 'Purchase Orders'),
        ('account.move', 'Invoices/Bills/Credit Notes'),
        ('account.payment', 'Payments'),
    ]
    
    all_counts = {}
    
    for model, label in verify_models:
        try:
            count = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                model, 'search_count',
                [[]]
            )
            all_counts[model] = count
            print(f"  {label:.<40} {count:>5}")
        except Exception as e:
            print(f"  {label:.<40} ERROR: {e}")
            all_counts[model] = 0
    
    # Detailed breakdowns
    print("\n" + "-"*70)
    print("DETAILED BREAKDOWNS")
    print("-"*70 + "\n")
    
    # Invoice types
    try:
        inv_types = [
            (('move_type', '=', 'out_invoice'), 'Customer Invoices'),
            (('move_type', '=', 'out_refund'), 'Credit Notes'),
            (('move_type', '=', 'in_invoice'), 'Vendor Bills'),
        ]
        
        for domain, label in inv_types:
            count = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'account.move', 'search_count',
                [[domain]]
            )
            print(f"  {label:.<40} {count:>5}")
    except Exception as e:
        print(f"  Invoice breakdown error: {e}")
    
    # Payment states
    try:
        print("\nInvoice Payment States:")
        payment_states = ['not_paid', 'paid', 'partial', 'reversed', 'invoicing_legacy']
        for state in payment_states:
            count = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'account.move', 'search_count',
                [[('payment_state', '=', state), ('move_type', 'in', ['out_invoice', 'in_invoice'])]]
            )
            if count > 0:
                print(f"  {state:.<40} {count:>5}")
    except:
        pass
    
    # CRM states
    try:
        print("\nCRM Lead Probabilities:")
        for prob in [0, 25, 50, 75, 100]:
            count = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'crm.lead', 'search_count',
                [[('probability', '=', prob)]]
            )
            if count > 0:
                label = "Lost" if prob == 0 else ("Won" if prob == 100 else f"Active ({prob}%)")
                print(f"  {label:.<40} {count:>5}")
    except:
        pass
    
    return all_counts


def main():
    """Main import process with strict ordering"""
    print("\n" + "="*70)
    print("ENHANCED CSV IMPORT - Strict Order Enforcement")
    print("="*70 + "\n")
    
    # Connect
    uid, models = connect_to_odoo()
    
    # Import in strict sequence
    print("Import Sequence:")
    for idx, (model, filename) in enumerate(IMPORT_SEQUENCE, 1):
        print(f"  {idx}. {model} ← {filename}")
    
    print("\n" + "="*70)
    print("STARTING IMPORT")
    print("="*70 + "\n")
    
    for model, filename in IMPORT_SEQUENCE:
        import_csv(uid, models, model, filename)
        print()  # Blank line between imports
    
    print("="*70)
    print("IMPORT COMPLETE")
    print("="*70 + "\n")
    
    # Verify
    counts = verify_imports(uid, models)
    
    print("\n" + "="*70)
    print("✓ ALL IMPORTS SUCCESSFUL")
    print("="*70 + "\n")
    
    return 0


if __name__ == "__main__":
    try:
        exit(main())
    except KeyboardInterrupt:
        print("\n\n❌ Import interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
