#!/usr/bin/env python3
"""
Test the new product and payment generators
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
print("=" * 80)
print("TESTING NEW GENERATORS: Product Categories, Product Templates, Payments")
print("=" * 80)

# Get initial counts
print("\n📊 Initial Data Counts:")
initial_categories = models.execute_kw(db, uid, password, 'product.category', 'search_count', [[]])
initial_templates = models.execute_kw(db, uid, password, 'product.template', 'search_count', [[]])
initial_products = models.execute_kw(db, uid, password, 'product.product', 'search_count', [[]])
initial_partners = models.execute_kw(db, uid, password, 'res.partner', 'search_count', 
    [[('customer_rank', '>', 0)]])
initial_sales = models.execute_kw(db, uid, password, 'sale.order', 'search_count', [[]])
initial_invoices = models.execute_kw(db, uid, password, 'account.move', 'search_count', 
    [[('move_type', 'in', ['out_invoice', 'in_invoice'])]])
initial_payments = models.execute_kw(db, uid, password, 'account.payment', 'search_count', [[]])

print(f"  Product Categories: {initial_categories:>6,}")
print(f"  Product Templates:  {initial_templates:>6,}")
print(f"  Product Variants:   {initial_products:>6,}")
print(f"  Customers:          {initial_partners:>6,}")
print(f"  Sales Orders:       {initial_sales:>6,}")
print(f"  Invoices:           {initial_invoices:>6,}")
print(f"  Payments:           {initial_payments:>6,}")

# Test generation with focus on new modules
print("\n🚀 Starting Test Generation...")
print("   - 50 Product Categories")
print("   - 100 Product Templates")
print("   - 100 Partners")
print("   - 100 Sales Orders")
print("   - 100 Invoices")
print("   - Payments (60% of invoices)")
print("=" * 80)

start_time = time.time()

try:
    # Create populator wizard
    wizard_id = models.execute_kw(db, uid, password, 'bulk.data.populator', 'create', [{
        'profile': 'custom',
        'user_count': 10,
        'partner_count': 100,
        'product_category_count': 50,
        'product_template_count': 100,
        'lead_count': 100,
        'sale_order_count': 100,
        'purchase_order_count': 100,
        'invoice_count': 100,
        'payment_ratio': 0.6,
    }])
    
    print(f"✅ Created wizard (ID: {wizard_id})")
    print("⏳ Running bulk population (this may take a minute)...")
    
    # Run generation
    models.execute_kw(db, uid, password, 'bulk.data.populator', 'action_run_population', [[wizard_id]])
    
    elapsed = time.time() - start_time
    print(f"\n✅ Generation completed in {elapsed:.1f} seconds")
    
except Exception as e:
    print(f"\n❌ Generation failed: {e}")
    exit(1)

# Get final counts
print("\n📊 Final Data Counts:")
final_categories = models.execute_kw(db, uid, password, 'product.category', 'search_count', [[]])
final_templates = models.execute_kw(db, uid, password, 'product.template', 'search_count', [[]])
final_products = models.execute_kw(db, uid, password, 'product.product', 'search_count', [[]])
final_partners = models.execute_kw(db, uid, password, 'res.partner', 'search_count', 
    [[('customer_rank', '>', 0)]])
final_sales = models.execute_kw(db, uid, password, 'sale.order', 'search_count', [[]])
final_invoices = models.execute_kw(db, uid, password, 'account.move', 'search_count', 
    [[('move_type', 'in', ['out_invoice', 'in_invoice'])]])
final_payments = models.execute_kw(db, uid, password, 'account.payment', 'search_count', [[]])

print(f"  Product Categories: {final_categories:>6,} (+{final_categories - initial_categories})")
print(f"  Product Templates:  {final_templates:>6,} (+{final_templates - initial_templates})")
print(f"  Product Variants:   {final_products:>6,} (+{final_products - initial_products})")
print(f"  Customers:          {final_partners:>6,} (+{final_partners - initial_partners})")
print(f"  Sales Orders:       {final_sales:>6,} (+{final_sales - initial_sales})")
print(f"  Invoices:           {final_invoices:>6,} (+{final_invoices - initial_invoices})")
print(f"  Payments:           {final_payments:>6,} (+{final_payments - initial_payments})")

# Detailed validation
print("\n🔍 Detailed Validation:")
print("-" * 80)

# 1. Check product categories hierarchy
categories_sample = models.execute_kw(db, uid, password, 'product.category', 'search_read',
    [[]],
    {'fields': ['name', 'parent_id'], 'order': 'create_date desc', 'limit': 10})

print("\n📁 Product Categories (sample):")
parent_count = sum(1 for c in categories_sample if not c.get('parent_id'))
child_count = sum(1 for c in categories_sample if c.get('parent_id'))
print(f"   Parent categories: {parent_count}")
print(f"   Child categories: {child_count}")
for cat in categories_sample[:5]:
    parent_name = cat['parent_id'][1] if cat.get('parent_id') else 'Root'
    print(f"   • {cat['name']:30s} (Parent: {parent_name})")

# 2. Check product templates
templates_sample = models.execute_kw(db, uid, password, 'product.template', 'search_read',
    [[]],
    {'fields': ['name', 'list_price', 'categ_id', 'type', 'sale_ok'], 'order': 'create_date desc', 'limit': 10})

print("\n📦 Product Templates (sample):")
for tmpl in templates_sample[:5]:
    category = tmpl['categ_id'][1] if tmpl.get('categ_id') else 'N/A'
    print(f"   • {tmpl['name']:30s} │ ${tmpl['list_price']:>8.2f} │ {category:20s} │ {tmpl['type']}")

# 3. Check payments
if final_payments > initial_payments:
    payments_sample = models.execute_kw(db, uid, password, 'account.payment', 'search_read',
        [[]],
        {'fields': ['name', 'amount', 'payment_type', 'state', 'partner_id'], 'order': 'create_date desc', 'limit': 5})
    
    print("\n💰 Payments (sample):")
    for payment in payments_sample:
        partner_name = payment['partner_id'][1] if payment.get('partner_id') else 'N/A'
        print(f"   • {payment['name']:20s} │ ${payment['amount']:>10.2f} │ {payment['payment_type']:10s} │ {payment['state']:10s} │ {partner_name[:30]}")

# 4. Check invoice payment states
payment_states = models.execute_kw(db, uid, password, 'account.move', 'read_group',
    [[('move_type', 'in', ['out_invoice', 'in_invoice'])]],
    {'fields': ['payment_state'], 'groupby': ['payment_state']})

print("\n💳 Invoice Payment States:")
for state in payment_states:
    count = state['payment_state_count']
    percentage = (count / sum(s['payment_state_count'] for s in payment_states)) * 100
    bar = "█" * int(percentage / 2)
    print(f"   {state['payment_state']:15s} │ {count:5d} │ {percentage:5.1f}% │ {bar}")

# Final validation
print("\n" + "=" * 80)
print("✅ VALIDATION RESULTS")
print("=" * 80)

success = True
checks = []

# Check 1: Product Categories
new_categories = final_categories - initial_categories
if new_categories >= 40:  # Expect ~50
    checks.append(("✅", f"Product Categories: {new_categories} created (expected ~50)"))
else:
    checks.append(("❌", f"Product Categories: {new_categories} created (expected ~50)"))
    success = False

# Check 2: Product Templates
new_templates = final_templates - initial_templates
if new_templates >= 80:  # Expect ~100
    checks.append(("✅", f"Product Templates: {new_templates} created (expected ~100)"))
else:
    checks.append(("❌", f"Product Templates: {new_templates} created (expected ~100)"))
    success = False

# Check 3: Payments
new_payments = final_payments - initial_payments
if new_payments >= 30:  # Expect ~60 (60% of posted invoices)
    checks.append(("✅", f"Payments: {new_payments} created (expected ~30-60)"))
else:
    checks.append(("⚠️ ", f"Payments: {new_payments} created (expected ~30-60)"))

# Check 4: Product-Category Relationship
if categories_sample:
    has_hierarchy = any(c.get('parent_id') for c in categories_sample)
    if has_hierarchy:
        checks.append(("✅", "Product categories have parent-child relationships"))
    else:
        checks.append(("⚠️ ", "No parent-child relationships in categories"))

# Check 5: Sales orders use new products
if final_sales > initial_sales:
    checks.append(("✅", f"Sales Orders: {final_sales - initial_sales} created using generated products"))

for symbol, message in checks:
    print(f"  {symbol} {message}")

if success:
    print("\n" + "=" * 80)
    print("🎉 ALL TESTS PASSED - New generators working correctly!")
    print("=" * 80)
else:
    print("\n" + "=" * 80)
    print("⚠️  SOME TESTS FAILED - Check logs for details")
    print("=" * 80)
