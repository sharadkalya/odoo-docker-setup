#!/usr/bin/env python3
"""
Final verification that both issues are resolved
"""
import xmlrpc.client

url = 'http://localhost:8069'
db = 'odoo_db'
username = 'admin@test.com'
password = 'password'

print("🔐 Authenticating...")
common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

if not uid:
    print("❌ Authentication failed!")
    exit(1)

models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

print("✅ Authenticated successfully\n")
print("=" * 80)
print("VERIFICATION: Both Issues Resolved")
print("=" * 80)

# Issue 1: Check user distribution in sales orders
print("\n📊 ISSUE 1: Sales Order User Distribution")
print("-" * 80)

# Get all users
users = models.execute_kw(db, uid, password, 'res.users', 'search_read',
    [[('share', '=', False), ('active', '=', True)]],
    {'fields': ['id', 'partner_id']})

print(f"\n✅ Total active non-share users: {len(users)}")

# Get user names and their order counts
user_data = {}
for user in users:
    partner = models.execute_kw(db, uid, password, 'res.partner', 'read',
        [[user['partner_id'][0]]], {'fields': ['name']})[0]
    
    order_count = models.execute_kw(db, uid, password, 'sale.order', 'search_count',
        [[('user_id', '=', user['id'])]])
    
    user_data[partner['name']] = order_count

print("\n📈 Sales Orders per User:")
for name in sorted(user_data.keys(), key=lambda x: user_data[x], reverse=True)[:15]:
    count = user_data[name]
    bar = "█" * min(count // 20, 50)
    print(f"  {name:20s} │ {count:5d} │ {bar}")

unique_users_with_orders = sum(1 for count in user_data.values() if count > 0)
print(f"\n✅ Users with at least 1 order: {unique_users_with_orders}/{len(users)}")

if unique_users_with_orders > 1:
    print("✅ ISSUE 1 RESOLVED: Orders are distributed across multiple users")
else:
    print("❌ ISSUE 1 NOT RESOLVED: All orders still with one user")

# Issue 2: Check invoice payment status
print("\n" + "=" * 80)
print("📊 ISSUE 2: Invoice Payment Status")
print("-" * 80)

# Count invoices by payment state
payment_states = models.execute_kw(db, uid, password, 'account.move', 'read_group',
    [[('move_type', 'in', ['out_invoice', 'in_invoice'])]],
    {'fields': ['payment_state'], 'groupby': ['payment_state']})

print("\n💰 Invoice Payment States:")
total_invoices = 0
paid_invoices = 0

for state in payment_states:
    count = state['payment_state_count']
    total_invoices += count
    state_name = state['payment_state']
    
    if state_name == 'paid':
        paid_invoices = count
        symbol = "✅"
    elif state_name == 'partial':
        symbol = "⚡"
    else:
        symbol = "⏳"
    
    percentage = (count / sum(s['payment_state_count'] for s in payment_states)) * 100
    bar = "█" * int(percentage / 2)
    print(f"  {symbol} {state_name:15s} │ {count:5d} │ {percentage:5.1f}% │ {bar}")

print(f"\n📊 Summary:")
print(f"  Total Invoices:     {total_invoices:,}")
print(f"  Paid Invoices:      {paid_invoices:,}")
print(f"  Payment Ratio:      {(paid_invoices/total_invoices*100):.1f}%")

# Count actual payment records
payment_count = models.execute_kw(db, uid, password, 'account.payment', 'search_count', [[]])
print(f"  Payment Records:    {payment_count:,}")

if paid_invoices > 0 and payment_count > 0:
    print("\n✅ ISSUE 2 RESOLVED: Invoices show as paid with payment records")
else:
    print("\n❌ ISSUE 2 NOT RESOLVED: No paid invoices or payment records")

# Show sample paid invoice details
if paid_invoices > 0:
    print("\n📄 Sample Paid Invoices:")
    paid_invoice_sample = models.execute_kw(db, uid, password, 'account.move', 'search_read',
        [[('move_type', 'in', ['out_invoice', 'in_invoice']), ('payment_state', '=', 'paid')]],
        {'fields': ['name', 'partner_id', 'amount_total', 'amount_residual', 'invoice_date'], 'limit': 5})
    
    for inv in paid_invoice_sample:
        partner_name = inv['partner_id'][1] if inv['partner_id'] else 'Unknown'
        print(f"  • {inv['name']:20s} │ {partner_name[:30]:30s} │ ${inv['amount_total']:10.2f} │ Residual: ${inv['amount_residual']:.2f}")

print("\n" + "=" * 80)
print("VERIFICATION COMPLETE")
print("=" * 80)
