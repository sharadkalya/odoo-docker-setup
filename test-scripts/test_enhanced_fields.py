#!/usr/bin/env python3
"""
Quick test to generate a small batch with enhanced sale.order.line fields
"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'odoo_db'
username = 'admin@test.com'
password = 'password'

print("=" * 80)
print("TESTING ENHANCED SALE ORDER LINE GENERATION")
print("=" * 80)

# Authenticate
print("\n🔐 Authenticating...")
common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

if not uid:
    print("❌ Authentication failed!")
    exit(1)

models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
print("✅ Authenticated successfully\n")

# Create a small test batch
print("📦 Creating test wizard with 'small' profile (50 orders)...")
wizard_id = models.execute_kw(
    db, uid, password,
    'bulk.data.populator', 'create',
    [{
        'profile': 'custom',
        'partner_count': 20,
        'lead_count': 0,
        'sale_order_count': 50,
        'purchase_order_count': 0,
        'invoice_count': 0,
        'user_count': 5,
    }]
)

print(f"✅ Wizard created with ID: {wizard_id}\n")

# Execute population
print("🚀 Generating test data...")
print("-" * 80)

try:
    models.execute_kw(
        db, uid, password,
        'bulk.data.populator', 'action_run_population',
        [[wizard_id]]
    )
    print("-" * 80)
    print("✅ Data generation completed!\n")
    
    # Quick verification
    print("📊 Verification of newly generated data:")
    print("-" * 80)
    
    # Get the most recent order lines
    lines = models.execute_kw(db, uid, password, 'sale.order.line', 'search_read',
        [[]],
        {
            'fields': ['product_id', 'product_uom_qty', 'price_unit', 'discount', 
                      'customer_lead', 'tax_id', 'name', 'sequence'],
            'order': 'id desc',
            'limit': 10
        })
    
    print(f"\n✅ Found {len(lines)} recent lines. Showing sample:\n")
    
    for i, line in enumerate(lines[:3], 1):
        print(f"Line {i}:")
        print(f"  Product:      {line['product_id'][1] if line.get('product_id') else 'N/A'}")
        print(f"  Qty:          {line.get('product_uom_qty', 0):.2f}")
        print(f"  Price:        ${line.get('price_unit', 0):.2f}")
        print(f"  Discount:     {line.get('discount', 0):.1f}%")
        print(f"  Lead Time:    {line.get('customer_lead', 0)} days")
        print(f"  Has Taxes:    {'Yes' if line.get('tax_id') else 'No'}")
        print(f"  Sequence:     {line.get('sequence', 0)}")
        print()
    
    # Check discount distribution
    discount_count = sum(1 for line in lines if line.get('discount', 0) > 0)
    print(f"📊 Discount Statistics (sample of {len(lines)}):")
    print(f"   Lines with discount: {discount_count}/{len(lines)} ({discount_count/len(lines)*100:.1f}%)")
    
    # Check lead times
    lead_times = [line.get('customer_lead', 0) for line in lines]
    unique_leads = set(lead_times)
    print(f"\n📊 Delivery Lead Times Found: {sorted(unique_leads)} days")
    
    print("\n" + "=" * 80)
    print("✅ TEST COMPLETED - Check results above")
    print("=" * 80)
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
