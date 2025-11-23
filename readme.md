# Bulk Data Populator - Usage Guide

This Odoo module generates large volumes of realistic ERP demo data for testing, demos, and stress testing your external sync/dashboard systems.

## 📋 Prerequisites

Before you start, ensure:
- ✅ Docker is running: `docker ps`
- ✅ Odoo container is up: `docker compose up -d`
- ✅ Database `odoo_db` exists (default from docker-compose.yml)
- ✅ Odoo accessible at http://localhost:8069
- ✅ Required apps installed: **CRM, Sales, Purchase, Accounting**

---

## 🚀 Quick Start (3 Steps)

### Step 1: Install Required Odoo Apps

Open http://localhost:8069 and install these apps:
1. **CRM** (Customer Relationship Management)
2. **Sales Management**
3. **Purchase Management**
4. **Accounting**

### Step 2: Install the Bulk Data Populator Module

**First, make the module visible:**

1. **Enable Developer Mode**:
   - Go to **Settings** → Scroll to bottom → Click **Activate the developer mode**
   - Or add `?debug=1` to URL: `http://localhost:8069/web?debug=1`

2. **Update Apps List**:
   - Go to **Apps** menu
   - Click **Update Apps List** (⋯ menu in top-right corner)
   - Click **Update** in the popup

3. **Find and Install**:
   - **Remove the "Apps" filter** - Click the ❌ next to "Apps" filter to see ALL modules
   - Search for "**Bulk Data Populator**" or just "**bulk**"
   - Click **Install**

**If still not visible**, restart Odoo:
```bash
docker compose restart odoo-app
```
Then repeat steps 2-3 above.

### Step 3: Generate Data (Choose One Method)

#### 🎨 Method A: UI Wizard (Easiest)

1. Go to **Settings** → **Bulk Data Tools** → **Generate Demo Data**
2. Select a profile:
   - **Small**: ~10K records (2-5 min) - Quick test
   - **Medium**: ~100K records (15-30 min) - Demo
   - **Large**: ~500K+ records (1-3 hrs) - Stress test
3. Toggle which data types to generate
4. Click **Run Bulk Population**

#### 🤖 Method B: Shell Script (Recommended)

```bash
# From odoo-local/ directory
docker exec -i odoo-app python3 /usr/bin/odoo shell -d odoo_db \
  --db_host=odoo-db --db_port=5432 \
  --db_user=odoo --db_password=odoo \
  < run_via_shell.py
```

This will:
- ✅ Connect to the Odoo database
- ✅ Run the Medium profile by default
- ✅ Generate ~100K records in 15-30 minutes
- ✅ Show progress logs in real-time

To change profile, edit `run_via_shell.py` and change `PROFILE = 'medium'` to `'small'` or `'large'`

---

## 📊 What Gets Generated

### Data Types

| Type | Default Count | Description |
|------|---------------|-------------|
| **Partners** | 50,000 | Customers (70%) + Suppliers (30%) with contact info |
| **CRM Leads** | 50,000 | Leads and opportunities linked to customers |
| **Sales Orders** | 200,000 | Orders with 1-5 line items, various states |
| **Purchase Orders** | 100,000 | POs linked to suppliers |
| **Invoices** | 150,000 | Customer invoices (60%) + vendor bills (40%) |

### Profile Details

**Small Profile** (~10K records, 2-5 min)
```
Partners:         1,000
CRM Leads:        1,000
Sales Orders:     5,000
Purchase Orders:  2,000
Invoices:         3,000
```

**Medium Profile** (~100K records, 15-30 min)
```
Partners:        10,000
CRM Leads:       10,000
Sales Orders:    50,000
Purchase Orders: 20,000
Invoices:        30,000
```

**Large Profile** (~500K+ records, 1-3 hrs)
```
Partners:        50,000
CRM Leads:       50,000
Sales Orders:   200,000
Purchase Orders:100,000
Invoices:       150,000
```

---

## 🔍 Verify Generated Data

### Check in Odoo UI

- **Contacts**: See thousands of customers and suppliers
- **CRM → Leads**: Opportunities with various stages
- **Sales → Orders**: Orders in different states (draft, sale, cancel)
- **Purchase → Orders**: Purchase orders linked to suppliers (draft, purchase, cancel)
- **Accounting → Invoices**: Customer and vendor invoices

### Check via Shell

```bash
docker exec -it odoo-app python3 /usr/bin/odoo shell -d odoo_db \
  --db_host=odoo-db --db_port=5432 \
  --db_user=odoo --db_password=odoo
```

Then run:
```python
# Count records
env['res.partner'].search_count([('customer_rank', '>', 0)])  # Customers
env['res.partner'].search_count([('supplier_rank', '>', 0)])  # Suppliers
env['crm.lead'].search_count([])                              # Leads
env['sale.order'].search_count([])                            # Sales orders
env['purchase.order'].search_count([])                        # Purchase orders
env['account.move'].search_count([('move_type', '=', 'out_invoice')])  # Invoices

# View sample data
partner = env['res.partner'].search([('customer_rank', '>', 0)], limit=1)
print(f"Sample: {partner.name}, {partner.email}, {partner.city}")

exit()  # Exit shell
```

---

## 📝 Customize Generation

### Option 1: Edit run_via_shell.py

Open `run_via_shell.py` and change the profile:

```python
# Change profile to:
PROFILE = 'small'   # or 'medium' or 'large'
```

Or use the UI wizard with Custom profile to set exact counts.

Then run:
```bash
docker exec -i odoo-app python3 /usr/bin/odoo shell -d odoo_db \
  --db_host=odoo-db --db_port=5432 \
  --db_user=odoo --db_password=odoo \
  < run_via_shell.py
```

### Option 2: Use Odoo Shell Directly

```bash
docker exec -it odoo-app python3 /usr/bin/odoo shell -d odoo_db \
  --db_host=odoo-db --db_port=5432 \
  --db_user=odoo --db_password=odoo
```

```python
populator = env['bulk.data.populator']

# Generate specific data only
partners = populator.generate_partners(count=2000)
leads = populator.generate_crm_leads(count=5000)
sales = populator.generate_sales_orders(count=10000)

# Or use master method with custom counts
result = populator.run_full_population(
    partner_count=5000,
    lead_count=5000,
    sale_order_count=20000,
    purchase_order_count=10000,
    invoice_count=15000
)
```

---

## 🔧 Monitoring Progress

### View Logs

```bash
# Follow logs in real-time
docker logs -f odoo-app | grep bulk_data_populator
```

You'll see:
```
INFO bulk_data_populator: Starting generation of 10000 partners...
INFO bulk_data_populator: Creating partners 1 to 1000...
INFO bulk_data_populator: Batch complete. Total created: 1000
```

### Monitor Resources

```bash
# In another terminal
docker stats odoo-app
```

Normal behavior:
- CPU: 80-100% during generation
- Memory: Increases gradually, drops after each batch

---

## ⚠️ Troubleshooting

### Module Not Found

```bash
# Restart Odoo
docker compose restart odoo-app

# Then in UI: Apps → Update Apps List
```

### Missing Required Apps

**Error**: "Model 'crm.lead' not found"  
**Solution**: Install CRM, Sales, Purchase, Accounting apps

### Slow Performance

**Solutions**:
- Increase Docker memory: Docker Desktop → Settings → Resources
- Use smaller profile (start with `small`)
- Run during off-peak hours

### Memory Errors

**Solutions**:
- Increase Docker memory to 8GB+ (16GB for Large profile)
- Use smaller batch sizes (edit `models/bulk_populator.py`)
- Use smaller profile

---

## 📚 Additional Documentation

- **Full Guide**: `extra-addons/bulk_data_populator/README.md`
- **Testing Checklist**: `TESTING_CHECKLIST.md`
- **Quick Reference**: `QUICKSTART.md`

---

## 🎯 Recommended Workflow

1. **Start Small**: Test with Small profile first via UI wizard
   - Go to Settings → Bulk Data Tools → Generate Demo Data
   - Select "Small" profile
   - Click "Run Bulk Population"

2. **Verify Data**: Check a few records in the UI

3. **Scale Up**: Move to Medium once Small works
   - Edit `run_via_shell.py` and set `PROFILE = 'medium'`
   - Run the shell script (see Method B above)

4. **Test Your Systems**: Use the data for sync/dashboard testing

5. **Go Large**: Only if needed for stress testing
   - Use UI wizard with Large profile
   - Or edit `run_via_shell.py` and set `PROFILE = 'large'`

---

## 💡 Pro Tips

- ✅ Always backup your database before Large profile
- ✅ Monitor logs during first run
- ✅ Check Docker has 8GB+ RAM allocated
- ✅ Don't interrupt generation mid-process
- ✅ Run Large profile overnight or during off-peak hours

---

## 🆘 Quick Commands

```bash
# Check Docker status
docker ps

# Check Odoo logs
docker logs --tail 100 odoo-app

# Restart Odoo
docker compose restart odoo-app

# Enter Odoo shell
docker exec -it odoo-app python3 /usr/bin/odoo shell -d odoo_db \
  --db_host=odoo-db --db_port=5432 \
  --db_user=odoo --db_password=odoo

# Monitor resources
docker stats odoo-app

# Stop all
docker compose down
```

---

## ✅ Success Indicators

You'll know it's working when:
- ✅ No errors in logs
- ✅ Progress messages appear regularly
- ✅ Record counts increase in UI
- ✅ Completes with "SUCCESS" message
- ✅ Data visible in Contacts, Sales, Purchases

---

**🎉 Ready to generate data? Start here:**

Use the UI wizard (easiest): **Settings → Bulk Data Tools → Generate Demo Data**

Or run via shell:
```bash
docker exec -i odoo-app python3 /usr/bin/odoo shell -d odoo_db \
  --db_host=odoo-db --db_port=5432 \
  --db_user=odoo --db_password=odoo \
  < run_via_shell.py
```
