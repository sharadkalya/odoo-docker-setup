# Enhanced Odoo Data Generation - Quick Reference

## 🚀 Quick Start

```bash
cd /Users/sharadkalya/workspace/odoo-local/test-scripts
python3 run_enhanced_workflow.py
```

This single command runs the complete workflow:
1. ✓ Generate base CSVs
2. ✓ Generate enhanced CSVs
3. ✓ Import to Odoo
4. ✓ Validate data

---

## 📊 What Gets Generated

### Base Data (from `generate_csv_data.py`)
- 2 Companies
- 4 Taxes
- 7 Product Categories
- 60 Products
- 6 Employees
- 30 Contacts (basic)
- 40 CRM Leads (basic)
- 30 Sales Orders
- ~90 Order Lines
- 21 Invoices (basic)

### Enhanced Data (from `generate_enhanced_data.py`)
- **30 Contacts** → + Industry, City, State, Country
- **100 CRM Leads** → + Won/Lost/Stuck states, Loss reasons, Close dates
- **113 Customer Invoices** → + Payment states (paid/overdue/partial/cancelled)
- **6 Credit Notes** → New! Linked refunds
- **26 Purchase Orders** → New! Vendor orders
- **20 Vendor Bills** → New! Linked to POs
- **Customer Payments** → New! For paid invoices
- **Vendor Payments** → New! For paid bills

---

## 📁 CSV Files Generated

```
/tmp/odoo_csv_data/
├── 01_companies.csv
├── 02_taxes.csv
├── 03_categories.csv
├── 04_products.csv
├── 05_employees.csv
├── 06_contacts_enhanced.csv        ← ENHANCED
├── 06_crm_leads_enhanced.csv       ← ENHANCED
├── 07_sales_orders.csv
├── 08_order_lines.csv
├── 09_invoices_enhanced.csv        ← ENHANCED
├── 10_invoice_lines.csv
├── 12_credit_notes.csv             ← NEW
├── 13_purchase_orders.csv          ← NEW
├── 14_vendor_bills.csv             ← NEW
├── 15_customer_payments.csv        ← NEW
└── 16_vendor_payments.csv          ← NEW
```

---

## 🎯 Business Realism Features

### CRM Pipeline
- 25% Won opportunities (probability = 100)
- 33% Lost opportunities (probability = 0) + loss reasons
- 12% Stuck/dormant (probability = 25)
- 30% Active (probability = 10-75%)

### Invoice Payment States
- 60% Paid
- 25% Overdue (past due date)
- 10% Partial payment
- 5% Cancelled

### Purchase & Vendor Layer
- Purchase orders for suppliers
- Vendor bills linked to POs
- Payment tracking for vendor bills

### Customer Segmentation
- Industry classification (in comment field)
- Geographic data (city, state, country)
- Full contact information

---

## 🔧 Individual Commands

### Generate Only
```bash
# Base data
python3 generate_csv_data.py

# Enhanced data (requires base CSVs first)
python3 generate_enhanced_data.py
```

### Import Only
```bash
# Import with strict order enforcement
python3 import_enhanced_data.py
```

### Validate Only
```bash
# Check business rules after import
python3 validate_enhanced_data.py
```

---

## ✅ Validation Thresholds

| Metric | Target | Typical Result |
|--------|--------|----------------|
| Customer Invoices | 80-120 | ~113 |
| Credit Notes | ≥5 | ~6 |
| Purchase Orders | ≥15 | ~26 |
| Vendor Bills | ≥10 | ~20 |
| Lost CRM % | 25-40% | ~33% |
| Paid Invoices % | 55-65% | ~60% |
| Overdue Invoices | ≥20 | ~29 |

---

## 🎨 Odoo UI Access

**URL:** http://localhost:8069
**Database:** odoo_db
**User:** admin@test.com
**Password:** password

### View Data In
- **CRM** → Pipeline (all states visible)
- **Sales** → Orders (30 orders)
- **Purchase** → Orders (26 POs)
- **Accounting** → Invoices (113 customer invoices)
- **Accounting** → Credit Notes (6 refunds)
- **Accounting** → Bills (20 vendor bills)
- **Contacts** → Customers (with segmentation)

**Tip:** Remove "My Pipeline" filter to see all CRM data

---

## 🛠️ Configuration

### Change Odoo Connection
Edit in scripts:
```python
ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_db"
ODOO_USER = "admin@test.com"
ODOO_PASSWORD = "password"
```

### Change Data Volumes
In `generate_enhanced_data.py`:
```python
# Invoices per company
num_invoices = random.randint(50, 60)  # Current

# CRM leads per company
for i in range(50):  # Current = 50 per company
```

### Change Validation Thresholds
In `validate_enhanced_data.py`:
```python
THRESHOLDS = {
    'min_invoices': 80,
    'max_invoices': 120,
    ...
}
```

---

## ⚠️ Important Notes

### CSV File Usage
The enhanced workflow uses these files:
- ✓ `06_contacts_enhanced.csv` (NOT `06_contacts.csv`)
- ✓ `06_crm_leads_enhanced.csv` (NOT `06_crm_leads.csv`)
- ✓ `09_invoices_enhanced.csv` (NOT `09_invoices.csv`)

### Import Order
**Critical:** Import must follow dependency order or will abort:
1. Base data (companies → taxes → products → employees)
2. Contacts (enhanced)
3. CRM (enhanced)
4. Sales orders → order lines
5. Purchase orders
6. Invoices → lines
7. Credit notes
8. Vendor bills
9. Payments

### Foreign Key Validation
The system **ABORTS** on:
- Missing required files
- Invalid external IDs
- Broken FK references
- Odoo validation errors

---

## 📖 Full Documentation

See `README_ENHANCED.md` for complete details on:
- Technical architecture
- Field naming conventions
- Product transformation logic
- Error handling
- Troubleshooting
- Future enhancements

---

## 🎯 Common Tasks

### Fresh Import on New Database
```bash
# Complete workflow
python3 run_enhanced_workflow.py
```

### Regenerate Only Enhanced Data
```bash
# Keep base CSVs, regenerate enhanced
python3 generate_enhanced_data.py
python3 import_enhanced_data.py
python3 validate_enhanced_data.py
```

### Just Check Current Data
```bash
# Validate without reimport
python3 validate_enhanced_data.py
```

### View CSV Samples
```bash
# Quick peek at generated data
head -5 /tmp/odoo_csv_data/06_crm_leads_enhanced.csv
head -5 /tmp/odoo_csv_data/09_invoices_enhanced.csv
head -5 /tmp/odoo_csv_data/12_credit_notes.csv
```

---

## 📊 Expected Runtime

| Operation | Time |
|-----------|------|
| Base generation | ~2 seconds |
| Enhanced generation | ~1 second |
| Import (all CSVs) | ~30-60 seconds |
| Validation | ~5 seconds |
| **Total workflow** | **~40-70 seconds** |

---

## 🆘 Quick Troubleshooting

### Problem: "File not found"
**Solution:** Run `python3 generate_csv_data.py` first

### Problem: Foreign key error during import
**Solution:** Check CSV files exist and external IDs match

### Problem: Validation failed
**Solution:** Check thresholds in `validate_enhanced_data.py`

### Problem: Can't see data in Odoo UI
**Solution:** 
1. Check company filter (switch to generated companies)
2. Remove "My Pipeline" filter in CRM
3. Run `python3 fix_ui_visibility.py`

---

## 📝 Sample Data Statistics

After successful run:
- **Total Records:** ~400+
- **Companies:** 2
- **Contacts:** 30 (20 customers, 10 suppliers)
- **Employees:** 6
- **Products:** 60
- **CRM Leads:** 100
- **Sales Orders:** 30
- **Purchase Orders:** 26
- **Customer Invoices:** 113
- **Credit Notes:** 6
- **Vendor Bills:** 20
- **Payments:** 60+

---

**Last Updated:** December 2024
**Compatible:** Odoo 16.0, 17.0
**Status:** Production Ready ✓
