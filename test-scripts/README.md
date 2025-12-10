# Odoo Data Generator

Automated CSV-based data generation and import system for Odoo 17. Generates realistic test data using Faker library with configurable volumes and incremental updates.

## Quick Start

### 1. Start Odoo Instance

```bash
cd /Users/sharadkalya/workspace/odoo-local
./run-instance.sh odoo 8069 17
```

**Parameters:**
- `odoo` - Docker container name (e.g., odoo-16, odoo-test)
- `8069` - Local port (e.g., 8079, 8089)
- `17` - Odoo version (e.g., 16, 17, 18)

**Example for multiple instances:**
```bash
./run-instance.sh odoo-16 8079 16
./run-instance.sh odoo-test 8089 17
```

### 2. Install Required Odoo Apps

Access Odoo at http://localhost:8069 and install:
- **CRM** - Customer relationship management
- **Sales** - Sales orders and quotations
- **Invoicing** - Customer invoices and credit notes
- **Accounting** - Journal entries and payments
- **Purchase** - Purchase orders and vendor bills
- **Contacts** - Customer and vendor management

### 3. Generate and Import Data

**Quick test with small dataset:**
```bash
cd /Users/sharadkalya/workspace/odoo-local/test-scripts

# Generate base CSV data (small profile)
python3 generate_csv_data.py --profile small

# Generate enhanced business data
python3 generate_enhanced_data.py

# Import into Odoo
python3 import_enhanced_data.py
```

## Data Generation Workflow

### Phase 1: Base Data Generation

```bash
# Generate with predefined profile
python3 generate_csv_data.py --profile small
python3 generate_csv_data.py --profile medium
python3 generate_csv_data.py --profile large
python3 generate_csv_data.py --profile xlarge

# Or customize volumes
python3 generate_csv_data.py --companies 3 --contacts 200 --products 150 --crm-leads 1000
```

**Output:** `/tmp/odoo_csv_data/` (12 CSV files)

### Phase 2: Enhanced Data Generation

```bash
python3 generate_enhanced_data.py
```

Generates:
- Customer segmentation (Gold, Silver, Bronze)
- CRM lead progression (won/lost outcomes)
- Invoice status variations (draft, posted, paid, overdue)
- Payment records
- Purchase orders and vendor bills

**Output:** Appends to `/tmp/odoo_csv_data/` files

### Phase 3: Import Data

```bash
python3 import_enhanced_data.py
```

Imports all CSV files into Odoo database via XML-RPC. Includes error tolerance - continues on failures.

### Phase 4: Incremental Updates (Optional)

Simulate business progression with updates to existing records and new inserts:

```bash
python3 generate_incremental_data.py
```

Updates:
- 15 contacts (phone, email, city changes)
- 30 CRM leads (probability progressions, won/lost status)
- 50 invoices (status changes: draft → posted → paid)

New records:
- 10 contacts
- 20 CRM leads

**Output:** `/tmp/odoo_csv_data_incremental/`

**Import incremental data:**
```bash
# Copy files to main directory and re-import
cp /tmp/odoo_csv_data_incremental/*.csv /tmp/odoo_csv_data/
python3 import_enhanced_data.py
```

## Configuration Profiles

Profiles defined in `data_profiles.json`:

### Small (Testing)
```bash
python3 generate_csv_data.py --profile small
```
- 2 companies, 30 contacts, 100 CRM leads
- ~150 total records
- Generation time: ~6 seconds

### Medium (Demo)
```bash
python3 generate_csv_data.py --profile medium
```
- 3 companies, 300 contacts, 1,500 CRM leads
- ~5,000 total records
- Generation time: ~14 seconds

### Large (Stress Test)
```bash
python3 generate_csv_data.py --profile large
```
- 5 companies, 5,000 contacts, 25,000 CRM leads
- ~51,000 total records
- Generation time: ~56 seconds

### XLarge (Performance Test)
```bash
python3 generate_csv_data.py --profile xlarge
```
- 10 companies, 50,000 contacts, 250,000 CRM leads
- ~400,000+ total records
- Generation time: ~10+ minutes

## Custom Configuration

### Override Individual Parameters

```bash
python3 generate_csv_data.py \
  --profile medium \
  --companies 5 \
  --contacts 500 \
  --employees 25 \
  --products 300 \
  --product-categories 20 \
  --crm-leads 2000 \
  --sales-orders 400 \
  --purchase-orders 200
```

### Edit Configuration File

Modify `data_profiles.json` to create custom profiles:

```json
{
  "custom": {
    "description": "My custom profile",
    "companies": 4,
    "contacts_per_company": 200,
    "employees_per_company": 15,
    "products": 250,
    "product_categories": 12,
    "crm_leads_per_company": 1000,
    "sales_orders_per_company": 300,
    "invoices_ratio": 0.7,
    "credit_notes_ratio": 0.05,
    "purchase_orders_per_company": 150,
    "vendor_bills_ratio": 0.6
  }
}
```

Then use:
```bash
python3 generate_csv_data.py --profile custom
```

## Configuration Parameters Explained

| Parameter | Description | Example |
|-----------|-------------|---------|
| `companies` | Number of companies to create | 2 |
| `contacts_per_company` | Customer contacts per company | 15 |
| `employees_per_company` | Employees per company | 3 |
| `products` | Total product catalog size | 60 |
| `product_categories` | Product category count | 7 |
| `crm_leads_per_company` | CRM opportunities per company | 50 |
| `sales_orders_per_company` | Sales orders per company | 15 |
| `invoices_ratio` | % of sales orders to invoice | 0.7 (70%) |
| `credit_notes_ratio` | % of invoices with credit notes | 0.05 (5%) |
| `purchase_orders_per_company` | Purchase orders per company | 15 |
| `vendor_bills_ratio` | % of POs to convert to bills | 0.6 (60%) |

## Output Files

### Generated CSV Files (Phase 1 & 2)

Located in `/tmp/odoo_csv_data/`:

1. `01_companies.csv` - Company records
2. `02_product_categories.csv` - Product categories
3. `03_products.csv` - Product catalog
4. `04_employees.csv` - Employee users
5. `05_departments.csv` - Company departments
6. `06_contacts.csv` - Customer/vendor contacts
7. `06_crm_leads.csv` - CRM opportunities
8. `07_sales_orders.csv` - Sales quotations/orders
9. `08_payments.csv` - Payment records
10. `09_invoices.csv` - Customer invoices
11. `10_purchase_orders.csv` - Purchase orders
12. `11_vendor_bills.csv` - Vendor bills

### Incremental CSV Files (Phase 4)

Located in `/tmp/odoo_csv_data_incremental/`:

1. `06_contacts_incremental.csv` - Contact updates + new contacts
2. `06_crm_leads_incremental.csv` - CRM lead updates + new leads
3. `09_invoices_incremental.csv` - Invoice status updates

## Advanced Usage

### Validate Data Before Import

```bash
python3 validate_enhanced_data.py
```

Checks:
- CSV file existence and structure
- Required field presence
- Data type validation
- Reference integrity

### Full Automated Workflow

```bash
python3 run_enhanced_workflow.py
```

Or use shell script:
```bash
./test_enhanced_workflow.sh
```

Executes complete workflow:
1. Generate base CSV data
2. Generate enhanced data
3. Validate data
4. Import into Odoo
5. Display summary report

### Create Fresh Database

```bash
python3 create_fresh_database.py
```

Drops and recreates `odoo_db` database for clean testing.

⚠️ **Warning:** This permanently deletes all data in the database.

## Troubleshooting

### Import Errors: "bool has no len()"

**Cause:** Duplicate external IDs from previous imports

**Solution:** The import script has error tolerance - it continues importing other models and reports conflicts. To start fresh:

```bash
# Option 1: Drop and recreate database
python3 create_fresh_database.py

# Option 2: Use different external ID prefix
# Edit generate_csv_data.py and modify make_id() function
```

### Module Not Installed

**Error:** "The model crm.lead does not exist"

**Solution:** Install required apps in Odoo UI:
1. Navigate to http://localhost:8069/web#action=base.open_module_tree
2. Remove "Apps" filter
3. Search and install: CRM, Sales, Invoicing, Purchase

### Connection Refused

**Error:** "Connection refused to localhost:8069"

**Solution:** Ensure Odoo instance is running:
```bash
cd /Users/sharadkalya/workspace/odoo-local
./run-instance.sh odoo 8069 17
```

### Slow Import Performance

For large datasets (>50K records):
- Use smaller profile for testing: `--profile small`
- Import in batches by moving CSVs incrementally
- Ensure sufficient Docker memory allocation (8GB+ recommended)

## Data Characteristics

### Realistic Data with Faker

All generated data uses Faker library for realistic values:
- **Names:** Real-looking person/company names (no "user001" patterns)
- **Addresses:** Valid street addresses, cities, states, zip codes
- **Contacts:** Realistic email addresses and phone numbers
- **Dates:** Logical date progressions and business timelines
- **Amounts:** Realistic pricing and financial amounts

### Business Logic

- **CRM Leads:** Mix of stages (New, Qualified, Proposition, Won, Lost)
- **Sales Orders:** Progression from draft → sale → done
- **Invoices:** Various states (draft, posted, paid, overdue)
- **Payment Terms:** Net 15, Net 30, Net 45, Immediate Payment
- **Product Pricing:** Consistent cost/list price relationships
- **Customer Segmentation:** Gold (20%), Silver (30%), Bronze (50%)

## Performance Benchmarks

Tested on MacBook Pro M1:

| Profile | Records | Generation | Import | Total |
|---------|---------|------------|--------|-------|
| Small | ~150 | 6s | 8s | 14s |
| Medium | ~5K | 14s | 45s | 59s |
| Large | ~51K | 56s | 6m | 7m |
| XLarge | ~400K+ | 10m+ | 60m+ | 70m+ |

## Requirements

- Python 3.8+
- Faker library: `pip install faker`
- Running Odoo 17 instance
- Odoo apps installed: CRM, Sales, Invoicing, Purchase, Accounting

## Database Connection

Default configuration (edit in scripts if different):

```python
ODOO_URL = 'http://localhost:8069'
ODOO_DB = 'odoo_db'
ODOO_USERNAME = 'admin@test.com'
ODOO_PASSWORD = 'password'
```

## Support Scripts

- `check_module_status.py` - Verify installed Odoo modules
- `upgrade_module.py` - Upgrade Odoo module after changes
- `validate_enhanced_data.py` - Pre-import data validation

## License

MIT License - Free to use and modify.
