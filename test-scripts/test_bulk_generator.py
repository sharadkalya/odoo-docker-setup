#!/usr/bin/env python3
"""
Test bulk data generator with 100 records per module
"""
import xmlrpc.client
import time

# Connection details
url = 'http://localhost:8069'
db = 'odoo_db'
username = 'admin@test.com'
password = 'password'

# Authenticate
print("🔐 Authenticating...")
common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

if not uid:
    print("❌ Authentication failed!")
    exit(1)

models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

print("✅ Authenticated successfully\n")
print("=" * 70)
print("TESTING BULK DATA GENERATOR - 100 RECORDS PER MODULE")
print("=" * 70)

# Get initial counts
print("\n📊 Initial Data Counts:")
initial_users = models.execute_kw(db, uid, password, 'res.users', 'search_count', 
    [[('share', '=', False), ('active', '=', True)]])
initial_partners = models.execute_kw(db, uid, password, 'res.partner', 'search_count', 
    [[('customer_rank', '>', 0)]])
initial_suppliers = models.execute_kw(db, uid, password, 'res.partner', 'search_count', 
    [[('supplier_rank', '>', 0)]])
initial_leads = models.execute_kw(db, uid, password, 'crm.lead', 'search_count', [[]])
initial_sales = models.execute_kw(db, uid, password, 'sale.order', 'search_count', [[]])
initial_purchases = models.execute_kw(db, uid, password, 'purchase.order', 'search_count', [[]])
initial_invoices = models.execute_kw(db, uid, password, 'account.move', 'search_count', 
    [[('move_type', 'in', ['out_invoice', 'in_invoice'])]])
initial_payments = models.execute_kw(db, uid, password, 'account.payment', 'search_count', [[]])

print(f"  Sales Users:     {initial_users:>6,}")
print(f"  Customers:       {initial_partners:>6,}")
print(f"  Suppliers:       {initial_suppliers:>6,}")
print(f"  CRM Leads:       {initial_leads:>6,}")
print(f"  Sales Orders:    {initial_sales:>6,}")
print(f"  Purchase Orders: {initial_purchases:>6,}")
print(f"  Invoices:        {initial_invoices:>6,}")
print(f"  Payments:        {initial_payments:>6,}")

# Test generation
print("\n🚀 Starting Test Generation (100 records each)...")
print("=" * 70)

start_time = time.time()

try:
    # Create populator wizard
    wizard_id = models.execute_kw(db, uid, password, 'bulk.data.populator', 'create', [{
        'profile': 'custom',
        'user_count': 10,
        'partner_count': 100,
        'lead_count': 100,
        'sale_order_count': 100,
        'purchase_order_count': 100,
        'invoice_count': 100,
        'payment_ratio': 0.6,
    }])
    
    print(f"✅ Created wizard (ID: {wizard_id})")
    print("⏳ Running bulk population...")
    
    # Run generation
    models.execute_kw(db, uid, password, 'bulk.data.populator', 'action_run_population', [[wizard_id]])
    
    elapsed = time.time() - start_time
    print(f"\n✅ Generation completed in {elapsed:.1f} seconds")
    
except Exception as e:
    print(f"\n❌ Generation failed: {e}")
    exit(1)

# Get final counts
print("\n📊 Final Data Counts:")
final_users = models.execute_kw(db, uid, password, 'res.users', 'search_count', 
    [[('share', '=', False), ('active', '=', True)]])
final_partners = models.execute_kw(db, uid, password, 'res.partner', 'search_count', 
    [[('customer_rank', '>', 0)]])
final_suppliers = models.execute_kw(db, uid, password, 'res.partner', 'search_count', 
    [[('supplier_rank', '>', 0)]])
final_leads = models.execute_kw(db, uid, password, 'crm.lead', 'search_count', [[]])
final_sales = models.execute_kw(db, uid, password, 'sale.order', 'search_count', [[]])
final_purchases = models.execute_kw(db, uid, password, 'purchase.order', 'search_count', [[]])
final_invoices = models.execute_kw(db, uid, password, 'account.move', 'search_count', 
    [[('move_type', 'in', ['out_invoice', 'in_invoice'])]])
final_payments = models.execute_kw(db, uid, password, 'account.payment', 'search_count', [[]])

print(f"  Sales Users:     {final_users:>6,} (+{final_users - initial_users})")
print(f"  Customers:       {final_partners:>6,} (+{final_partners - initial_partners})")
print(f"  Suppliers:       {final_suppliers:>6,} (+{final_suppliers - initial_suppliers})")
print(f"  CRM Leads:       {final_leads:>6,} (+{final_leads - initial_leads})")
print(f"  Sales Orders:    {final_sales:>6,} (+{final_sales - initial_sales})")
print(f"  Purchase Orders: {final_purchases:>6,} (+{final_purchases - initial_purchases})")
print(f"  Invoices:        {final_invoices:>6,} (+{final_invoices - initial_invoices})")
print(f"  Payments:        {final_payments:>6,} (+{final_payments - initial_payments})")

# Validation
print("\n🔍 Validation:")
success = True

expected = {
    'users': (initial_users + 10, final_users),
    'partners': (initial_partners + 70, final_partners),  # ~70 customers
    'suppliers': (initial_suppliers + 30, final_suppliers),  # ~30 suppliers
    'leads': (initial_leads + 100, final_leads),
    'sales': (initial_sales + 100, final_sales),
    'purchases': (initial_purchases + 100, final_purchases),
    'invoices': (initial_invoices + 100, final_invoices),
    'payments': (initial_payments + 30, final_payments),  # ~60% of ~50 posted invoices
}

for name, (expected_val, actual_val) in expected.items():
    diff = abs(actual_val - expected_val)
    tolerance = 10 if name != 'payments' else 20  # Higher tolerance for payments
    if diff <= tolerance:
        print(f"  ✅ {name}: {actual_val} (expected ~{expected_val})")
    else:
        print(f"  ⚠️  {name}: {actual_val} (expected ~{expected_val}) - variance: {diff}")
        success = False

if success:
    print("\n" + "=" * 70)
    print("🎉 TEST PASSED - All modules generated successfully!")
    print("=" * 70)
else:
    print("\n" + "=" * 70)
    print("⚠️  TEST COMPLETED WITH WARNINGS")
    print("=" * 70)
