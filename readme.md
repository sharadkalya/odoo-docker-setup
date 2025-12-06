# Odoo Bulk Data Populator

Docker-based Odoo 17 setup with a modular bulk data generator for creating realistic multi-company ERP demo data.

## What It Does

Generates large volumes of realistic business data across multiple companies:
- **Companies** - 2-4 companies with full tax infrastructure
- **Sales Users** - Multiple salespersons distributed across companies
- **Partners** - Customers (70%) and suppliers (30%) with contact details
- **CRM Leads** - Leads and opportunities distributed across companies
- **Sales Orders** - Orders with line items, distributed across users and companies
- **Purchase Orders** - POs linked to suppliers with source documents
- **Invoices** - Customer invoices and vendor bills (80% posted with numbers)
- **Payments** - Payment records reconciled with invoices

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

**Via Test Scripts (Recommended):**
```bash
# Generate fresh data
python3 test-scripts/generate_fresh_data.py

# Verify generation
python3 test-scripts/verify_bulk_generation.py
```

## Test Scripts

All test scripts are in `test-scripts/` directory with connection to:
- **URL:** http://localhost:8069
- **Database:** odoo_db
- **Credentials:** admin@test.com / password

### Core Scripts

**`generate_fresh_data.py`** - Clean and generate fresh bulk data
```bash
python3 test-scripts/generate_fresh_data.py
```
- Cleans old generated users (*.%@company.com pattern)
- Creates new bulk data populator with 'small' profile
- Runs the population process

**`verify_bulk_generation.py`** - Comprehensive verification (8 checks)
```bash
python3 test-scripts/verify_bulk_generation.py
```

**Part 1: Multi-Company Distribution**
- Companies exist and are properly configured
- Users distributed across companies
- Partners distribution across companies
- Sales orders distributed across companies
- Multiple salesmen assigned to orders (not just Administrator)

**Part 2: Data Relationships**
- Products → Categories linkage
- Sales Orders → Customers linkage
- Sales Orders → Order Lines linkage
- Order Lines → Products linkage
- Invoice generation status
- Product invoice policies

**Exit codes:**
- `0` - All or most checks passed
- `1` - Significant issues found

**`test_invoice_generation.py`** - Test invoice infrastructure
```bash
python3 test-scripts/test_invoice_generation.py
```
Checks if companies have proper journals for invoice generation:
- Lists all companies and their journals
- Verifies sale and purchase journals exist
- Attempts to create a test invoice
- Diagnoses missing journal issues

**`add_journals_to_companies.py`** - Fix missing journals
```bash
python3 test-scripts/add_journals_to_companies.py
```
Retroactively adds journals to companies that don't have them.
Use this if invoice generation fails with "No journal could be found" errors.

**`generate_medium_data.py`** - Test with medium dataset
```bash
python3 test-scripts/generate_medium_data.py
```
Generates medium-sized data (5K-10K records) and monitors for errors.

**`test_user_company_assignment.py`** - Debug user company assignment
```bash
python3 test-scripts/test_user_company_assignment.py
```
Tests Odoo's user company assignment capability:
- Creates test user with specific company
- Verifies company_id is set correctly
- Tests post-creation company update
- Confirms Odoo API supports multi-company users

**`upgrade_module.py`** - Reload module without restart
```bash
python3 test-scripts/upgrade_module.py
```
Upgrades bulk_data_populator module via XML-RPC without restarting Odoo.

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

## Typical Workflows

### Fresh Start + Verification
```bash
# 1. Generate fresh data
python3 test-scripts/generate_fresh_data.py

# 2. Wait for generation to complete
sleep 3

# 3. Verify everything works
python3 test-scripts/verify_bulk_generation.py
```

### After Code Changes
```bash
# 1. Restart Odoo container (recommended)
docker restart odoo_app && sleep 25

# OR upgrade module (faster but may not reload all changes)
python3 test-scripts/upgrade_module.py

# 2. Generate and verify
python3 test-scripts/generate_fresh_data.py
sleep 3
python3 test-scripts/verify_bulk_generation.py
```

### Debug User Issues
```bash
python3 test-scripts/test_user_company_assignment.py
```

## Data Profiles

**Small (Test)** - ~100 records each, 15-30 seconds
- 3 companies, 12 users, 100 partners, 100 leads, 100 sales, 100 POs, 100 invoices

**Medium (Demo)** - ~30K total records, 5-10 minutes  
- 3 companies, 20 users, 5K partners, 2K leads, 10K sales, 5K POs, 8K invoices

**Large (Stress Test)** - ~150K+ records, 30-60 minutes
- 5 companies, 50 users, 20K partners, 10K leads, 50K sales, 25K POs, 40K invoices

## Architecture

```
extra-addons/bulk_data_populator/
├── generators/               # Modular generators
│   ├── utils.py             # Common utilities
│   ├── company_generator.py # Multi-company setup
│   ├── user_generator.py    # Sales users (distributed across companies)
│   ├── partner_generator.py # Customers/suppliers
│   ├── crm_lead_generator.py
│   ├── sales_order_generator.py
│   ├── purchase_order_generator.py
│   ├── invoice_generator.py
│   └── payment_generator.py
├── models/
│   └── bulk_populator_controller.py  # Orchestrator
└── data/                    # UI views and actions

test-scripts/                # Test and verification scripts
├── generate_fresh_data.py
├── verify_bulk_generation.py
├── test_user_company_assignment.py
└── upgrade_module.py
```

**Key Features:**
- Multi-company support with proper tax infrastructure
- Per-batch error handling (9000/10000 records saved if batch 6 fails)
- Only standard Odoo fields (no custom fields)
- Disables interfering cron jobs during generation
- Realistic data: UTC timezone, invoice numbers, source documents, varied names
- User distribution across companies (round-robin)
- Unique user logins with index: firstname.lastname.N@company.com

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
- Sales → Orders (check different users as salesperson across companies)
- Accounting → Invoices (check payment column shows "Paid" for reconciled invoices)

## Troubleshooting

### Module not visible
```bash
docker restart odoo_app
# Wait 30 seconds, then: Apps → Update Apps List
```

### Out of memory
- Increase Docker RAM to 8GB+ (Docker Desktop → Settings → Resources)
- Use smaller profile

### Slow performance
- Start with Small profile to test
- Monitor with `docker stats odoo_app`
- Large profile should run at 80-100% CPU

### Salesman always shows Administrator
This was a bug in user distribution - fixed in latest version:
- **Root cause:** Duplicate login check was reusing old users with wrong company
- **Fix:** Unique logins with index (firstname.lastname.N@company.com)
- **Verify:** Run `python3 test-scripts/verify_bulk_generation.py` - should show 10+ unique salesmen

### No invoices generated
Possible causes:
- Products with 'delivery' invoice policy (should be 'order')
- Controller passing count=0 to invoice generator
- Check with verification script

## Multi-Company Implementation

### How It Works

1. **Company Generation** - Creates 2-5 companies with:
   - Company record (res.company)
   - Partner record
   - Basic tax infrastructure
   - Tax groups (matching country)
   - Sales and purchase taxes

2. **User Distribution** - Sales users distributed across companies:
   - Round-robin assignment
   - Unique logins with index
   - Single company per user
   - Pre-fetched permission groups for performance

3. **Data Distribution**:
   - CRM Leads: Distributed across companies
   - Sales Orders: Company determined by salesman's company
   - Purchase Orders: Distributed across companies
   - Invoices: Follow order's company

### Tax Infrastructure

Each generated company gets:
- Tax Group (with matching country_id)
- Sales Tax (15%)
- Purchase Tax (15%)

Products use company-specific taxes to ensure:
- Sales orders can be created in any company
- No tax compatibility errors
- Proper multi-company isolation

### Key Learnings

**Multi-company in Odoo requires more than just creating res.company records.**

Each company needs:
- Tax Groups (with matching country_id)
- Taxes (sales/purchase) linked to tax groups
- Chart of Accounts
- Fiscal Positions
- Payment Terms
- Warehouses
- Pricelists

The generator creates companies with basic tax infrastructure. For full production use, consider:
- Installing chart of accounts template for each company
- Setting up fiscal positions
- Configuring warehouses per company
- Creating company-specific pricelists

## Technical Details

- **Batch Processing**: Uses configurable batch sizes (500-1000 records)
- **Error Recovery**: Continues on failure, logs errors
- **Performance**: ~1000 partners/min, ~500 orders/min, ~400 invoices/min
- **Commits**: Per-batch commits for data safety
- **Standard Fields**: Only uses Odoo's built-in fields
- **User Generator**: Pre-fetches groups, round-robin company assignment
- **Unique Logins**: firstname.lastname.INDEX@company.com format

## Quick Commands Reference

```bash
# Docker Management
./run-instance.sh odoo 8069 17        # Start Odoo
docker restart odoo_app                # Restart Odoo
docker logs -f odoo_app                # View logs
docker stats odoo_app                  # Check resources
docker compose down                    # Stop everything

# Data Generation
python3 test-scripts/generate_fresh_data.py     # Generate fresh data
python3 test-scripts/verify_bulk_generation.py  # Verify 8 checks

# Development
python3 test-scripts/upgrade_module.py          # Reload module
python3 test-scripts/test_user_company_assignment.py  # Debug users

# Manual Testing
# Access Odoo UI at http://localhost:8069
# Login: admin@test.com / password
# Check: Contacts, Sales Orders, Invoices, CRM Leads
```

## Success Indicators

✅ No errors in logs  
✅ Progress messages appear regularly  
✅ Sales orders distributed across 10+ users (not just Administrator)  
✅ Sales orders distributed across 3+ companies  
✅ Users distributed across companies (verify with script)  
✅ Invoices generated for orders with 'order' policy  
✅ All 8 verification checks pass  
✅ All modules complete with record counts matching expectations

## Notes

- Test scripts are designed for **internal test data generation only**
- Focus on simplicity over robustness
- All scripts use Python 3 and xmlrpc.client
- No external dependencies required
- Update connection settings in scripts if your setup differs
