#!/usr/bin/env python3
"""Upgrade module via XML-RPC"""
import xmlrpc.client
import time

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
print("✅ Authenticated\n")

print("📦 Upgrading module 'bulk_data_populator'...")
try:
    # Get module ID
    module_ids = models.execute_kw(db, uid, password, 'ir.module.module', 'search',
        [[('name', '=', 'bulk_data_populator')]])
    
    if not module_ids:
        print("❌ Module not found!")
        exit(1)
    
    module_id = module_ids[0]
    print(f"Found module ID: {module_id}")
    
    # Trigger upgrade
    models.execute_kw(db, uid, password, 'ir.module.module', 'button_immediate_upgrade', [[module_id]])
    
    print("✅ Module upgrade initiated successfully!")
    print("⏳ Waiting 15 seconds for upgrade to complete...")
    time.sleep(15)
    print("✅ Done! You can now run the test script.")
    
except Exception as e:
    print(f"❌ Upgrade failed: {e}")
    exit(1)
