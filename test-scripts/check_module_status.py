#!/usr/bin/env python3
"""Check if bulk_data_populator module is installed."""

import xmlrpc.client

# Odoo connection settings
url = 'http://localhost:8069'
db = 'odoo_db'
username = 'admin@test.com'
password = 'password'

# Authenticate
common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

if not uid:
    print("❌ Authentication failed!")
    exit(1)

print(f"✅ Authenticated as user ID: {uid}")

# Get models proxy
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Check if bulk_data_populator module exists
modules = models.execute_kw(db, uid, password, 'ir.module.module', 'search_read',
    [[['name', '=', 'bulk_data_populator']]],
    {'fields': ['name', 'state', 'summary']}
)

if not modules:
    print("\n❌ bulk_data_populator module NOT FOUND!")
    print("   The module is not in the system at all.")
    exit(1)

module = modules[0]
print(f"\n📦 Module: {module['name']}")
print(f"   State: {module['state']}")
print(f"   Summary: {module.get('summary', 'N/A')}")

if module['state'] != 'installed':
    print("\n⚠️  Module is NOT INSTALLED!")
    print("   You need to install it from Apps menu.")
    exit(1)

print("\n✅ Module is installed!")

# Check if bulk populator controller model exists
try:
    populator_count = models.execute_kw(db, uid, password, 
        'bulk.data.populator', 'search_count', [[]])
    print(f"\n📊 Bulk Data Populator records: {populator_count}")
    
    if populator_count > 0:
        # Get the records
        records = models.execute_kw(db, uid, password,
            'bulk.data.populator', 'search_read',
            [[]],
            {'fields': ['name', 'profile', 'state', 'create_date'], 'limit': 5}
        )
        print("\nRecent populator runs:")
        for rec in records:
            print(f"  - {rec['name']} | Profile: {rec.get('profile', 'N/A')} | State: {rec.get('state', 'N/A')} | Created: {rec.get('create_date', 'N/A')}")
    else:
        print("  No populator records found. You haven't run the generator yet.")
        
except Exception as e:
    print(f"\n❌ Error accessing bulk.data.populator model: {e}")
    print("   The module may not be properly loaded.")
    exit(1)
