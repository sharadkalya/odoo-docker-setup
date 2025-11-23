# Bulk Data Populator for Odoo 17

A comprehensive Odoo module for generating large volumes of realistic demo data using pure ORM operations. Perfect for stress testing, demo environments, and development.

## Features

- 🎯 **Pure ORM Operations** - No raw SQL, all data generated using Odoo's ORM
- 📊 **Multiple Modules** - Generates data for Partners, CRM, Sales, Purchase, and Accounting
- 🔄 **Chunked Processing** - Memory-efficient batch processing for large datasets
- 🎲 **Realistic Data** - Randomized but realistic data with proper relationships
- 🖥️ **Dual Interface** - UI wizard and shell script for flexibility
- ⚡ **Configurable Profiles** - Small, Medium, Large, or Custom data volumes

## What Gets Generated

| Data Type | Description |
|-----------|-------------|
| **Partners** | Customer and supplier records with contact info, addresses |
| **CRM Leads** | Leads and opportunities linked to customers |
| **Sales Orders** | Orders with multiple line items, various states (draft, sale, cancel) |
| **Purchase Orders** | Purchase orders linked to suppliers |
| **Invoices** | Customer invoices and vendor bills |
| **Products** | Demo product catalog (auto-created if needed) |

## Module Structure

```
bulk_data_populator/
├── __manifest__.py           # Module configuration
├── __init__.py              # Module initialization
├── README.md                # This file
├── models/
│   ├── __init__.py
│   └── bulk_populator.py    # Main logic (900+ lines)
│       ├── BulkDataPopulator (TransientModel)
│       └── BulkDataPopulatorWizard (UI)
└── data/
    ├── bulk_data_populator_views.xml      # Wizard form view
    └── bulk_data_populator_actions.xml    # Menu and actions
```

## Prerequisites

### Docker Environment

- Docker and Docker Compose installed
- Odoo 17 running in Docker
- `extra-addons` folder mounted to `/mnt/extra-addons` in container

### Odoo Configuration

Your `docker-compose.yml` should have:

```yaml
services:
  odoo-app:
    container_name: odoo-app
    volumes:
      - ./extra-addons:/mnt/extra-addons
    # ... other configuration
```

### Required Odoo Apps

Install these apps before using the module:
- **CRM** - For lead generation
- **Sales** - For sales order generation
- **Purchase** - For purchase order generation
- **Accounting** - For invoice generation

## Installation

### Step 1: Place Module in extra-addons

The module should be in:
```
odoo-local/
├── docker-compose.yml
└── extra-addons/
    └── bulk_data_populator/  ← This module
```

### Step 2: Start Docker

```bash
cd odoo-local/
docker compose up -d
```

### Step 3: Create Database (if needed)

1. Navigate to `http://localhost:8069`
2. Create database `odoo_db` (or your preferred name from docker-compose.yml)
3. Install base apps

### Step 4: Install Required Apps

From Odoo UI:
1. Go to **Apps**
2. Install: CRM, Sales, Purchase, Accounting

### Step 5: Install Bulk Data Populator

1. Go to **Apps** → **Update Apps List**
2. Search for "Bulk Data Populator"
3. Click **Install**

## Usage

### Option A: UI Wizard (Recommended for Manual Use)

1. Navigate to **Settings** → **Bulk Data Tools** → **Generate Demo Data**
2. Select a profile:
   - **Small (Test)**: ~10K records - Quick testing
   - **Medium (Demo)**: ~100K records - Realistic demo
   - **Large (Stress Test)**: ~500K+ records - Performance testing
   - **Custom**: Specify your own counts
3. Toggle which data types to generate
4. Click **Run Bulk Population**

![Wizard Interface](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCI+PHJlY3Qgd2lkdGg9IjEwMCIgaGVpZ2h0PSIxMDAiIGZpbGw9IiNmMGYwZjAiLz48dGV4dCB4PSI1MCIgeT0iNTAiIGZvbnQtc2l6ZT0iMTQiIHRleHQtYW5jaG9yPSJtaWRkbGUiPldpemFyZCBVSTwvdGV4dD48L3N2Zz4=)

### Option B: Shell Script (Recommended for Automation)

#### Method 1: From Host Machine

```bash
cd odoo-local/
docker exec -i odoo-app python3 /usr/bin/odoo shell -d odoo_db \
  --db_host=odoo-db --db_port=5432 \
  --db_user=odoo --db_password=odoo \
  < run_via_shell.py
```

#### Method 2: Copy to Container

```bash
docker cp run_populator.py odoo-app:/tmp/
docker exec -i odoo-app python3 /usr/bin/odoo shell -d odoo_db \
  --db_host=odoo-db --db_port=5432 \
  --db_user=odoo --db_password=odoo \
  < /tmp/run_via_shell.py
```

#### Method 3: Using Module's Copy

```bash
docker exec -i odoo-app python3 /usr/bin/odoo shell -d odoo_db \
  --db_host=odoo-db --db_port=5432 \
  --db_user=odoo --db_password=odoo \
  < /mnt/extra-addons/bulk_data_populator/run_via_shell.py
```

### Customizing Shell Script

Edit `run_populator.py` and adjust the configuration:

```python
# SMALL TEST PROFILE (~10K records)
PARTNER_COUNT = 1000
LEAD_COUNT = 1000
SALE_ORDER_COUNT = 5000
PURCHASE_ORDER_COUNT = 2000
INVOICE_COUNT = 3000

# MEDIUM DEMO PROFILE (~100K records) - DEFAULT
# PARTNER_COUNT = 10000
# LEAD_COUNT = 10000
# SALE_ORDER_COUNT = 50000
# PURCHASE_ORDER_COUNT = 20000
# INVOICE_COUNT = 30000

# LARGE STRESS TEST PROFILE (~500K+ records)
# PARTNER_COUNT = 50000
# LEAD_COUNT = 50000
# SALE_ORDER_COUNT = 200000
# PURCHASE_ORDER_COUNT = 100000
# INVOICE_COUNT = 150000
```

## Profile Details

### Small (Test) Profile
- **Total Records**: ~10,000
- **Generation Time**: 2-5 minutes
- **Use Case**: Quick testing, development

| Data Type | Count |
|-----------|-------|
| Partners | 1,000 |
| CRM Leads | 1,000 |
| Sales Orders | 5,000 |
| Purchase Orders | 2,000 |
| Invoices | 3,000 |

### Medium (Demo) Profile
- **Total Records**: ~100,000
- **Generation Time**: 15-30 minutes
- **Use Case**: Realistic demo environment

| Data Type | Count |
|-----------|-------|
| Partners | 10,000 |
| CRM Leads | 10,000 |
| Sales Orders | 50,000 |
| Purchase Orders | 20,000 |
| Invoices | 30,000 |

### Large (Stress Test) Profile
- **Total Records**: ~500,000+
- **Generation Time**: 1-3 hours
- **Use Case**: Performance testing, external sync stress testing

| Data Type | Count |
|-----------|-------|
| Partners | 50,000 |
| CRM Leads | 50,000 |
| Sales Orders | 200,000 |
| Purchase Orders | 100,000 |
| Invoices | 150,000 |

## Data Characteristics

### Partners
- 70% customers, 30% suppliers (configurable)
- Mix of companies and individuals
- Realistic names, emails, phone numbers
- US addresses with cities, streets, ZIP codes
- Both `customer_rank` and `supplier_rank` properly set

### CRM Leads
- Mix of leads and opportunities
- Linked to existing customers (70%)
- Expected revenue: $1,000 - $500,000
- Probabilities: 10%, 25%, 50%, 75%, 90%
- Dates distributed over last 180 days

### Sales Orders
- 1-5 line items per order
- Multiple products from catalog
- States: draft (20%), sale (70%), cancel (10%)
- Randomized quantities and prices
- Dates over last 180 days

### Purchase Orders
- 1-5 line items per order
- Linked to suppliers
- States: draft (20%), purchase (70%), cancel (10%)
- Realistic quantities and vendor pricing

### Invoices
- 60% customer invoices, 40% vendor bills
- 1-5 line items per invoice
- 70% posted, 30% draft
- Proper account assignments
- Dates over last 180 days

## Performance & Resource Usage

### Memory Considerations

The module uses **chunked batch processing** to avoid memory issues:

```python
# Configurable batch sizes (in bulk_populator.py)
PARTNER_BATCH_SIZE = 1000      # Partners per batch
SALE_ORDER_BATCH_SIZE = 500    # Orders per batch
PURCHASE_ORDER_BATCH_SIZE = 500
INVOICE_BATCH_SIZE = 600
LEAD_BATCH_SIZE = 800
```

After each batch:
- Data is committed to the database
- Memory is freed
- Progress is logged

### Expected Generation Times

Times are approximate and depend on hardware:

| Profile | Records | Time | Notes |
|---------|---------|------|-------|
| Small | 10K | 2-5 min | Quick test |
| Medium | 100K | 15-30 min | Standard demo |
| Large | 500K+ | 1-3 hours | Full stress test |

### Resource Requirements

**Recommended Docker Resources**:
- **CPU**: 4+ cores
- **RAM**: 8+ GB (16 GB for Large profile)
- **Disk**: 10+ GB free space

## Monitoring Progress

### View Logs

```bash
# Follow Odoo logs
docker logs -f odoo-app

# Look for lines like:
# INFO bulk_data_populator: Starting generation of 50000 partners...
# INFO bulk_data_populator: Creating partners 1 to 1000...
# INFO bulk_data_populator: Batch complete. Total created: 1000
```

### Check Record Counts

From Odoo shell:

```python
# Enter shell
docker exec -it odoo-app python3 /usr/bin/odoo shell -d odoo_db \
  --db_host=odoo-db --db_port=5432 \
  --db_user=odoo --db_password=odoo

# Count records
env['res.partner'].search_count([('customer_rank', '>', 0)])  # Customers
env['res.partner'].search_count([('supplier_rank', '>', 0)])  # Suppliers
env['crm.lead'].search_count([])                               # Leads
env['sale.order'].search_count([])                             # Sales orders
env['purchase.order'].search_count([])                         # Purchase orders
env['account.move'].search_count([('move_type', '=', 'out_invoice')])  # Invoices
```

## Troubleshooting

### Module Not Found

**Problem**: "Module bulk_data_populator not found"

**Solution**:
1. Check module is in `extra-addons/bulk_data_populator/`
2. Update Apps List: **Apps** → **Update Apps List**
3. Restart Odoo: `docker compose restart odoo-app`

### Missing Dependencies

**Problem**: "Model 'crm.lead' not found"

**Solution**:
- Install required apps: CRM, Sales, Purchase, Accounting
- Restart module: Uninstall → Install

### Memory Errors

**Problem**: "MemoryError" or container crashes

**Solution**:
1. Increase Docker memory limit
2. Reduce batch sizes in `bulk_populator.py`
3. Use smaller profile
4. Run generation in stages

### Slow Performance

**Problem**: Generation taking too long

**Solution**:
1. Increase Docker CPU allocation
2. Check database indexes
3. Reduce concurrent batch size
4. Use SSD for Docker volumes

### Account Not Found Errors

**Problem**: "No account found for product"

**Solution**:
1. Ensure Accounting app is installed
2. Create Chart of Accounts
3. Set up product categories with accounts

## Advanced Usage

### Custom Generation from Code

```python
# In Odoo shell or custom module
populator = env['bulk.data.populator']

# Generate specific data
partners = populator.generate_partners(
    count=5000,
    customer_ratio=0.8,
    supplier_ratio=0.2
)

leads = populator.generate_crm_leads(count=10000)

sales = populator.generate_sales_orders(
    count=20000,
    lines_per_order_min=2,
    lines_per_order_max=8
)
```

### Extending the Module

Add new generators in `models/bulk_populator.py`:

```python
@api.model
def generate_custom_data(self, count=1000):
    """Your custom generator."""
    # Implement your logic
    pass
```

## API Reference

### BulkDataPopulator Model

#### Methods

**`generate_partners(count, customer_ratio, supplier_ratio, batch_size)`**
- Generates partner records
- Returns: recordset of created partners

**`generate_crm_leads(count, batch_size)`**
- Generates CRM leads and opportunities
- Returns: recordset of created leads

**`generate_sales_orders(count, lines_per_order_min, lines_per_order_max, batch_size)`**
- Generates sales orders with line items
- Returns: recordset of created orders

**`generate_purchase_orders(count, lines_per_order_min, lines_per_order_max, batch_size)`**
- Generates purchase orders
- Returns: recordset of created orders

**`generate_invoices(count, batch_size)`**
- Generates customer invoices and vendor bills
- Returns: recordset of created invoices

**`run_full_population(partner_count, lead_count, sale_order_count, purchase_order_count, invoice_count)`**
- Master method to generate all data types
- Returns: dict with all created recordsets

## Best Practices

### Before Generation

1. ✅ Backup your database
2. ✅ Ensure sufficient disk space
3. ✅ Check Docker resource allocation
4. ✅ Start with Small profile for testing

### During Generation

1. ✅ Monitor logs for progress
2. ✅ Don't interrupt the process
3. ✅ Expect high CPU/memory usage
4. ✅ Database commits happen per batch

### After Generation

1. ✅ Verify record counts
2. ✅ Check data in UI
3. ✅ Test your sync/dashboard software
4. ✅ Monitor system performance

## FAQ

**Q: Can I run this in production?**
A: No! This is for testing/demo environments only. Generated data is randomized and not real.

**Q: Will this slow down my Odoo?**
A: During generation, yes. After completion, performance depends on your data volume and indexing.

**Q: Can I delete generated data?**
A: Yes, but you'll need to delete records manually or restore a database backup.

**Q: Does it support other countries?**
A: Currently only US data. Modify `CITIES`, `STREETS` etc. in the code for other regions.

**Q: Can I pause and resume?**
A: No, generation runs continuously. Use smaller batches if needed.

## Support & Contributing

### Reporting Issues

When reporting issues, include:
- Odoo version (should be 17)
- Profile used (Small/Medium/Large)
- Error messages from logs
- Docker resource allocation

### Contributing

Contributions welcome! Areas for improvement:
- Support for more countries/regions
- Additional data types (inventory, MRP, etc.)
- Performance optimizations
- Better error handling
- Progress indicators in UI

## License

LGPL-3 (same as Odoo)

## Author

Your Company

## Changelog

### Version 17.0.1.0.0
- Initial release
- Support for Partners, CRM, Sales, Purchase, Accounting
- UI Wizard interface
- Shell script automation
- Three profile presets
- Chunked batch processing
- Comprehensive documentation

---

**Happy Data Generating! 🚀**
