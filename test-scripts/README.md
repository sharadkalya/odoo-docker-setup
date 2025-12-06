# Test Scripts

CSV-based data generation and verification scripts for Odoo testing.

## Core Data Generation Scripts

### 1. `generate_csv_data.py`
**Purpose:** Generate CSV files with realistic business data for import.

```bash
python3 generate_csv_data.py
```

**What it generates:**
- 2 companies (TechVision Solutions Inc, GreenLeaf Enterprises Ltd)
- Tax systems (8% and 10% sales/purchase taxes per company)
- 7 product categories
- 60 products (30 per company across categories)
- 6 employees (3 salespeople per company)
- 30 contacts (customers and suppliers)
- 30 sales orders with varied states
- ~90 order lines linking orders to products
- Invoices, invoice lines, and payments

**Output:** CSV files in `/tmp/odoo_csv_data/`

---

### 2. `import_csv_data.py`
**Purpose:** Import generated CSV files into Odoo database.

```bash
python3 import_csv_data.py
```

**What it does:**
- Connects to Odoo via XML-RPC
- Imports 11 CSV files in dependency order
- Transforms product references for order lines
- Reports import status and record counts

**Requirements:**
- Odoo running on localhost:8069
- Database: odoo_db
- Admin credentials: admin@test.com / password

---

### 3. `verify_data.py`
**Purpose:** Comprehensive verification and reporting of imported data.

```bash
python3 verify_data.py
```

**What it verifies:**
- Companies with currencies and countries
- Tax systems per company
- Product categories and products
- Employees with multi-company access
- Contacts (customers/suppliers)
- Sales orders with state distribution
- Order lines with product linkage
- Sample data display

**Output:** Detailed report of all imported data

---

## Utility Scripts

### `check_module_status.py`
Check installation status of Odoo modules.

### `create_fresh_database.py`
Create a fresh Odoo database for testing.

### `upgrade_module.py`
Upgrade specific Odoo modules.

---

## Typical Workflow

### Complete Data Generation
```bash
# 1. Generate CSV files
python3 generate_csv_data.py

# 2. Import to Odoo
python3 import_csv_data.py

# 3. Verify imported data
python3 verify_data.py
```

### Quick Test
```bash
# Generate and import in one command
python3 generate_csv_data.py && python3 import_csv_data.py
```

---

## CSV Import Details

### Field Naming Conventions

The CSV import uses Odoo's `load()` method which requires specific field naming:

- **Many2one with external ID:** `field_name/id` (e.g., `company_id/id` references `company_1`)
- **Many2one with database ID:** `field_name/.id` (e.g., `tax_group_id/.id` references integer `11`)
- **Many2many with external ID:** `field_name/id` with string value (e.g., `company_ids/id` with `'company_1'`)
- **Many2many with database ID:** `field_name/.id` with string value (e.g., `company_ids/.id` with `'22'`)

### External ID Module

All CSV imports use the `__import__` module for external IDs. This allows data to be reimported without creating duplicates.

### Product References

Order lines require special handling:
- Products are imported as `product.template` with external IDs
- Order lines need `product.product` (variant) database IDs
- The import script automatically transforms product references during order line import

---

## Troubleshooting

### Common Issues

1. **"No matching record found for external id"**
   - Ensure dependencies are imported first (companies before taxes, products before order lines)
   - Check that external IDs match between CSVs

2. **"Missing required value for field"**
   - Verify all required fields have values in CSV
   - Check field naming conventions (/id vs /.id)

3. **"Value not found in selection field"**
   - Check that state values are valid (e.g., sale.order: draft, sent, sale, cancel)
   - Verify Odoo model constraints

4. **Order lines not importing**
   - Products must be imported first
   - Product range in generate_csv_data.py must match actual product count
   - Import script handles product.template → product.product mapping automatically

---

## Data Structure

### Generated Data Overview

- **Companies:** 2 US-based companies with USD currency
- **Taxes:** 2 tax rates per company (sales and purchase)
- **Products:** 60 products across 7 categories (Electronics, Software, Hardware, Services, Office Supplies, Furniture, Consulting)
- **Employees:** 6 salespeople (3 per company) with multi-company access
- **Contacts:** 30 partners (20 customers, 10 suppliers) distributed across companies
- **Sales Orders:** 30 orders with realistic state distribution
  - Draft: 20%
  - Sent: 15%
  - Sales Order: 60%
  - Cancelled: 5%
- **Order Lines:** ~90 lines (1-5 products per order)

### Data Distribution

Data is evenly distributed across both companies to enable multi-company dashboard testing with realistic business scenarios.
