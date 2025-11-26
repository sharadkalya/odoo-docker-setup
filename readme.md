# Odoo Bulk Data Populator

Docker-based Odoo 17 setup with a modular bulk data generator for creating realistic ERP demo data.

## What It Does

Generates large volumes of realistic business data:
- **Sales Users** - Multiple salespersons with proper permissions
- **Partners** - Customers (70%) and suppliers (30%) with contact details
- **CRM Leads** - Leads and opportunities with realistic stages
- **Sales Orders** - Orders with line items, distributed across users, various states
- **Purchase Orders** - POs linked to suppliers with source documents
- **Invoices** - Customer invoices and vendor bills (80% posted with numbers)
- **Payments** - Payment records reconciled with 60% of invoices

## Prerequisites

- Docker and Docker Compose installed
- 8GB+ RAM allocated to Docker (16GB for large datasets)
- Odoo accessible at `http://localhost:8069`

## Quick Start

### 1. Start Odoo

```bash
./run-instance.sh odoo 8069 17
```

Wait 30 seconds for Odoo to fully start.

### 2. Install Required Apps

Open `http://localhost:8069` and install:
- CRM
- Sales Management  
- Purchase Management
- Accounting

### 3. Install Bulk Data Populator Module

1. Enable Developer Mode: **Settings** → Activate developer mode
2. **Apps** → **⋮** → **Update Apps List**
3. Remove "Apps" filter, search "**Bulk Data Populator**", click **Install**

### 4. Generate Data

**Via UI (Easiest):**
- **Settings** → **Bulk Data Tools** → **Generate Demo Data**
- Choose profile: Small (100 each) / Medium (5K-10K) / Large (20K-50K)
- Click **Run Bulk Population**

**Via Script (Recommended for large volumes):**
```bash
cd test-scripts
python3 run_populator.py
```

## Available Scripts

All test scripts are in `test-scripts/` directory:

### Core Scripts

**`test_bulk_generator.py`** - Quick test with 100 records per module
```bash
cd test-scripts
python3 test_bulk_generator.py
```
Takes ~15 seconds. Validates all generators work correctly.

**`run_populator.py`** - Run with custom profile
```bash
cd test-scripts
python3 run_populator.py
```
Edit the file to change profile (small/medium/large) or set custom counts.

**`verify_fixes.py`** - Verify data quality
```bash
cd test-scripts
python3 verify_fixes.py
```
Checks:
- Sales orders distributed across multiple users
- Invoices have payment records
- Data looks realistic

**`check_generation_status.py`** - Check current data counts
```bash
cd test-scripts
python3 check_generation_status.py
```

**`upgrade_module.py`** - Upgrade module after code changes
```bash
cd test-scripts
python3 upgrade_module.py
```

### Shell Scripts

**`run-instance.sh`** - Start Odoo container
```bash
./run-instance.sh <name> <port> <version>
# Example: ./run-instance.sh odoo 8069 17
```

**`init_bulk_data.sh`** - Initialize database with bulk data
```bash
./init_bulk_data.sh
```

## Data Profiles

**Small (Test)** - ~100 records each, 15 seconds
- 10 users, 100 partners, 100 leads, 100 sales, 100 POs, 100 invoices

**Medium (Demo)** - ~30K total records, 5-10 minutes  
- 20 users, 5K partners, 2K leads, 10K sales, 5K POs, 8K invoices

**Large (Stress Test)** - ~150K+ records, 30-60 minutes
- 50 users, 20K partners, 10K leads, 50K sales, 25K POs, 40K invoices

## Architecture

```
extra-addons/bulk_data_populator/
├── generators/               # Modular generators
│   ├── utils.py             # Common utilities
│   ├── user_generator.py    # Sales users
│   ├── partner_generator.py # Customers/suppliers
│   ├── crm_lead_generator.py
│   ├── sales_order_generator.py
│   ├── purchase_order_generator.py
│   ├── invoice_generator.py
│   └── payment_generator.py # NEW: Payment reconciliation
├── models/
│   └── bulk_populator_controller.py  # Orchestrator
└── data/                    # UI views and actions
```

**Key Features:**
- Per-batch error handling (9000/10000 records saved if batch 6 fails)
- Only standard Odoo fields (no custom fields)
- Disables interfering cron jobs during generation
- Realistic data: UTC timezone, invoice numbers, source documents, varied names

## Monitoring

**View logs:**
```bash
docker logs -f odoo_app | grep bulk_data_populator
```

**Check resource usage:**
```bash
docker stats odoo_app
```

**Verify in Odoo UI:**
- Contacts → See customers/suppliers
- Sales → Orders (check different users as salesperson)
- Accounting → Invoices (check payment column shows "Paid" for ~60%)

## Troubleshooting

**Module not visible:** 
```bash
docker restart odoo_app
# Wait 30 seconds, then: Apps → Update Apps List
```

**Out of memory:**
- Increase Docker RAM to 8GB+ (Docker Desktop → Settings → Resources)
- Use smaller profile

**Slow performance:**
- Start with Small profile to test
- Monitor with `docker stats odoo_app`
- Large profile should run at 80-100% CPU

## Technical Details

- **Batch Processing**: Uses configurable batch sizes (500-1000 records)
- **Error Recovery**: Continues on failure, logs errors
- **Performance**: ~1000 partners/min, ~500 orders/min, ~400 invoices/min
- **Commits**: Per-batch commits for data safety
- **Standard Fields**: Only uses Odoo's built-in fields

## Documentation

- `ISSUE_RESOLUTION_SUMMARY.md` - Details on user distribution and payment fixes
- `IMPLEMENTATION_SUMMARY.md` - Technical implementation details  
- `TESTING_CHECKLIST.md` - Manual testing checklist
- `STATUS_AND_DATES_SUMMARY.md` - Development timeline

## Quick Commands

```bash
# Start Odoo
./run-instance.sh odoo 8069 17

# Run quick test (100 records)
cd test-scripts && python3 test_bulk_generator.py

# Generate medium dataset
cd test-scripts && python3 run_populator.py

# Verify data quality
cd test-scripts && python3 verify_fixes.py

# Check logs
docker logs -f odoo_app

# Restart Odoo
docker restart odoo_app

# Stop everything
docker compose down
```

## Success Indicators

✅ No errors in logs  
✅ Progress messages appear regularly  
✅ Sales orders distributed across 10+ users  
✅ ~60% of invoices show as "Paid"  
✅ All modules complete with record counts matching expectations
