# Enhanced Odoo Data Generation System

## Overview
This is a comprehensive CSV-based data generation system for Odoo 16/17 that creates realistic business data with multi-company support, CRM pipeline realism, payment states, vendor management, and customer segmentation.

## Features

### Business Realism Layers
1. **CRM Pipeline Realism**
   - 30-35% Lost opportunities with loss reasons
   - 10-15% Stuck/dormant leads
   - Won (100% probability) and Active leads (10-75% probability)
   - Close dates for won/lost opportunities

2. **Customer Invoice Payment States**
   - 60% Paid invoices
   - 25% Overdue invoices
   - 10% Partial payment invoices
   - 5% Cancelled invoices
   - Proper due dates and payment tracking

3. **Credit Notes/Refunds**
   - 5-8% of customer invoices have credit notes
   - Linked to original invoices via reversed_entry_id
   - Proper dating (after invoice date)

4. **Purchase & Vendor Bill Layer**
   - 15-25 Purchase Orders per company
   - Vendor bills linked to confirmed POs
   - Payment states for vendor bills
   - Vendor payments for paid bills

5. **Customer Segmentation**
   - Industry classification (stored in comment field)
   - Geographic data (city, state, country)
   - Comprehensive contact information

6. **Data Volume Targets**
   - 80-120 customer invoices (target met: ~113)
   - 20+ overdue invoices
   - 15+ purchase orders (actual: ~26)
   - 10+ vendor bills (actual: ~20)
   - 100 CRM leads/opportunities

## Scripts

### Core Scripts

#### 1. `generate_csv_data.py` (Original/Base)
Generates base CSV files:
- Companies (2)
- Taxes (4)
- Product Categories (7)
- Products (60)
- Employees (6)
- Contacts (30 - basic)
- CRM Leads (40 - basic)
- Sales Orders (30)
- Order Lines (~90)
- Invoices (21 - basic)
- Invoice Lines
- Payments (basic)

**Output:** `/tmp/odoo_csv_data/01_*.csv` through `11_*.csv`

#### 2. `generate_enhanced_data.py` (NEW)
Adds business realism extensions:
- **Enhanced Contacts** - Adds segmentation fields
- **Enhanced CRM Leads** - Adds won/lost/stuck states
- **Enhanced Invoices** - Adds payment states and volume
- **Credit Notes** - New CSV file
- **Purchase Orders** - New CSV file
- **Vendor Bills** - New CSV file
- **Customer Payments** - New CSV file
- **Vendor Payments** - New CSV file

**Requirements:** Base CSVs must exist first
**Output:** Enhanced/new CSV files in `/tmp/odoo_csv_data/`

#### 3. `import_enhanced_data.py` (NEW)
Strict-order CSV import with validation:
- Enforces dependency-based import sequence
- Validates file existence before import
- Transforms product references for order lines
- Aborts on foreign key errors
- Reports detailed import statistics

**Import Order:**
1. Companies
2. Taxes
3. Categories
4. Products
5. Employees
6. Contacts (enhanced)
7. CRM Leads (enhanced)
8. Sales Orders
9. Order Lines
10. Purchase Orders
11. Customer Invoices (enhanced)
12. Invoice Lines
13. Credit Notes
14. Vendor Bills
15. Customer Payments
16. Vendor Payments

#### 4. `validate_enhanced_data.py` (NEW)
Post-import validation with business rules:
- **Volume Validation:** Checks invoice/PO counts against targets
- **CRM Distribution:** Validates won/lost/stuck percentages
- **Payment States:** Validates invoice payment distribution
- **Foreign Keys:** Checks referential integrity
- **Segmentation:** Validates customer data completeness

**Exit Codes:**
- `0` - All validations passed
- `1` - Validation failures (aborts workflow)

#### 5. `run_enhanced_workflow.py` (NEW - Master Orchestrator)
Runs complete workflow:
1. Generate base CSV data
2. Generate enhanced CSV data
3. Import all data in strict order
4. Validate business rules

**Usage:** `python3 run_enhanced_workflow.py`

## Usage

### Quick Start (Recommended)
```bash
cd /Users/sharadkalya/workspace/odoo-local/test-scripts
python3 run_enhanced_workflow.py
```

This runs the complete workflow with user confirmation before starting.

### Manual Step-by-Step
```bash
# Step 1: Generate base data
python3 generate_csv_data.py

# Step 2: Generate enhanced data
python3 generate_enhanced_data.py

# Step 3: Import to Odoo
python3 import_enhanced_data.py

# Step 4: Validate
python3 validate_enhanced_data.py
```

### Individual Operations

#### Just Generate Enhanced CSVs
```bash
python3 generate_enhanced_data.py
```

#### Just Import (assumes CSVs exist)
```bash
python3 import_enhanced_data.py
```

#### Just Validate (assumes data imported)
```bash
python3 validate_enhanced_data.py
```

## Configuration

### Odoo Connection
Edit in each script:
```python
ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_db"
ODOO_USER = "admin@test.com"
ODOO_PASSWORD = "password"
```

### CSV Output Directory
```python
CSV_DIR = "/tmp/odoo_csv_data"
```

### Validation Thresholds
In `validate_enhanced_data.py`:
```python
THRESHOLDS = {
    'min_invoices': 80,
    'max_invoices': 120,
    'min_credit_notes': 5,
    'min_purchase_orders': 15,
    'min_vendor_bills': 10,
    'min_crm_lost_pct': 25,
    'max_crm_lost_pct': 40,
    'min_invoice_paid_pct': 55,
    'max_invoice_paid_pct': 65,
    'min_invoice_overdue_pct': 20,
}
```

## Data Generated

### CSV Files (18 total)
```
01_companies.csv              - 2 companies
02_taxes.csv                  - 4 taxes (2 per company)
03_categories.csv             - 7 product categories
04_products.csv               - 60 products
05_employees.csv              - 6 employees
06_contacts.csv               - 30 contacts (BASIC - not used in enhanced workflow)
06_contacts_enhanced.csv      - 30 contacts with segmentation
06_crm_leads.csv              - 40 leads (BASIC - not used in enhanced workflow)
06_crm_leads_enhanced.csv     - 100 leads with won/lost/stuck
07_sales_orders.csv           - 30 sales orders
08_order_lines.csv            - ~90 order lines
09_invoices.csv               - 21 invoices (BASIC - not used in enhanced workflow)
09_invoices_enhanced.csv      - ~113 customer invoices with payment states
10_invoice_lines.csv          - Invoice lines
11_payments.csv               - Basic payments (BASIC - not used in enhanced workflow)
12_credit_notes.csv           - ~6 credit notes (5-8% of invoices)
13_purchase_orders.csv        - ~26 purchase orders
14_vendor_bills.csv           - ~20 vendor bills
15_customer_payments.csv      - Customer payments for paid/partial invoices
16_vendor_payments.csv        - Vendor payments for paid bills
```

### Odoo Modules Populated
- **Base/Contacts** - 30 contacts with segmentation
- **CRM** - 100 leads/opportunities with realistic states
- **Sales** - 30 orders + ~90 lines
- **Purchase** - ~26 POs
- **Accounting** - ~113 invoices, ~6 credit notes, ~20 vendor bills, payments
- **Products** - 60 products across 7 categories

## Technical Details

### CSV Import Format
Uses Odoo's `load()` method:
```python
[headers, data_rows]
```

### Field Naming Conventions
- Many2one external ID: `field/id` → `'company_1'`
- Many2one database ID: `field/.id` → `11`
- Many2many: String values

### Product Transformation
Order lines require `product.product` IDs, but CSVs use `product.template` IDs.
The import script automatically transforms these references.

### Date Distribution
All time-based data spans 365 days (1 year) for realistic historical data.

### Multi-Company Support
- 2 companies (TechVision Solutions Inc, GreenLeaf Enterprises Ltd)
- Employees have access to both companies
- Data properly segregated by company

## Validation Rules

### Volume Checks
- ✓ 80-120 customer invoices
- ✓ ≥5 credit notes
- ✓ ≥15 purchase orders
- ✓ ≥10 vendor bills
- ✓ ≥20 overdue invoices

### Business Rules
- ✓ 25-40% lost CRM opportunities
- ✓ Lost opportunities have loss reasons
- ✓ 55-65% paid invoices
- ✓ ≥20% overdue invoices
- ✓ All invoices have due dates
- ✓ ≥80% customers have segmentation data
- ✓ No broken foreign keys

## Error Handling

### Import Failures
The system aborts on:
- Missing CSV files (import sequence broken)
- Foreign key validation errors
- Odoo accounting validation failures

### Validation Failures
The system exits with non-zero status if:
- Volume targets not met
- Business rule thresholds violated
- Data integrity issues detected

## Compatibility

- **Tested on:** Odoo 17.0
- **Compatible with:** Odoo 16.0+
- **Database:** PostgreSQL
- **Python:** 3.7+

## Sample Output

### Generation
```
======================================================================
ENHANCED CSV DATA GENERATION - Business Realism Extensions
======================================================================

✓ Enhanced contacts with segmentation
✓ Generated enhanced CRM leads (with WON/LOST)
✓ Generated enhanced invoices
✓ Generated credit notes
✓ Generated purchase orders
✓ Generated vendor bills
✓ Generated customer payments
✓ Generated vendor payments

======================================================================
DATA VOLUME VALIDATION
======================================================================
  ✓ Customer Invoices: 113 (target: 80-120)
  ✓ Overdue Invoices: 29 (target: ≥20)
  ✓ Purchase Orders: 26 (target: ≥15)

✓ All validations passed!
```

### Import
```
======================================================================
ENHANCED CSV IMPORT - Strict Order Enforcement
======================================================================

→ Importing res.company from 01_companies.csv...
  ✓ Imported 2 res.company records

→ Importing res.partner from 06_contacts_enhanced.csv...
  ✓ Imported 30 res.partner records

...

======================================================================
✓ ALL IMPORTS SUCCESSFUL
======================================================================
```

### Validation
```
======================================================================
POST-IMPORT VALIDATION
======================================================================

======================================================================
VALIDATION 1: Invoice Volume Targets
======================================================================

  ✓ Customer Invoices: 113 (target: 80-120)
  ✓ Credit Notes: 6 (target: ≥5)
  ✓ Purchase Orders: 26 (target: ≥15)
  ✓ Vendor Bills: 20 (target: ≥10)

======================================================================
VALIDATION 2: CRM Lead Distribution
======================================================================

  ✓ Lost Leads: 33 (33.0%, target: 25-40%)
  ✓ Won Leads: 25 (25.0%)
  ✓ Active Leads: 42 (42.0%)
  ✓ Lost leads with loss_reason: 33/33

...

======================================================================
✓ ALL VALIDATIONS PASSED
======================================================================
```

## Troubleshooting

### "File not found" errors
Ensure base CSVs are generated first:
```bash
python3 generate_csv_data.py
```

### Foreign key errors during import
- Check that all required base data is imported first
- Verify CSV files are not corrupted
- Check that external IDs match between files

### Validation failures
- Adjust thresholds in `validate_enhanced_data.py` if needed
- Regenerate data with `generate_enhanced_data.py`

### Import stops unexpectedly
- Check Odoo logs: `docker logs odoo_app`
- Verify database is accessible
- Ensure Odoo modules are installed

## Future Enhancements

Potential additions:
- Inventory/stock movements
- Manufacturing orders
- HR timesheet data
- Project tasks and timesheets
- Expense reports
- Bank statements

## License

For internal use in Odoo development and testing.
