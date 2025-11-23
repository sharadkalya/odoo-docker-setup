# Bulk Data Populator - Quick Start Guide

## ✅ Module Successfully Extended!

The `bulk_data_populator` module has been fully enhanced with comprehensive ERP data generation capabilities.

---

## 📁 Complete File Structure

```
odoo-local/
├── docker-compose.yml
├── init_bulk_data.sh                    ← NEW: Automation script
├── run_populator.py                     ← UPDATED: Enhanced shell script
└── extra-addons/
    └── bulk_data_populator/
        ├── __manifest__.py              ← UPDATED: New dependencies
        ├── __init__.py
        ├── README.md                    ← NEW: Complete documentation
        ├── models/
        │   ├── __init__.py
        │   └── bulk_populator.py        ← UPDATED: 900+ lines with all generators
        └── data/                        ← NEW: XML files
            ├── bulk_data_populator_actions.xml
            └── bulk_data_populator_views.xml
```

---

## 🎯 What's New

### ✨ Data Generators

| Generator | Method | Records | Features |
|-----------|--------|---------|----------|
| **Partners** | `generate_partners()` | 50K default | Customers (70%) + Suppliers (30%) |
| **CRM Leads** | `generate_crm_leads()` | 50K default | Leads & opportunities |
| **Sales Orders** | `generate_sales_orders()` | 200K default | Multi-line items, various states |
| **Purchase Orders** | `generate_purchase_orders()` | 100K default | Linked to suppliers |
| **Invoices** | `generate_invoices()` | 150K default | Customer invoices + vendor bills |

### 🎨 UI Wizard

- Accessible via: **Settings → Bulk Data Tools → Generate Demo Data**
- Three profiles: Small (10K), Medium (100K), Large (500K+)
- Toggle individual data types
- Custom count configuration

### 🤖 Automation Script

- `init_bulk_data.sh` - One-command setup
- Starts Docker, waits for Odoo, runs population
- Profile selection: small, medium, large

---

## 🚀 Quick Start (Choose One)

### Option 1: Automation Script (Easiest)

```bash
cd odoo-local/
./init_bulk_data.sh medium
```

### Option 2: Manual Shell Script

```bash
cd odoo-local/
docker compose up -d
docker exec -i odoo-app odoo shell -d mydb < run_populator.py
```

### Option 3: UI Wizard

1. Access Odoo: http://localhost:8069
2. Go to **Settings → Bulk Data Tools → Generate Demo Data**
3. Select profile and click **Run Bulk Population**

---

## 📋 Prerequisites Checklist

Before running:

- [ ] Docker and Docker Compose installed
- [ ] Odoo 17 container running (`docker compose up -d`)
- [ ] Database `mydb` created
- [ ] Apps installed: **CRM, Sales, Purchase, Accounting**
- [ ] Module `bulk_data_populator` installed

---

## 🔧 Installation Steps

### 1. Start Docker

```bash
cd odoo-local/
docker compose up -d
```

### 2. Access Odoo

Open: http://localhost:8069

### 3. Create Database (if needed)

- Database name: `mydb` (or your preference)
- Admin password: (set your password)

### 4. Install Required Apps

Go to **Apps** and install:
- ✅ CRM
- ✅ Sales Management
- ✅ Purchase Management
- ✅ Accounting

### 5. Install Bulk Data Populator

1. **Apps** → **Update Apps List**
2. Search: "Bulk Data Populator"
3. Click **Install**

### 6. Generate Data

Choose your method (see Quick Start above)

---

## 📊 Profile Comparison

| Profile | Total Records | Time | Use Case |
|---------|--------------|------|----------|
| **Small** | ~10,000 | 2-5 min | Quick testing |
| **Medium** | ~100,000 | 15-30 min | Demo environment |
| **Large** | ~500,000+ | 1-3 hours | Stress testing |

### Detailed Breakdown

#### Small Profile
```
Partners:          1,000
CRM Leads:         1,000
Sales Orders:      5,000
Purchase Orders:   2,000
Invoices:          3,000
----------------------------
Total:           ~10,000
```

#### Medium Profile (Default)
```
Partners:         10,000
CRM Leads:        10,000
Sales Orders:     50,000
Purchase Orders:  20,000
Invoices:         30,000
----------------------------
Total:          ~100,000
```

#### Large Profile
```
Partners:         50,000
CRM Leads:        50,000
Sales Orders:    200,000
Purchase Orders: 100,000
Invoices:        150,000
----------------------------
Total:          ~500,000+
```

---

## 🎲 Generated Data Features

### Realistic & Randomized

- ✅ Names, emails, phone numbers
- ✅ Addresses with cities, streets, ZIP codes
- ✅ Companies with legal suffixes
- ✅ Dates distributed over last 180 days
- ✅ Realistic amounts and quantities
- ✅ Proper relationships (orders → partners)
- ✅ Multiple states (draft, confirmed, done, cancelled)

### Proper Structure

- ✅ Partners have `customer_rank` and `supplier_rank`
- ✅ Sales orders linked to customers
- ✅ Purchase orders linked to suppliers
- ✅ Invoices with proper account assignments
- ✅ Multi-line items per order/invoice
- ✅ Product catalog auto-created if needed

---

## 📝 Configuration Examples

### Customize Shell Script

Edit `run_populator.py`:

```python
# Change these values:
PARTNER_COUNT = 5000        # Your custom count
LEAD_COUNT = 3000
SALE_ORDER_COUNT = 15000
PURCHASE_ORDER_COUNT = 8000
INVOICE_COUNT = 10000
```

### Customize from Odoo Shell

```python
# Enter Odoo shell
docker exec -it odoo-app odoo shell -d mydb

# Run custom generation
populator = env['bulk.data.populator']

# Just partners
partners = populator.generate_partners(count=2000)

# Or full population with custom counts
result = populator.run_full_population(
    partner_count=5000,
    lead_count=3000,
    sale_order_count=10000,
    purchase_order_count=5000,
    invoice_count=7000
)
```

---

## 🔍 Monitoring & Verification

### View Logs

```bash
# Follow logs in real-time
docker logs -f odoo-app

# Look for progress messages:
# INFO bulk_data_populator: Starting generation of 10000 partners...
# INFO bulk_data_populator: Batch complete. Total created: 1000
```

### Check Record Counts

```bash
# Enter Odoo shell
docker exec -it odoo-app odoo shell -d mydb
```

```python
# Count records
env['res.partner'].search_count([('customer_rank', '>', 0)])  # Customers
env['res.partner'].search_count([('supplier_rank', '>', 0)])  # Suppliers
env['crm.lead'].search_count([])                              # Leads
env['sale.order'].search_count([])                            # Sales
env['purchase.order'].search_count([])                        # Purchases
env['account.move'].search_count([('move_type', '=', 'out_invoice')])  # Invoices
```

### View in UI

- **Partners**: Contacts menu
- **Leads**: CRM → Leads / Opportunities
- **Sales**: Sales → Orders
- **Purchases**: Purchase → Orders
- **Invoices**: Accounting → Customers → Invoices

---

## ⚠️ Troubleshooting

### Module Not Found

```bash
# Restart Odoo
docker compose restart odoo-app

# Update apps list in UI
# Apps → Update Apps List
```

### Missing Dependencies

```
Error: Model 'crm.lead' not found
```

**Solution**: Install CRM, Sales, Purchase, Accounting apps

### Memory Issues

```
Error: MemoryError
```

**Solutions**:
- Increase Docker memory: Docker → Preferences → Resources
- Use smaller profile (small instead of large)
- Reduce batch sizes in `models/bulk_populator.py`

### Slow Performance

**Solutions**:
- Increase Docker CPU allocation
- Use SSD for Docker volumes
- Run during off-peak hours
- Monitor with: `docker stats odoo-app`

---

## 🎓 Advanced Usage

### Batch Size Configuration

Edit `models/bulk_populator.py`:

```python
# Adjust these constants at the top of the file
PARTNER_BATCH_SIZE = 1000      # Default: 1000
SALE_ORDER_BATCH_SIZE = 500    # Default: 500
PURCHASE_ORDER_BATCH_SIZE = 500
INVOICE_BATCH_SIZE = 600
LEAD_BATCH_SIZE = 800
```

### Custom Data Generation

```python
# In Odoo shell
populator = env['bulk.data.populator']

# More suppliers than customers
partners = populator.generate_partners(
    count=10000,
    customer_ratio=0.3,   # 30% customers
    supplier_ratio=0.7    # 70% suppliers
)

# More lines per order
orders = populator.generate_sales_orders(
    count=5000,
    lines_per_order_min=5,
    lines_per_order_max=15
)
```

---

## 📖 Documentation

Full documentation available in:
- `extra-addons/bulk_data_populator/README.md` - Complete guide
- Code comments in `models/bulk_populator.py` - Inline documentation

---

## ✅ Success Indicators

You'll know it's working when you see:

1. **In Logs**:
   ```
   INFO bulk_data_populator: Starting generation of 10000 partners...
   INFO bulk_data_populator: Creating partners 1 to 1000...
   INFO bulk_data_populator: Batch complete. Total created: 1000
   ```

2. **In UI**: 
   - Contacts list shows thousands of partners
   - Sales orders appear with proper states
   - Invoices linked to partners

3. **In Shell**:
   ```python
   >>> env['sale.order'].search_count([])
   50000
   ```

---

## 🎯 Next Steps

After successful generation:

1. ✅ Verify data in Odoo UI
2. ✅ Test your external sync software
3. ✅ Create dashboards and reports
4. ✅ Perform stress tests
5. ✅ Backup your database (if keeping the data)

---

## 💡 Pro Tips

- **Start small**: Test with Small profile first
- **Monitor resources**: Use `docker stats` during generation
- **Backup first**: Always backup before large data generation
- **Off-peak hours**: Run Large profile during low-usage times
- **Check logs**: Monitor progress via `docker logs -f odoo-app`

---

## 🆘 Getting Help

If you encounter issues:

1. Check the logs: `docker logs odoo-app`
2. Verify prerequisites are met
3. Try with Small profile first
4. Review README.md for detailed troubleshooting
5. Check Docker resource allocation

---

## 📞 Support Commands

```bash
# View container status
docker ps

# Check container resources
docker stats odoo-app

# View recent logs
docker logs --tail 100 odoo-app

# Enter container
docker exec -it odoo-app bash

# Restart Odoo
docker compose restart odoo-app

# Stop everything
docker compose down
```

---

**🎉 You're all set! Happy data generating!**

For complete documentation, see: `extra-addons/bulk_data_populator/README.md`
