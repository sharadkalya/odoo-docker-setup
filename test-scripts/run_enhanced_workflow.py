#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
MASTER ORCHESTRATOR - Enhanced Odoo Data Generation & Import
Runs: original generation → enhanced generation → import → validation
"""

import subprocess
import sys
import os

SCRIPTS_DIR = "/Users/sharadkalya/workspace/odoo-local/test-scripts"

def run_script(script_name, description):
    """Run a Python script and check result"""
    print("\n" + "="*70)
    print(f"STEP: {description}")
    print("="*70 + "\n")
    
    script_path = os.path.join(SCRIPTS_DIR, script_name)
    
    if not os.path.exists(script_path):
        print(f"❌ Script not found: {script_path}")
        return False
    
    try:
        result = subprocess.run(
            ['python3', script_path],
            cwd=SCRIPTS_DIR,
            capture_output=False,
            text=True,
            check=True
        )
        
        print(f"\n✓ {description} completed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ {description} failed with exit code {e.returncode}")
        return False
    except Exception as e:
        print(f"\n❌ Error running {script_name}: {e}")
        return False


def main():
    """Orchestrate the complete workflow"""
    print("\n" + "="*70)
    print("ENHANCED ODOO DATA GENERATION - MASTER ORCHESTRATOR")
    print("="*70)
    print("\nWorkflow:")
    print("  1. Generate base CSV data (companies, products, etc.)")
    print("  2. Generate enhanced CSV data (losses, payments, purchases)")
    print("  3. Import all data in strict order")
    print("  4. Validate business rules and data integrity")
    print("\n" + "="*70 + "\n")
    
    input("Press ENTER to start the workflow (or Ctrl+C to cancel)...")
    
    # Step 1: Generate base data
    if not run_script('generate_csv_data.py', 'Generate Base CSV Data'):
        print("\n❌ Workflow aborted at Step 1")
        return 1
    
    # Step 2: Generate enhanced data
    if not run_script('generate_enhanced_data.py', 'Generate Enhanced CSV Data'):
        print("\n❌ Workflow aborted at Step 2")
        return 1
    
    # Step 3: Import data
    if not run_script('import_enhanced_data.py', 'Import Data with Strict Order'):
        print("\n❌ Workflow aborted at Step 3")
        return 1
    
    # Step 4: Validate
    if not run_script('validate_enhanced_data.py', 'Validate Business Rules'):
        print("\n❌ Workflow aborted at Step 4")
        return 1
    
    # Success
    print("\n" + "="*70)
    print("✓ COMPLETE WORKFLOW SUCCESSFUL")
    print("="*70)
    print("\nAll steps completed:")
    print("  ✓ Base data generated")
    print("  ✓ Enhanced data generated")
    print("  ✓ Data imported successfully")
    print("  ✓ Validation passed")
    print("\n" + "="*70 + "\n")
    
    return 0


if __name__ == "__main__":
    try:
        exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️ Workflow cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ ORCHESTRATOR ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
