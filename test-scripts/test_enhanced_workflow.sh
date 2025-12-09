#!/bin/bash

# Enhanced Odoo Data Generation - Complete Workflow Test
# This script demonstrates the complete enhanced workflow

echo "======================================================================"
echo "ENHANCED ODOO DATA GENERATION - WORKFLOW TEST"
echo "======================================================================"
echo ""
echo "This will:"
echo "  1. Generate base CSV data (12 files)"
echo "  2. Generate enhanced CSV data (8 files)"
echo "  3. Import all data to Odoo (16 models)"
echo "  4. Validate business rules (5 categories)"
echo ""
echo "Expected results:"
echo "  • 113 customer invoices (target: 80-120)"
echo "  • 6 credit notes"
echo "  • 26 purchase orders"
echo "  • 20 vendor bills"
echo "  • 100 CRM leads (33% lost, 25% won, 42% active)"
echo "  • Full customer segmentation"
echo ""
echo "======================================================================"
echo ""

read -p "Press ENTER to start (or Ctrl+C to cancel)..."

echo ""
echo "======================================================================"
echo "STEP 1: Generate Base CSV Data"
echo "======================================================================"
echo ""

python3 generate_csv_data.py
if [ $? -ne 0 ]; then
    echo "❌ Base generation failed"
    exit 1
fi

echo ""
echo "======================================================================"
echo "STEP 2: Generate Enhanced CSV Data"
echo "======================================================================"
echo ""

python3 generate_enhanced_data.py
if [ $? -ne 0 ]; then
    echo "❌ Enhanced generation failed"
    exit 1
fi

echo ""
echo "======================================================================"
echo "STEP 3: Import Data to Odoo"
echo "======================================================================"
echo ""

python3 import_enhanced_data.py
if [ $? -ne 0 ]; then
    echo "❌ Import failed"
    exit 1
fi

echo ""
echo "======================================================================"
echo "STEP 4: Validate Business Rules"
echo "======================================================================"
echo ""

python3 validate_enhanced_data.py
if [ $? -ne 0 ]; then
    echo "❌ Validation failed"
    exit 1
fi

echo ""
echo "======================================================================"
echo "✓ COMPLETE WORKFLOW SUCCESSFUL"
echo "======================================================================"
echo ""
echo "All steps completed successfully!"
echo ""
echo "View data in Odoo UI:"
echo "  URL: http://localhost:8069"
echo "  Database: odoo_db"
echo "  User: admin@test.com"
echo "  Password: password"
echo ""
echo "Explore:"
echo "  • CRM → Pipeline (100 leads with realistic states)"
echo "  • Sales → Orders (30 sales orders)"
echo "  • Purchase → Orders (26 purchase orders)"
echo "  • Accounting → Invoices (113 customer invoices)"
echo "  • Accounting → Credit Notes (6 refunds)"
echo "  • Accounting → Bills (20 vendor bills)"
echo "  • Contacts → Customers (30 with segmentation)"
echo ""
echo "======================================================================"
