#!/bin/bash
# Generate and import Odoo data in one command

set -e  # Exit on error

# Check for incremental mode
MODE="fresh"
PROFILE="small"

if [ "$1" = "--incremental" ] || [ "$1" = "-i" ]; then
    MODE="incremental"
    PROFILE="${2:-small}"
else
    PROFILE="${1:-small}"
fi

echo "=================================="
echo "Odoo Data Generation & Import"
echo "=================================="
echo "Mode: $MODE"
[ "$MODE" = "fresh" ] && echo "Profile: $PROFILE"
echo ""

if [ "$MODE" = "incremental" ]; then
    # Incremental mode: update existing + insert new
    echo "→ Generating incremental updates..."
    python3 generate_incremental_data.py
    
    echo ""
    echo "→ Copying incremental data..."
    cp /tmp/odoo_csv_data_incremental/*.csv /tmp/odoo_csv_data/
    
    echo ""
    echo "→ Importing into Odoo..."
    python3 import_enhanced_data.py
else
    # Fresh mode: full generation
    echo "→ Generating base CSV data..."
    python3 generate_csv_data.py --profile "$PROFILE"
    
    echo ""
    echo "→ Generating enhanced business data..."
    python3 generate_enhanced_data.py
    
    echo ""
    echo "→ Importing into Odoo..."
    python3 import_enhanced_data.py
fi

echo ""
echo "=================================="
echo "✓ Complete!"
echo "=================================="
echo ""
echo "Access Odoo at: http://localhost:8069"
echo "Login: admin@test.com / password"
