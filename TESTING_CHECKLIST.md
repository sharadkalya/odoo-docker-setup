# ✅ Bulk Data Populator - Installation & Testing Checklist

Use this checklist to ensure everything is set up correctly before generating data.

---

## 📋 Pre-Installation Checklist

### Docker Environment
- [ ] Docker Desktop is installed and running
- [ ] Docker Compose is available (`docker compose version`)
- [ ] You're in the `odoo-local/` directory
- [ ] `docker-compose.yml` exists in current directory

### File Verification
```bash
# Run these commands to verify files exist:
ls -la init_bulk_data.sh          # Should exist and be executable
ls -la run_populator.py            # Should exist
ls -la extra-addons/bulk_data_populator/__manifest__.py  # Should exist
```

- [ ] `init_bulk_data.sh` exists and is executable
- [ ] `run_populator.py` exists
- [ ] `bulk_data_populator/` module directory exists

---

## 🚀 Installation Steps

### Step 1: Start Docker
```bash
cd odoo-local/
docker compose up -d
```
- [ ] Docker containers are running
- [ ] No error messages in output
- [ ] Can access http://localhost:8069

### Step 2: Create/Access Database
- [ ] Database `mydb` exists (or create it now)
- [ ] Can log into Odoo UI
- [ ] Admin password is set

### Step 3: Install Required Apps
Navigate to **Apps** menu and install:
- [ ] **CRM** - Customer Relationship Management
- [ ] **Sales Management** - Sales module
- [ ] **Purchase Management** - Purchase module  
- [ ] **Accounting** - Invoicing and accounting

Verify:
```bash
# Check installed apps via shell
docker exec -it odoo-app odoo shell -d mydb <<< "print([m.name for m in env['ir.module.module'].search([('name', 'in', ['crm', 'sale', 'purchase', 'account']), ('state', '=', 'installed')])])"
```

### Step 4: Install Bulk Data Populator
- [ ] Go to **Apps** menu
- [ ] Click **Update Apps List** (important!)
- [ ] Remove "Apps" filter to show all modules
- [ ] Search for "Bulk Data Populator"
- [ ] Click **Install**
- [ ] Wait for installation to complete

Verify installation:
```bash
docker exec -it odoo-app odoo shell -d mydb <<< "print(env['ir.module.module'].search([('name', '=', 'bulk_data_populator')]).state)"
# Should output: installed
```

---

## 🧪 Testing Checklist

### Test 1: Verify Module Structure
```bash
ls -la extra-addons/bulk_data_populator/
ls -la extra-addons/bulk_data_populator/data/
ls -la extra-addons/bulk_data_populator/models/
```

Expected files:
- [ ] `__manifest__.py`
- [ ] `__init__.py`
- [ ] `README.md`
- [ ] `models/__init__.py`
- [ ] `models/bulk_populator.py` (750+ lines)
- [ ] `data/bulk_data_populator_views.xml`
- [ ] `data/bulk_data_populator_actions.xml`

### Test 2: Verify Menu Access
- [ ] Log into Odoo UI
- [ ] Go to **Settings** menu
- [ ] Look for **Bulk Data Tools** submenu
- [ ] Click **Generate Demo Data**
- [ ] Wizard opens successfully

Expected wizard elements:
- [ ] Profile selection (Small/Medium/Large/Custom)
- [ ] Checkboxes for each data type
- [ ] Count fields (visible when Custom selected)
- [ ] "Run Bulk Population" button
- [ ] Information tab with guidance

### Test 3: Small Profile Test (Recommended First)
```bash
# Using automation script:
./init_bulk_data.sh small

# OR using shell script:
docker exec -i odoo-app odoo shell -d mydb < run_populator.py
```

Monitor progress:
```bash
# In another terminal:
docker logs -f odoo-app | grep bulk_data_populator
```

Expected output:
- [ ] "Starting generation of X partners..."
- [ ] "Creating partners 1 to 1000..."
- [ ] "Batch complete. Total created: 1000"
- [ ] Similar messages for leads, orders, invoices
- [ ] "BULK DATA POPULATION COMPLETE!"

### Test 4: Verify Generated Data

#### Via Odoo Shell
```bash
docker exec -it odoo-app odoo shell -d mydb
```

Run these queries:
```python
# Should return counts matching your profile
env['res.partner'].search_count([('customer_rank', '>', 0)])  # Customers
env['res.partner'].search_count([('supplier_rank', '>', 0)])  # Suppliers
env['crm.lead'].search_count([])                              # CRM Leads
env['sale.order'].search_count([])                            # Sales Orders
env['purchase.order'].search_count([])                        # Purchase Orders
env['account.move'].search_count([('move_type', '=', 'out_invoice')])  # Invoices

# Verify relationships
partner = env['res.partner'].search([('customer_rank', '>', 0)], limit=1)
print(f"Partner: {partner.name}, Email: {partner.email}")

order = env['sale.order'].search([], limit=1)
print(f"Order: {order.name}, Partner: {order.partner_id.name}, Lines: {len(order.order_line)}")

# Type 'exit()' to quit shell
```

Verify:
- [ ] Record counts match expected values
- [ ] Partners have names, emails, phones
- [ ] Orders are linked to partners
- [ ] Orders have line items
- [ ] Dates are recent (last 180 days)

#### Via Odoo UI
- [ ] **Contacts**: Shows hundreds/thousands of partners
- [ ] Partners have both customers and suppliers
- [ ] **CRM > Leads**: Shows leads with various stages
- [ ] **Sales > Orders**: Shows orders with various states
- [ ] **Purchase > Orders**: Shows purchase orders
- [ ] **Accounting > Invoices**: Shows customer invoices

Sample checks:
- [ ] Open a partner record - has email, phone, address
- [ ] Open a sales order - has multiple line items
- [ ] Open an invoice - linked to a partner
- [ ] Check order states - mix of draft, sale, done, cancel

---

## 🎯 Profile-Specific Testing

### Small Profile (~10K records)
Expected counts:
- [ ] Partners: ~1,000 (700 customers, 300 suppliers)
- [ ] CRM Leads: ~1,000
- [ ] Sales Orders: ~5,000
- [ ] Purchase Orders: ~2,000
- [ ] Invoices: ~3,000

Expected time: 2-5 minutes

### Medium Profile (~100K records)
Expected counts:
- [ ] Partners: ~10,000 (7,000 customers, 3,000 suppliers)
- [ ] CRM Leads: ~10,000
- [ ] Sales Orders: ~50,000
- [ ] Purchase Orders: ~20,000
- [ ] Invoices: ~30,000

Expected time: 15-30 minutes

### Large Profile (~500K+ records)
Expected counts:
- [ ] Partners: ~50,000 (35,000 customers, 15,000 suppliers)
- [ ] CRM Leads: ~50,000
- [ ] Sales Orders: ~200,000
- [ ] Purchase Orders: ~100,000
- [ ] Invoices: ~150,000

Expected time: 1-3 hours

---

## ⚠️ Common Issues & Solutions

### Issue: Module not found in Apps list
**Symptoms**: Can't find "Bulk Data Populator" in Apps

**Solutions**:
- [ ] Click **Update Apps List** in Apps menu
- [ ] Remove "Apps" filter (show all modules)
- [ ] Restart Odoo: `docker compose restart odoo-app`
- [ ] Check module is in correct location

### Issue: "Model 'crm.lead' not found"
**Symptoms**: Error when running generation

**Solutions**:
- [ ] Install CRM app
- [ ] Install Sales app
- [ ] Install Purchase app
- [ ] Install Accounting app
- [ ] Restart module (uninstall/reinstall)

### Issue: Wizard doesn't open
**Symptoms**: Menu item doesn't work

**Solutions**:
- [ ] Check XML files are loaded: Settings > Technical > Views
- [ ] Look for "bulk.data.populator.wizard.form"
- [ ] Restart Odoo
- [ ] Check logs: `docker logs odoo-app`

### Issue: Script execution fails
**Symptoms**: "No such file or directory" or "Permission denied"

**Solutions**:
```bash
# Make script executable
chmod +x init_bulk_data.sh

# Verify you're in correct directory
pwd  # Should show .../odoo-local

# Check file exists
ls -la run_populator.py

# Try alternative execution
bash init_bulk_data.sh small
```

### Issue: Generation is very slow
**Symptoms**: Taking much longer than expected

**Solutions**:
- [ ] Check Docker resource allocation (CPU, RAM)
- [ ] Monitor: `docker stats odoo-app`
- [ ] Use smaller profile for testing
- [ ] Check disk space: `df -h`
- [ ] Reduce batch sizes in code if needed

### Issue: Memory errors
**Symptoms**: "MemoryError" or container crashes

**Solutions**:
- [ ] Increase Docker memory limit (8GB minimum, 16GB for Large)
- [ ] Docker Desktop > Settings > Resources > Memory
- [ ] Use smaller batch sizes
- [ ] Use smaller profile
- [ ] Restart Docker

---

## 📊 Performance Monitoring

### During Generation

Terminal 1 - Run generation:
```bash
./init_bulk_data.sh medium
```

Terminal 2 - Monitor logs:
```bash
docker logs -f odoo-app | grep -E "(bulk_data|INFO|ERROR)"
```

Terminal 3 - Monitor resources:
```bash
watch docker stats odoo-app
```

Expected behavior:
- [ ] CPU usage: 80-100% (normal)
- [ ] Memory usage: Gradually increases, then drops after each batch
- [ ] Log messages appear regularly
- [ ] No error messages
- [ ] Progress messages show increasing counts

---

## ✅ Final Verification

After successful generation:

### Data Quality Checks
```bash
docker exec -it odoo-app odoo shell -d mydb
```

```python
# 1. Check partner types
customers = env['res.partner'].search_count([('customer_rank', '>', 0)])
suppliers = env['res.partner'].search_count([('supplier_rank', '>', 0)])
print(f"Customers: {customers}, Suppliers: {suppliers}")
# Ratio should be roughly 70:30

# 2. Check order states
states = {}
for state in ['draft', 'sent', 'sale', 'done', 'cancel']:
    states[state] = env['sale.order'].search_count([('state', '=', state)])
print("Sales order states:", states)
# Should have variety of states

# 3. Check date distribution
from datetime import datetime, timedelta
recent = datetime.now() - timedelta(days=180)
old_orders = env['sale.order'].search_count([('date_order', '<', recent)])
print(f"Orders older than 180 days: {old_orders}")
# Should be 0 or very few

# 4. Check relationships
order = env['sale.order'].search([], limit=1)
print(f"Order {order.name}:")
print(f"  Partner: {order.partner_id.name}")
print(f"  Lines: {len(order.order_line)}")
print(f"  Total: {order.amount_total}")
# Should have partner, lines, and amount

# 5. Check invoices
out_invoices = env['account.move'].search_count([('move_type', '=', 'out_invoice')])
in_invoices = env['account.move'].search_count([('move_type', '=', 'in_invoice')])
print(f"Customer invoices: {out_invoices}, Vendor bills: {in_invoices}")
# Ratio should be roughly 60:40
```

All checks pass:
- [ ] Customer/supplier ratio is reasonable
- [ ] Orders have various states
- [ ] Dates are within last 180 days
- [ ] Relationships are correct
- [ ] Invoice types are balanced

---

## 🎉 Success Indicators

You know everything is working when:

✅ **Installation**
- Module appears in Apps list
- Installs without errors
- Menu item appears in Settings

✅ **UI**
- Wizard opens correctly
- All fields are visible
- Can select profiles
- Button works

✅ **Generation**
- Script runs without errors
- Progress messages appear in logs
- No Python exceptions
- Completes successfully

✅ **Data**
- Correct record counts in database
- Records visible in UI
- Relationships are valid
- Dates are recent
- States are varied

✅ **Performance**
- Completes within expected time
- No memory errors
- No container crashes
- System remains responsive

---

## 📚 Additional Resources

- **Full Documentation**: `extra-addons/bulk_data_populator/README.md`
- **Quick Start**: `QUICKSTART.md`
- **Implementation Summary**: `IMPLEMENTATION_SUMMARY.md`

---

## 🎯 Next Steps After Testing

Once Small profile test passes:

1. **Clean up test data** (optional)
   ```bash
   # Backup database first!
   # Then delete test records via UI or restore database
   ```

2. **Run Medium profile**
   ```bash
   ./init_bulk_data.sh medium
   ```

3. **Test your external systems**
   - Run sync software
   - Create dashboards
   - Generate reports
   - Perform queries

4. **Scale to Large profile** (if needed)
   ```bash
   ./init_bulk_data.sh large
   ```

---

## 💡 Pro Tips

- ✅ Always start with Small profile
- ✅ Monitor logs during first run
- ✅ Check one data type at a time in UI
- ✅ Verify relationships before scaling up
- ✅ Backup database before Large profile
- ✅ Run Large profile during off-peak hours
- ✅ Keep terminal window visible during generation
- ✅ Don't interrupt the process

---

**Ready to generate data? Start with the Small profile! 🚀**

```bash
./init_bulk_data.sh small
```

Or use the UI wizard:
1. Settings → Bulk Data Tools → Generate Demo Data
2. Select "Small (Test)"
3. Click "Run Bulk Population"

---

*Last updated: November 23, 2025*
