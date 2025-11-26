#!/usr/bin/env python3
"""
Verify sale.order.line data generation with comprehensive field validation
"""
import xmlrpc.client
from datetime import datetime

# Connection details
url = 'http://localhost:8069'
db = 'odoo_db'
username = 'admin@test.com'
password = 'password'

print("=" * 80)
print("SALE ORDER LINE DATA VERIFICATION")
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

# Check if bulk_data_populator is installed
print("📦 Checking bulk_data_populator module...")
module = models.execute_kw(db, uid, password, 'ir.module.module', 'search_read',
    [[('name', '=', 'bulk_data_populator')]],
    {'fields': ['state'], 'limit': 1})

if not module or module[0]['state'] != 'installed':
    print("❌ bulk_data_populator module is not installed!")
    print("   Please install it first from Apps menu")
    exit(1)

print("✅ Module is installed\n")

# Get sale order counts
print("=" * 80)
print("SALES ORDER STATISTICS")
print("=" * 80)

total_orders = models.execute_kw(db, uid, password, 'sale.order', 'search_count', [[]])
print(f"\n📊 Total Sales Orders: {total_orders:,}")

if total_orders == 0:
    print("⚠️  No sales orders found. Running data generation...")
    print("\nPlease run: python3 test-scripts/run_populator.py 8069 odoo_db")
    exit(0)

# Get sale order line counts and data
print("\n" + "=" * 80)
print("SALE ORDER LINE ANALYSIS")
print("=" * 80)

total_lines = models.execute_kw(db, uid, password, 'sale.order.line', 'search_count', [[]])
print(f"\n📊 Total Sale Order Lines: {total_lines:,}")
print(f"📊 Average Lines per Order: {total_lines/total_orders:.2f}")

# Sample detailed analysis of lines
print("\n" + "-" * 80)
print("FIELD COMPLETENESS CHECK (Sample of 50 lines)")
print("-" * 80)

lines = models.execute_kw(db, uid, password, 'sale.order.line', 'search_read',
    [[]],
    {
        'fields': [
            'order_id', 'product_id', 'name', 'product_uom_qty', 'product_uom',
            'price_unit', 'discount', 'tax_id', 'customer_lead', 'sequence',
            'price_subtotal', 'create_date', 'write_date'
        ],
        'limit': 50
    })

if not lines:
    print("❌ No sale order lines found!")
    exit(1)

# Field completeness statistics
field_stats = {
    'product_id': 0,
    'name': 0,
    'product_uom_qty': 0,
    'product_uom': 0,
    'price_unit': 0,
    'discount': 0,
    'tax_id': 0,
    'customer_lead': 0,
    'sequence': 0,
}

discount_values = []
qty_values = []
price_values = []
lead_times = []

for line in lines:
    if line.get('product_id'):
        field_stats['product_id'] += 1
    if line.get('name'):
        field_stats['name'] += 1
    if line.get('product_uom_qty'):
        field_stats['product_uom_qty'] += 1
        qty_values.append(line['product_uom_qty'])
    if line.get('product_uom'):
        field_stats['product_uom'] += 1
    if line.get('price_unit'):
        field_stats['price_unit'] += 1
        price_values.append(line['price_unit'])
    if 'discount' in line:  # Check field exists, even if value is 0
        field_stats['discount'] += 1
        discount_values.append(line.get('discount', 0))
    if line.get('tax_id'):
        field_stats['tax_id'] += 1
    if 'customer_lead' in line:
        field_stats['customer_lead'] += 1
        lead_times.append(line.get('customer_lead', 0))
    if 'sequence' in line:
        field_stats['sequence'] += 1

print(f"\n{'Field Name':<20} {'Populated':<12} {'Percentage':<12} {'Status'}")
print("-" * 80)

for field, count in field_stats.items():
    percentage = (count / len(lines)) * 100
    status = "✅" if percentage >= 95 else "⚠️" if percentage >= 50 else "❌"
    print(f"{field:<20} {count:>4}/{len(lines):<5} {percentage:>6.1f}%      {status}")

# Data distribution analysis
print("\n" + "-" * 80)
print("DATA DISTRIBUTION ANALYSIS")
print("-" * 80)

if discount_values:
    print(f"\n💰 Discount Distribution:")
    print(f"   Min:     {min(discount_values):.1f}%")
    print(f"   Max:     {max(discount_values):.1f}%")
    print(f"   Average: {sum(discount_values)/len(discount_values):.1f}%")
    
    # Count discounts
    zero_discount = sum(1 for d in discount_values if d == 0)
    print(f"   Zero discount: {zero_discount}/{len(discount_values)} ({zero_discount/len(discount_values)*100:.1f}%)")

if qty_values:
    print(f"\n📦 Quantity Distribution:")
    print(f"   Min:     {min(qty_values):.2f}")
    print(f"   Max:     {max(qty_values):.2f}")
    print(f"   Average: {sum(qty_values)/len(qty_values):.2f}")

if price_values:
    print(f"\n💵 Price Distribution:")
    print(f"   Min:     ${min(price_values):.2f}")
    print(f"   Max:     ${max(price_values):.2f}")
    print(f"   Average: ${sum(price_values)/len(price_values):.2f}")

if lead_times:
    print(f"\n🚚 Delivery Lead Time Distribution:")
    print(f"   Min:     {min(lead_times)} days")
    print(f"   Max:     {max(lead_times)} days")
    print(f"   Average: {sum(lead_times)/len(lead_times):.1f} days")

# Check timestamp distribution (0-180 days)
print("\n" + "-" * 80)
print("TIMESTAMP DISTRIBUTION (Target: 0-180 days)")
print("-" * 80)

lines_with_dates = models.execute_kw(db, uid, password, 'sale.order.line', 'search_read',
    [[]],
    {'fields': ['create_date', 'write_date'], 'limit': 100})

if lines_with_dates:
    from datetime import datetime, timedelta
    now = datetime.now()
    
    date_ranges = {
        '0-30 days': 0,
        '31-60 days': 0,
        '61-90 days': 0,
        '91-120 days': 0,
        '121-150 days': 0,
        '151-180 days': 0,
        '180+ days': 0,
    }
    
    for line in lines_with_dates:
        if line.get('create_date'):
            # Parse the date string
            create_date_str = line['create_date']
            create_date = datetime.strptime(create_date_str, '%Y-%m-%d %H:%M:%S')
            days_ago = (now - create_date).days
            
            if days_ago <= 30:
                date_ranges['0-30 days'] += 1
            elif days_ago <= 60:
                date_ranges['31-60 days'] += 1
            elif days_ago <= 90:
                date_ranges['61-90 days'] += 1
            elif days_ago <= 120:
                date_ranges['91-120 days'] += 1
            elif days_ago <= 150:
                date_ranges['121-150 days'] += 1
            elif days_ago <= 180:
                date_ranges['151-180 days'] += 1
            else:
                date_ranges['180+ days'] += 1
    
    print(f"\n📅 Creation Date Distribution (sample of 100):")
    for range_name, count in date_ranges.items():
        percentage = (count / len(lines_with_dates)) * 100 if lines_with_dates else 0
        bar = "█" * int(percentage / 2)
        status = "✅" if range_name != '180+ days' or count == 0 else "⚠️"
        print(f"   {status} {range_name:<15} │ {count:>3} │ {percentage:>5.1f}% │ {bar}")

# Relational integrity checks
print("\n" + "=" * 80)
print("RELATIONAL INTEGRITY CHECKS")
print("=" * 80)

# Check sale.order.line -> sale.order link
orphaned_lines = models.execute_kw(db, uid, password, 'sale.order.line', 'search_count',
    [[('order_id', '=', False)]])
print(f"\n🔗 Order Link:       {total_lines - orphaned_lines}/{total_lines} lines linked")
if orphaned_lines > 0:
    print(f"   ⚠️  {orphaned_lines} orphaned lines found!")
else:
    print(f"   ✅ All lines properly linked to orders")

# Check product links
lines_without_product = models.execute_kw(db, uid, password, 'sale.order.line', 'search_count',
    [[('product_id', '=', False)]])
print(f"\n🔗 Product Link:     {total_lines - lines_without_product}/{total_lines} lines have products")
if lines_without_product > 0:
    print(f"   ⚠️  {lines_without_product} lines without products!")
else:
    print(f"   ✅ All lines linked to products")

# Sample detailed view
print("\n" + "=" * 80)
print("SAMPLE RECORDS (First 3 lines)")
print("=" * 80)

sample_lines = models.execute_kw(db, uid, password, 'sale.order.line', 'search_read',
    [[]],
    {
        'fields': [
            'id', 'order_id', 'product_id', 'name', 'product_uom_qty',
            'price_unit', 'discount', 'price_subtotal', 'create_date'
        ],
        'limit': 3
    })

for i, line in enumerate(sample_lines, 1):
    print(f"\n📋 Line {i}:")
    print(f"   ID:          {line['id']}")
    print(f"   Order:       {line['order_id'][1] if line.get('order_id') else 'N/A'}")
    print(f"   Product:     {line['product_id'][1] if line.get('product_id') else 'N/A'}")
    print(f"   Description: {line.get('name', 'N/A')[:60]}")
    print(f"   Quantity:    {line.get('product_uom_qty', 0):.2f}")
    print(f"   Price:       ${line.get('price_unit', 0):.2f}")
    print(f"   Discount:    {line.get('discount', 0):.1f}%")
    print(f"   Subtotal:    ${line.get('price_subtotal', 0):.2f}")
    print(f"   Created:     {line.get('create_date', 'N/A')}")

# Final summary
print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)

checks = []
checks.append(("Total Lines Generated", total_lines > 0))
checks.append(("All Fields Populated", all(v/len(lines)*100 >= 95 for v in field_stats.values())))
checks.append(("Relational Integrity", orphaned_lines == 0 and lines_without_product == 0))
checks.append(("Date Range (0-180 days)", date_ranges.get('180+ days', 0) < len(lines_with_dates) * 0.1))
checks.append(("Realistic Discounts", len([d for d in discount_values if 0 <= d <= 30]) == len(discount_values)))

print()
for check_name, passed in checks:
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}  {check_name}")

all_passed = all(passed for _, passed in checks)
print("\n" + "=" * 80)
if all_passed:
    print("🎉 ALL CHECKS PASSED - Sale Order Line data is properly generated!")
else:
    print("⚠️  SOME CHECKS FAILED - Review the details above")
print("=" * 80)
