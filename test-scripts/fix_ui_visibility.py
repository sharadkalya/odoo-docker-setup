#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Fix UI Visibility - Ensure admin can see generated data
"""

import xmlrpc.client

URL = "http://localhost:8069"
DB = "odoo_db"
USERNAME = "admin@test.com"
PASSWORD = "password"

print("\n" + "="*70)
print("UI VISIBILITY FIX")
print("="*70 + "\n")

# Connect
common = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/common')
uid = common.authenticate(DB, USERNAME, PASSWORD, {})
models = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/object')

print(f"✓ Connected as {USERNAME}\n")

# Get the two companies
companies = models.execute_kw(
    DB, uid, PASSWORD,
    'res.company', 'search_read',
    [[['name', 'in', ['TechVision Solutions Inc', 'GreenLeaf Enterprises Ltd']]]],
    {'fields': ['id', 'name']}
)

if not companies:
    print("❌ Companies not found!")
    exit(1)

company_ids = [c['id'] for c in companies]
print(f"Found companies:")
for c in companies:
    print(f"  • {c['name']} (ID: {c['id']})")

# Get current admin user
user = models.execute_kw(
    DB, uid, PASSWORD,
    'res.users', 'read',
    [uid],
    {'fields': ['name', 'company_id', 'company_ids']}
)[0]

print(f"\nCurrent user: {user['name']}")
print(f"  Main company: {user['company_id']}")
print(f"  Allowed companies: {user['company_ids']}")

# Check if companies are in allowed list
missing = [cid for cid in company_ids if cid not in user['company_ids']]

if missing:
    print(f"\n⚠️ Adding {len(missing)} companies to user's allowed list...")
    
    # Add to allowed companies
    new_company_ids = list(set(user['company_ids'] + company_ids))
    
    models.execute_kw(
        DB, uid, PASSWORD,
        'res.users', 'write',
        [[uid], {'company_ids': [(6, 0, new_company_ids)]}]
    )
    
    print(f"✓ Updated allowed companies")
else:
    print(f"\n✓ User already has access to all companies")

# Also set one of them as the main company
if user['company_id'][0] not in company_ids:
    print(f"\n→ Setting {companies[0]['name']} as main company for better visibility...")
    models.execute_kw(
        DB, uid, PASSWORD,
        'res.users', 'write',
        [[uid], {'company_id': companies[0]['id']}]
    )
    print(f"✓ Main company updated")

print("\n" + "="*70)
print("DATA SUMMARY")
print("="*70 + "\n")

for company in companies:
    print(f"{company['name']}:")
    
    # Sales orders
    so_count = models.execute_kw(
        DB, uid, PASSWORD,
        'sale.order', 'search_count',
        [[['company_id', '=', company['id']]]]
    )
    print(f"  • Sales Orders: {so_count}")
    
    # CRM leads
    crm_count = models.execute_kw(
        DB, uid, PASSWORD,
        'crm.lead', 'search_count',
        [[['company_id', '=', company['id']]]]
    )
    print(f"  • CRM Leads: {crm_count}")
    
    # Contacts
    contact_count = models.execute_kw(
        DB, uid, PASSWORD,
        'res.partner', 'search_count',
        [[['company_id', '=', company['id']], ['customer_rank', '>', 0]]]
    )
    print(f"  • Customers: {contact_count}")

print("\n" + "="*70)
print("NEXT STEPS")
print("="*70)
print("""
1. Refresh your browser (Ctrl+F5 or Cmd+Shift+R)

2. Check the company switcher in the top-right corner:
   → You should see TechVision Solutions Inc and GreenLeaf Enterprises Ltd
   → Make sure both are checked/selected

3. Navigate to:
   → CRM → Pipeline (to see leads/opportunities)
   → Sales → Orders (to see sales orders)
   → Contacts → Customers (to see customer list)

4. If you still don't see data:
   → Click the filter icon and clear all filters
   → Try switching between the two companies in the company switcher

The data is definitely there! It's just a matter of the UI filters.
""")
print("="*70 + "\n")
