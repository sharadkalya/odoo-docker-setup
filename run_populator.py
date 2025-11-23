#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bulk Data Populator Script for Odoo 17
=======================================

This script triggers comprehensive bulk data generation using the Odoo XML-RPC API.

Usage:
    python3 run_populator.py

The script will generate:
    - Partners (customers and suppliers)
    - CRM Leads and Opportunities
    - Sales Orders with multiple line items
    - Purchase Orders linked to suppliers
    - Customer Invoices and Vendor Bills

Prerequisites:
    - Module 'bulk_data_populator' must be installed
    - Database 'odoo_db' must exist and accessible
    - Required apps installed: CRM, Sales, Purchase, Accounting
    - Python xmlrpc library

Configuration:
    Adjust the settings below to match your needs.
"""

import xmlrpc.client
import sys

# Configuration
ODOO_URL = 'http://localhost:8069'
DATABASE = 'odoo_db'
USERNAME = 'admin'
PASSWORD = 'password'

# Profile: 'small', 'medium', 'large', or 'custom'
PROFILE = 'medium'

def main():
    print("=" * 70)
    print("Bulk Data Populator for Odoo 17")
    print("=" * 70)
    print(f"Target: {ODOO_URL}")
    print(f"Database: {DATABASE}")
    print(f"Profile: {PROFILE.upper()}")
    print("=" * 70)
    
    try:
        # Connect to Odoo
        common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
        
        # Authenticate
        print("\nAuthenticating...")
        uid = common.authenticate(DATABASE, USERNAME, PASSWORD, {})
        
        if not uid:
            print("ERROR: Authentication failed!")
            print("Please check your username and password")
            sys.exit(1)
        
        print(f"✓ Authenticated as user ID: {uid}")
        
        # Connect to models
        models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
        
        # Check if module is installed
        print("\nChecking if bulk_data_populator module is installed...")
        module_ids = models.execute_kw(
            DATABASE, uid, PASSWORD,
            'ir.module.module', 'search',
            [[['name', '=', 'bulk_data_populator'], ['state', '=', 'installed']]]
        )
        
        if not module_ids:
            print("ERROR: bulk_data_populator module is not installed!")
            print("Please install it first from Odoo Apps menu (Settings → Apps)")
            sys.exit(1)
        
        print("✓ Module is installed")
        
        # Create wizard record
        print(f"\nCreating wizard with {PROFILE} profile...")
        wizard_id = models.execute_kw(
            DATABASE, uid, PASSWORD,
            'bulk.data.populator.wizard', 'create',
            [{
                'profile': PROFILE,
            }]
        )
        
        print(f"✓ Wizard created with ID: {wizard_id}")
        
        # Execute the population
        print("\nStarting bulk data generation...")
        print("This may take several minutes depending on the profile size...")
        print("-" * 70)
        
        models.execute_kw(
            DATABASE, uid, PASSWORD,
            'bulk.data.populator.wizard', 'action_run_population',
            [[wizard_id]]
        )
        
        print("-" * 70)
        print("\n✓ Data generation completed successfully!")
        print("\nYou can now:")
        print("  - Check the generated data in Odoo at http://localhost:8069")
        print("  - View partners in Contacts")
        print("  - View leads in CRM")
        print("  - View sales orders in Sales")
        print("  - View purchase orders in Purchase")
        print("  - View invoices in Invoicing")
        print("=" * 70)
        
    except xmlrpc.client.Fault as err:
        print(f"\nERROR: Odoo XML-RPC error:")
        print(f"  Code: {err.faultCode}")
        print(f"  Message: {err.faultString}")
        sys.exit(1)
    except ConnectionRefusedError:
        print(f"\nERROR: Could not connect to Odoo at {ODOO_URL}")
        print("  Make sure Odoo is running and accessible")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: Unexpected error:")
        print(f"  {type(e).__name__}: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
