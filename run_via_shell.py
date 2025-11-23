#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run bulk data population via Odoo shell"""

print("=" * 70)
print("Bulk Data Populator - Odoo Shell Mode")
print("=" * 70)

# Profile configuration
PROFILE = 'medium'

print(f"\nProfile: {PROFILE}")
print(f"Database: {env.cr.dbname}")
print(f"User: {env.user.name}")
print("=" * 70)

try:
    # Check if module is installed
    module = env['ir.module.module'].search([
        ('name', '=', 'bulk_data_populator'),
        ('state', '=', 'installed')
    ], limit=1)
    
    if not module:
        print("\nERROR: bulk_data_populator module is not installed!")
        print("Install it from Settings → Apps")
        import sys
        sys.exit(1)
    
    print("\n✓ Module is installed")
    
    # Create and run wizard
    print(f"\nCreating wizard with profile: {PROFILE}")
    wizard = env['bulk.data.populator.wizard'].create({
        'profile': PROFILE,
    })
    
    print("\nStarting data generation...")
    print("This may take several minutes...\n")
    print("-" * 70)
    
    wizard.action_run_population()
    
    print("-" * 70)
    print("\n✓ Data generation completed successfully!")
    print("\nCheck Odoo UI to see the generated data:")
    print("  - Contacts → Partners")
    print("  - CRM → Leads")
    print("  - Sales → Orders")
    print("  - Purchase → Orders")
    print("  - Invoicing → Invoices")
    print("=" * 70)
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
    import sys
    sys.exit(1)
