# Odoo Data Generator

Generate realistic Odoo test data with one command using CSV + Faker.

## Quick Start (3 Steps)

```bash
# 1. Start Odoo
./run-instance.sh odoo 8069 17

# 2. Install apps in UI: CRM, Sales, Invoicing, Purchase, Accounting
#    → http://localhost:8069

# 3. Generate and import data (one command!)
cd test-scripts
./generate_and_import.sh small
```

**Done!** View data at http://localhost:8069 (admin@test.com / password)

---

## Commands Cheat Sheet

```bash
# Generate & Import (all-in-one)
./generate_and_import.sh small      # 150 records, ~6s
./generate_and_import.sh medium     # 5K records, ~14s
./generate_and_import.sh large      # 51K records, ~56s
./generate_and_import.sh xlarge     # 400K+ records, ~10m

# Incremental Updates (simulate business progression)
./generate_and_import.sh --incremental  # Update 95 records, insert 30 new

# Fresh Database (clean start)
python3 create_fresh_database.py

# Custom Volumes
python3 generate_csv_data.py --companies 5 --contacts 1000 --crm-leads 5000
python3 generate_enhanced_data.py
python3 import_enhanced_data.py

# Docker
./run-instance.sh odoo 8069 17      # Start
docker restart odoo_app             # Restart
docker logs -f odoo_app             # Logs
docker stats odoo_app               # Resources
```

---

## What You Get

| Data Type | Small | Medium | Large |
|-----------|-------|--------|-------|
| Companies | 2 | 3 | 5 |
| Contacts | 30 | 300 | 5,000 |
| Products | 60 | 200 | 1,000 |
| CRM Leads | 100 | 1,500 | 25,000 |
| Sales Orders | 30 | 600 | 10,000 |
| Invoices | ~21 | ~420 | ~7,000 |

**Features:** Realistic Faker names/addresses, CRM progressions, invoice states, payment reconciliation

---

## Prerequisites

```bash
pip install faker
```

Docker + Odoo 17 running + Apps installed (CRM, Sales, Invoicing, Purchase, Accounting)

---

## Configuration

**Edit `data_profiles.json` for custom profiles:**

```json
{
  "custom": {
    "companies": 4,
    "contacts_per_company": 200,
    "products": 250,
    "crm_leads_per_company": 1000
  }
}
```

Then: `./generate_and_import.sh custom`

**CLI Override:**
```bash
python3 generate_csv_data.py --profile medium --companies 5 --contacts 500
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Import errors "bool has no len()" | Normal - duplicate IDs skipped. Use `create_fresh_database.py` for clean start |
| "Connection refused" | Start Odoo: `./run-instance.sh odoo 8069 17` |
| "Model does not exist" | Install apps in Odoo UI (CRM, Sales, Invoicing, etc.) |
| Missing Faker | `pip install faker` |
| Slow performance | Use smaller profile, allocate 8GB+ RAM to Docker |

---

## How It Works

1. **generate_csv_data.py** → Creates 12 CSV files with base data (companies, contacts, products, etc.)
2. **generate_enhanced_data.py** → Adds business logic (segmentation, CRM outcomes, invoice states)
3. **validate_enhanced_data.py** → Validates CSV structure and relationships
4. **import_enhanced_data.py** → Imports via XML-RPC bulk load

**Output:** `/tmp/odoo_csv_data/` (CSV files)

**No custom Odoo module needed** - pure CSV + XML-RPC approach

---

## Advanced

**Incremental Updates** (update existing + insert new records):
```bash
python3 generate_incremental_data.py
```
Updates: 15 contacts, 30 CRM leads, 50 invoices  
Inserts: 10 contacts, 20 CRM leads

**Manual Steps** (if not using all-in-one script):
```bash
python3 generate_csv_data.py --profile small
python3 generate_enhanced_data.py
python3 validate_enhanced_data.py
python3 import_enhanced_data.py
```

---

## Output Files

`/tmp/odoo_csv_data/`:
- 01_companies.csv, 02_product_categories.csv, 03_products.csv
- 04_employees.csv, 05_departments.csv, 06_contacts.csv
- 06_crm_leads.csv, 07_sales_orders.csv, 08_payments.csv
- 09_invoices.csv, 10_purchase_orders.csv, 11_vendor_bills.csv

---

## More Info

**Detailed docs:** `test-scripts/README.md`

**Connection settings** (edit in scripts if different):
- URL: http://localhost:8069
- DB: odoo_db
- User: admin@test.com / password
