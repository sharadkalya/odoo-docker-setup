#!/usr/bin/env python3
"""
Create fresh Odoo database programmatically
"""
import xmlrpc.client
import time

url = 'http://localhost:8069'
admin_password = 'admin'  # Default Odoo master password
db_name = 'odoo_db'
db_admin_login = 'admin@test.com'
db_admin_password = 'password'

print("="*80)
print("Creating Fresh Odoo Database")
print("="*80)
print(f"\nDatabase: {db_name}")
print(f"Admin: {db_admin_login}")
print(f"Master Password: {admin_password}\n")

# Connect to database management service
db = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/db')

try:
    # Check if database already exists
    print("Checking if database exists...")
    existing_dbs = db.list()
    
    if db_name in existing_dbs:
        print(f"⚠️  Database '{db_name}' already exists!")
        response = input("Delete and recreate? (yes/no): ")
        if response.lower() == 'yes':
            print(f"\n🗑️  Dropping database '{db_name}'...")
            db.drop(admin_password, db_name)
            print("✅ Database dropped")
            time.sleep(2)
        else:
            print("❌ Aborted")
            exit(0)
    
    # Create new database
    print(f"\n🔧 Creating database '{db_name}'...")
    print("   This will take 2-3 minutes...")
    
    # Parameters: master_password, database_name, demo_data, lang, user_password, login, country_code
    result = db.create_database(
        admin_password,    # master password
        db_name,          # database name
        False,            # demo data (False = no demo)
        'en_US',          # language
        db_admin_password, # admin user password
        db_admin_login,    # admin user login
        'US'              # country code
    )
    
    if result:
        print("✅ Database created successfully!")
        print("\n" + "="*80)
        print("Database Ready!")
        print("="*80)
        print(f"\nURL: {url}")
        print(f"Database: {db_name}")
        print(f"Login: {db_admin_login}")
        print(f"Password: {db_admin_password}")
        print("\nNext steps:")
        print("  1. Run: python3 test-scripts/upgrade_module.py")
        print("  2. Run: python3 test-scripts/generate_fresh_data.py")
        print("="*80)
    else:
        print("❌ Database creation failed")
        
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nPossible solutions:")
    print("  1. Check if Odoo is running: docker ps")
    print("  2. Check master password (default is 'admin')")
    print("  3. Visit http://localhost:8069 to create database manually")
