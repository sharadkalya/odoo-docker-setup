# Implementation Details - Bulk Data Generator

## Overview

The bulk data generator is a modular Odoo 17 add-on designed to create realistic, relationally-connected ERP demo data across multiple companies with proper tax infrastructure. It generates large volumes of test data including companies, users, partners, products, CRM leads, sales orders, purchase orders, invoices, and payments.

---

## Architecture

### Component Structure

```
extra-addons/bulk_data_populator/
├── models/
│   └── bulk_populator_controller.py    # Main orchestrator
├── generators/                           # Modular generators
│   ├── utils.py                          # Shared utilities
│   ├── company_generator.py              # Multi-company setup
│   ├── user_generator.py                 # Sales users
│   ├── partner_generator.py              # Customers/suppliers
│   ├── product_category_generator.py     # Product categories
│   ├── product_template_generator.py     # Products with taxes
│   ├── crm_lead_generator.py             # CRM leads
│   ├── sales_order_generator.py          # Sales orders
│   ├── purchase_order_generator.py       # Purchase orders
│   ├── invoice_generator.py              # Invoices
│   └── payment_generator.py              # Payment reconciliation
├── data/                                 # UI configuration
│   ├── bulk_data_populator_views.xml     # Wizard form
│   └── bulk_data_populator_actions.xml   # Menu actions
└── security/
    └── ir.model.access.csv               # Access controls
```

---

## Data Flow

### 1. Entry Point: UI Wizard or Test Scripts

**UI Path:**
- User navigates to **Settings → Bulk Data Tools → Generate Demo Data**
- Wizard (`bulk.data.populator` TransientModel) presents profile selection:
  - Small: 100 records each (testing)
  - Medium: 5K-10K records (demo)
  - Large: 20K-50K records (stress test)
  - Custom: User-defined counts
- User clicks "Run Bulk Population"
- Triggers `action_run_population()` method

**Script Path:**
- `test-scripts/generate_fresh_data.py` connects via XML-RPC
- Creates populator record: `{'profile': 'small'}`
- Calls `action_run_population()` remotely

### 2. Controller Orchestration

**File:** `models/bulk_populator_controller.py`

**Process:**
```python
action_run_population() {
    1. Apply profile settings via @api.onchange('profile')
    2. Disable interfering cron jobs
    3. Execute generator sequence (9 steps)
    4. Restore cron jobs
    5. Return summary
}
```

**Generator Execution Sequence:**

```
STEP 0: Companies (company_generator)
   ↓
STEP 1: Users (user_generator)
   ↓
STEP 2: Partners (partner_generator)
   ↓
STEP 3: Product Categories (product_category_generator)
   ↓
STEP 4: Product Templates (product_template_generator)
   ↓
STEP 5: CRM Leads (crm_lead_generator)
   ↓
STEP 6: Sales Orders (sales_order_generator)
   ↓
STEP 7: Purchase Orders (purchase_order_generator)
   ↓
STEP 8: Invoices (invoice_generator)
   ↓
STEP 9: Payments (payment_generator)
```

Each step:
- Receives `company_ids` list (filtered to exclude "My Company" ID:1)
- Returns `(record_ids, error_message)`
- Continues on failure (per-batch error handling)

---

## Detailed Generator Flow

### STEP 0: Company Generation

**Generator:** `company_generator.generate_companies()`

**Purpose:** Create multiple companies with complete tax and journal infrastructure

**Process:**
1. Check existing companies (exclude "My Company" ID:1)
2. Calculate how many more companies to create
3. For each company:
   - Create `res.partner` record
   - Create `res.company` record
   - Clone tax groups from base company (ID:1)
   - Clone taxes with proper tax group mappings
   - Clone journals (sale, purchase, general, cash, bank)
4. Update timestamps (spread over 2 years)
5. Return list of company IDs

**Key Logic:**
- Base company (ID:1) used as template for taxes/journals
- Journal codes made unique globally: `C{company_id}_{base_code}`
- Tax groups cloned first, then taxes reference cloned groups
- Only sale and purchase taxes cloned

**Returns:** `new_company_ids` (excludes ID:1)

---

### STEP 1: User Generation

**Generator:** `user_generator.generate_users()`

**Purpose:** Create sales users distributed across companies

**Process:**
1. Pre-fetch permission groups once (optimization)
2. For each user:
   - Generate unique login: `firstname.lastname.INDEX@company.com`
   - Assign company via round-robin: `company_ids[i % len(company_ids)]`
   - Set single company: `company_ids: [(6, 0, [assigned_company_id])]`
   - Assign groups: `base.group_user`, `sales_team.group_sale_salesman`
3. Commit successful users only
4. Per-user rollback on failure

**Key Logic:**
- Unique logins with index prevent duplicates
- Round-robin ensures even distribution
- Single company per user (not multi-company enabled)

**Returns:** `user_ids`

---

### STEP 2: Partner Generation

**Generator:** `partner_generator.generate_partners()`

**Purpose:** Create customers (70%) and suppliers (30%)

**Process:**
1. Batch creation (1000 per batch)
2. For each partner:
   - Determine type: customer (70%), supplier (30%)
   - Generate realistic data (name, email, phone, address)
   - **NO company_id set** - partners shared across companies
   - Set `customer_rank=1` or `supplier_rank=1`
   - Assign customer segment (small/medium/large)
3. Commit per batch
4. Update timestamps (spread over 180 days)

**Key Logic:**
- Partners are **shared resources** (no company_id)
- This allows any company to use any partner
- UTC timezone to avoid timezone issues

**Returns:** `partner_ids`

---

### STEP 3: Product Category Generation

**Generator:** `product_category_generator.generate_product_categories()`

**Purpose:** Create product categories

**Process:**
1. Check existing categories
2. Create basic categories if none exist
3. Batch creation (50 per batch)

**Returns:** `category_ids`

---

### STEP 4: Product Template Generation

**Generator:** `product_template_generator.generate_product_templates()`

**Purpose:** Create products with company-specific taxes

**Process:**
1. Get tax infrastructure:
   - Try base company (ID:1) taxes first (shared)
   - Build `company_tax_map`: `{company_id: [tax_ids]}`
2. For each product:
   - Select random product data from pool
   - Generate prices: `list_price`, `standard_price`
   - **Assign taxes from ONE random company**
   - Force `invoice_policy='order'` (not 'delivery')
3. Batch creation (100 per batch)
4. Update timestamps (spread over 365 days)

**Critical Tax Assignment:**
```python
selected_company_id = random.choice(list(company_tax_map.keys()))
company_tax_ids = company_tax_map[selected_company_id]
template_data['taxes_id'] = [(6, 0, company_tax_ids)]
```

**Key Logic:**
- Each product gets taxes from exactly ONE company
- This creates tax compatibility constraints
- Products with company A's taxes can only be used in company A's orders

**Returns:** `template_ids`

---

### STEP 5: CRM Lead Generation

**Generator:** `crm_lead_generator.generate_crm_leads()`

**Purpose:** Create leads/opportunities distributed across companies

**Process:**
1. Ensure sales teams exist
2. For each lead:
   - Link to random customer
   - Assign to random company: `company_id = random.choice(company_ids)`
   - Set type: 60% leads, 40% opportunities
   - Assign to sales team
3. Batch creation (800 per batch)
4. Update timestamps (180 days)

**Returns:** `lead_ids`

---

### STEP 6: Sales Order Generation

**Generator:** `sales_order_generator.generate_sales_orders()`

**Purpose:** Create sales orders with proper company-product-tax alignment

**Process:**
1. Get companies with sales taxes
2. Get active sales users (excluding Administrator)
3. Get customers from partners
4. Get products and **filter to invoice_policy='order' with taxes**
5. For each order:
   - Select random user (from any company)
   - Select random company
   - **Filter products to those with target company's taxes**
   - Generate 1-5 order lines with filtered products
   - Get warehouse for target company
   - Set `company_id` explicitly
6. Confirm 70% of orders
7. Batch creation (500 per batch)
8. Update timestamps for orders and lines

**Critical Product Filtering:**
```python
for product in products:
    product_tax_companies = set(product.taxes_id.mapped('company_id.id'))
    if company_id in product_tax_companies:
        compatible_products.append(product)
```

**Key Logic:**
- Orders assigned to random company
- Products filtered to match company's taxes
- This prevents "Incompatible companies" tax errors
- Salesmen can be from any company (not enforced)

**Returns:** `order_ids`

---

### STEP 7: Purchase Order Generation

**Generator:** `purchase_order_generator.generate_purchase_orders()`

**Purpose:** Create purchase orders distributed across companies

**Process:**
1. Get suppliers from partners
2. Get purchaseable products
3. For each order:
   - Select random supplier
   - Assign random company: `company_id = random.choice(company_ids)`
   - Generate 1-5 order lines
   - Add source document: `origin = 'REQ/{random}'`
4. Confirm 60% of orders
5. Batch creation (500 per batch)

**Returns:** `po_ids`

---

### STEP 8: Invoice Generation

**Generator:** `invoice_generator.generate_invoices()`

**Purpose:** Create invoices from confirmed orders

**Process:**
1. Find confirmed sales orders with `invoice_status='to invoice'`
2. Find confirmed purchase orders
3. Split count: 60% customer invoices, 40% vendor bills

**Customer Invoices:**
- For each order: `invoice = order._create_invoices()`
- Post 80% of invoices: `invoice.action_post()`

**Vendor Bills:**
- For each PO: `invoice = order.action_create_invoice()`
- Post 80% of bills

4. Batch processing (600 per batch)
5. Update timestamps (180 days)

**Key Logic:**
- Invoices inherit company from source order
- Only posted invoices get invoice numbers
- Failures logged but don't stop process

**Returns:** `invoice_ids`

---

### STEP 9: Payment Generation

**Generator:** `payment_generator.generate_payments()`

**Purpose:** Create and reconcile payments for posted invoices

**Process:**
1. Find posted unpaid invoices
2. Select `payment_ratio` (default 60%) to pay
3. For each invoice:
   - Determine payment type: inbound (customer) or outbound (vendor)
   - Get bank/cash journal for invoice's company
   - Generate random payment date (1-30 days after invoice)
   - Create payment: `AccountPayment.create()`
   - Post payment: `payment.action_post()`
   - Reconcile with invoice lines
4. Batch processing (600 per batch)

**Key Logic:**
- Payments must use journal from same company as invoice
- Reconciliation links payment and invoice lines

**Returns:** `payment_ids`

---

## Multi-Company Implementation

### Company Distribution Strategy

**Generated Companies:**
- Creates 2-5 companies (excluding "My Company" ID:1)
- Each company gets:
  - Tax groups cloned from base company
  - Sales and purchase taxes (15% default)
  - Journals (sale, purchase, general, cash, bank)

**Data Distribution:**
- **Users:** Round-robin across companies (single company per user)
- **Partners:** Shared (no company_id) - accessible to all
- **Products:** Each product assigned taxes from ONE company
- **Leads:** Random company assignment
- **Sales Orders:** Random company + filtered products
- **Purchase Orders:** Random company assignment
- **Invoices:** Inherit company from source order
- **Payments:** Use company-specific journals

### Tax Infrastructure

**Base Company Cloning:**
```
Base Company (ID:1)
├── Tax Groups → Cloned to new companies
└── Taxes → Cloned with remapped tax groups
```

**Product-Tax Binding:**
- Each product gets taxes from exactly one company
- Sales orders must use products with matching company taxes
- This enforces multi-company isolation at the product level

---

## Error Handling

### Batch-Level Recovery

Each generator uses batch processing with per-batch error handling:

```python
for batch in batches:
    try:
        records = Model.create(batch_data)
        env.cr.commit()
    except Exception as e:
        failed_batches += 1
        env.cr.rollback()
        continue  # Continue with next batch
```

**Benefits:**
- If batch 6 fails, batches 1-5 and 7+ still saved
- Controller continues through all 9 steps
- Final summary shows partial success

### Cron Job Management

**Problem:** CRM enrichment crons interfere with lead generation

**Solution:**
```python
# Before generation
cron_states = disable_cron_jobs(env, ['CRM: enrich leads', 'CRM%IAP%'])

try:
    # Generate data
finally:
    # Always restore
    restore_cron_jobs(env, cron_states)
```

---

## Performance Optimizations

### Batch Sizes
```python
PARTNER_BATCH_SIZE = 1000
LEAD_BATCH_SIZE = 800
SALE_ORDER_BATCH_SIZE = 500
PURCHASE_ORDER_BATCH_SIZE = 500
INVOICE_BATCH_SIZE = 600
PRODUCT_BATCH_SIZE = 100
```

### Pre-fetching
- User generator pre-fetches permission groups once
- Sales order generator pre-fetches users and products

### SQL Timestamp Updates
- Uses direct SQL updates instead of ORM `write()` calls
- Updates thousands of records in seconds
- Spreads dates realistically over time periods

### UI Limits
```python
MAX_ACTIVE_LEADS = 500
MAX_ACTIVE_PARTNERS = 10000
MAX_ACTIVE_ORDERS = 2000
MAX_ACTIVE_INVOICES = 1000
```

Auto-archives old records when limits exceeded.

---

## Test Scripts

### `generate_fresh_data.py`
- Deletes old generated users (pattern: `*.%@company.com`)
- Creates new populator with 'small' profile
- Runs generation
- Uses XML-RPC to Odoo at localhost:8069

### `verify_bulk_generation.py`
- **Part 1:** Multi-company distribution checks
  - Companies exist
  - Users distributed across companies
  - Partners distribution
  - Sales orders distributed
  - Multiple salesmen assigned
- **Part 2:** Data relationship checks
  - Products → Categories
  - Sales Orders → Customers
  - Orders → Order Lines
  - Lines → Products
  - Invoice generation
  - Product invoice policies
- Returns exit code 0/1 based on checks passed

---

## Known Limitations

### 1. Product-Company Tax Binding
Each product is assigned taxes from exactly one company, creating compatibility constraints. This means:
- Company A can only use products with Company A's taxes
- Sales order generation must filter products by company
- Not reflective of real-world shared products

### 2. User Company Assignment
Users are assigned to a single company (not multi-company enabled):
- `company_id`: Single company
- `company_ids`: List with single company
- In reality, users often have access to multiple companies

### 3. Partner Sharing
Partners have no `company_id`, making them shared across all companies. Real scenarios may need company-specific partners for:
- Company-specific pricing
- Company-specific contacts
- Legal entity separation

### 4. Warehouse Handling
Sales order generator tries to get company-specific warehouses but falls back to any warehouse if not found. This can cause:
- Orders in Company A using Company B's warehouse
- Stock move errors during delivery

### 5. Invoice Policy Dependency
System requires `invoice_policy='order'` on products:
- Delivery-based invoicing (`invoice_policy='delivery'`) not supported
- Requires processing stock moves (added complexity)
- Generator forces all products to 'order' policy

### 6. No Chart of Accounts
Generated companies get basic taxes and journals but:
- No complete chart of accounts installed
- No account hierarchy
- No fiscal positions beyond basics
- Suitable for testing but not production use

---

## What Could Be Broken?

### 1. **Tax Infrastructure Not Created Properly**

**Symptom:** "No tax found" or "Incompatible companies" errors when creating sales orders

**Root Cause Possibilities:**
- `_create_company_taxes()` fails silently
- Tax group creation fails due to missing `country_id`
- Tax cloning fails but error not logged
- Base company (ID:1) has no taxes to clone from

**Evidence to Look For:**
```python
company_taxes = Tax.search([('company_id', '=', company_id)])
# If empty for newly created companies → BROKEN
```

**Impact:** Sales orders cannot be created for affected companies

---

### 2. **Product Tax Assignment Mismatch**

**Symptom:** Sales orders fail with "Incompatible companies" even after product filtering

**Root Cause Possibilities:**
- `company_tax_map` is empty (no taxes found)
- Products created without taxes (`taxes_id = False`)
- Product filtering logic in sales order generator fails
- Tax cloning created taxes but with wrong company_id

**Evidence to Look For:**
```python
products = ProductTemplate.search([])
products_without_taxes = products.filtered(lambda p: not p.taxes_id)
# If most products have no taxes → BROKEN
```

**Impact:** Cannot generate sales orders, invoice generation fails

---

### 3. **Company ID Not Propagating to Orders**

**Symptom:** All sales orders assigned to "My Company" despite multi-company setup

**Root Cause Possibilities:**
- `new_company_ids` calculation wrong in controller
- Company filtering excludes all generated companies
- Sales order generator ignores `company_ids` parameter
- Odoo defaults to current user's company, overriding explicit setting

**Evidence to Look For:**
```python
orders = SaleOrder.search([])
company_dist = Counter(o.company_id.id for o in orders)
# If all orders in company 1 → BROKEN
```

**Impact:** No true multi-company testing possible

---

### 4. **Journal Creation Failures**

**Symptom:** Invoice generation fails with "No journal could be found"

**Root Cause Possibilities:**
- `_create_company_journals()` fails silently
- Journal code collision (not properly unique)
- Journal type not correctly set
- Company reference not set on journal

**Evidence to Look For:**
```python
for company in companies:
    journals = Journal.search([('company_id', '=', company.id)])
    if not journals:
        # Company has no journals → BROKEN
```

**Impact:** Cannot generate invoices for affected companies

---

### 5. **User-Company Assignment Broken**

**Symptom:** All sales orders show "Administrator" as salesperson, not distributed users

**Root Cause Possibilities:**
- User creation succeeds but `company_id` not set
- User search in sales order generator filters out all users
- User login duplicates cause creation failures
- Round-robin logic broken, always selects first user

**Evidence to Look For:**
```python
users = User.search([('share', '=', False), ('id', '!=', 1)])
for user in users:
    print(f"{user.name}: company={user.company_id.name}")
# If all users have company_id=False or company_id=1 → BROKEN
```

**Impact:** Poor user distribution testing, unrealistic data

---

### 6. **Product Filtering Returns Empty**

**Symptom:** Sales order generation fails with "No compatible products for company X"

**Root Cause Possibilities:**
- Product tax filtering logic too strict
- Products assigned taxes but from wrong companies
- `company_tax_map` built incorrectly
- Tax cloning assigned wrong company_id to taxes

**Evidence to Look For:**
```python
company_id = 2
products = ProductTemplate.search([])
compatible = []
for p in products:
    tax_companies = p.taxes_id.mapped('company_id.id')
    if company_id in tax_companies:
        compatible.append(p)
# If compatible list empty for all companies → BROKEN
```

**Impact:** Cannot create sales orders, system stalls

---

### 7. **Timestamp Updates Fail**

**Symptom:** All records have same create_date (recent), not spread over time

**Root Cause Possibilities:**
- SQL execution fails silently
- Table name incorrect in SQL query
- UTC timezone setting fails
- Commit not called after SQL updates

**Evidence to Look For:**
```python
partners = Partner.search([], limit=10)
dates = [p.create_date for p in partners]
# If all dates identical or all recent → BROKEN
```

**Impact:** Unrealistic data, poor testing of date-based features

---

### 8. **Invoice Generation Gets Wrong Status**

**Symptom:** Invoices created but not posted, no invoice numbers

**Root Cause Possibilities:**
- `action_post()` fails silently (80% should be posted)
- Order invoice policy still 'delivery' despite forced 'order'
- Missing required fields on invoice
- Company journal mismatch

**Evidence to Look For:**
```python
invoices = AccountMove.search([('move_type', '=', 'out_invoice')])
posted = invoices.filtered(lambda i: i.state == 'posted')
# If posted_count / total < 0.5 (should be ~0.8) → BROKEN
```

**Impact:** Payment reconciliation fails, no invoice numbers

---

### 9. **Payment Reconciliation Fails**

**Symptom:** Payments created but invoices still show "Not Paid"

**Root Cause Possibilities:**
- Reconciliation line filtering fails
- Account types don't match expected values
- Payment and invoice in different companies
- Journal not found for invoice company

**Evidence to Look For:**
```python
invoices = AccountMove.search([('state', '=', 'posted')])
paid = invoices.filtered(lambda i: i.payment_state == 'paid')
# If paid_count / posted_count << 0.6 (expected) → BROKEN
```

**Impact:** Payment testing not realistic

---

### 10. **Batch Commit Failures**

**Symptom:** Record counts much lower than expected, many batches fail

**Root Cause Possibilities:**
- Database constraints violated (unique constraints)
- Memory exhaustion mid-batch
- Related records missing (e.g., partner deleted before order created)
- Transaction deadlocks

**Evidence to Look For:**
```python
# Check logs for patterns like:
# "Batch 5 failed: ... Continuing with next batch"
# If >10% batches fail → BROKEN
```

**Impact:** Incomplete datasets, poor test coverage

---

### 11. **Fallback Product Creation Always Triggered**

**Symptom:** Only 5 basic products exist despite requesting 100+ product templates

**Root Cause Possibilities:**
- Product template generator fails completely
- Batch creation throws exceptions
- Tax assignment fails, causing all products to fail
- Category not found or invalid

**Evidence to Look For:**
```python
products = ProductTemplate.search([('sale_ok', '=', True)])
# If len(products) < 10 after "creating 100" → BROKEN
```

**Impact:** Order line diversity poor, tax testing inadequate

---

### 12. **Company Warehouse Not Found**

**Symptom:** "Warehouse not found" warnings in logs, orders use wrong warehouse

**Root Cause Possibilities:**
- Warehouses not auto-created with company
- Warehouse search filters too strict
- Company reference not set on warehouse

**Evidence to Look For:**
```python
for company in companies:
    warehouses = Warehouse.search([('company_id', '=', company.id)])
    if not warehouses:
        # Company missing warehouse → BROKEN
```

**Impact:** Stock move errors, wrong company inventory

---

### 13. **Round-Robin User Assignment Broken**

**Symptom:** Same few users assigned to all orders, not distributed

**Root Cause Possibilities:**
- User list filtered to empty
- Random selection not truly random (seed issue)
- Pre-selected user logic always triggers
- User search returns users from wrong companies

**Evidence to Look For:**
```python
orders = SaleOrder.search([], limit=100)
user_dist = Counter(o.user_id.id for o in orders)
# If >80% orders have same user → BROKEN
```

**Impact:** Poor multi-user testing

---

### 14. **Controller Filter Excludes All Companies**

**Symptom:** `new_company_ids` is empty or contains only ID:1

**Root Cause Possibilities:**
```python
new_company_ids = [cid for cid in company_ids if cid != 1]
if not new_company_ids:
    new_company_ids = [self.env.company.id]
```
- Company generator returns [1] only (no new companies created)
- Company creation completely fails
- Fallback always triggers

**Evidence to Look For:**
```python
companies = Company.search([('id', '!=', 1)])
# If len(companies) == 0 after "creating 2 companies" → BROKEN
```

**Impact:** No multi-company data generated at all

---

### 15. **Cron Restore Fails**

**Symptom:** CRM crons stay disabled after generation

**Root Cause Possibilities:**
- Exception during generation prevents finally block
- Cron IDs changed during generation
- Permission issues restoring cron state

**Evidence to Look For:**
```python
crons = Cron.search([('name', 'ilike', 'CRM%enrich%')])
inactive = crons.filtered(lambda c: not c.active)
# If crons still inactive after generation → BROKEN
```

**Impact:** Normal Odoo operations disrupted

---

## Common Breaking Points Summary

| Issue | Detection | Impact Severity |
|-------|-----------|----------------|
| Tax infrastructure missing | No taxes found for company | **CRITICAL** |
| Products without taxes | Products.taxes_id empty | **CRITICAL** |
| Company ID not set on orders | All orders company_id=1 | **HIGH** |
| Journals missing | Invoice creation fails | **CRITICAL** |
| Users not distributed | All orders user_id=1 | **MEDIUM** |
| Product filter empty | Compatible products=0 | **CRITICAL** |
| Timestamps not updated | All dates recent | **LOW** |
| Invoices not posted | Payment_state always draft | **MEDIUM** |
| Payments not reconciled | Invoices show unpaid | **MEDIUM** |
| High batch failure rate | >10% batches fail | **HIGH** |
| Fallback products only | Product count < 10 | **HIGH** |
| Warehouses missing | Warnings in logs | **MEDIUM** |
| User assignment not random | >80% same user | **LOW** |
| No new companies created | Companies.count=1 | **CRITICAL** |
| Crons not restored | Crons stay disabled | **LOW** |

---

## Verification Points

To diagnose issues, check these key indicators:

1. **Company Infrastructure:**
   ```python
   companies = Company.search([('id', '!=', 1)])
   for company in companies:
       taxes = Tax.search([('company_id', '=', company.id)])
       journals = Journal.search([('company_id', '=', company.id)])
       print(f"{company.name}: {len(taxes)} taxes, {len(journals)} journals")
   ```

2. **Product-Tax Linkage:**
   ```python
   products = ProductTemplate.search([('sale_ok', '=', True)])
   no_taxes = products.filtered(lambda p: not p.taxes_id)
   print(f"{len(no_taxes)}/{len(products)} products have no taxes")
   ```

3. **Multi-Company Distribution:**
   ```python
   orders = SaleOrder.search([])
   company_dist = Counter(o.company_id.id for o in orders)
   print(f"Orders across {len(company_dist)} companies")
   ```

4. **User Distribution:**
   ```python
   orders = SaleOrder.search([], limit=100)
   user_dist = Counter(o.user_id.name for o in orders)
   print(f"Top 5 users: {user_dist.most_common(5)}")
   ```

5. **Invoice Status:**
   ```python
   invoices = AccountMove.search([('move_type', '=', 'out_invoice')])
   posted = invoices.filtered(lambda i: i.state == 'posted')
   print(f"{len(posted)}/{len(invoices)} invoices posted")
   ```

---

## Conclusion

The bulk data generator follows a well-structured 9-step flow with modular generators, batch processing, and error recovery. However, the multi-company + tax infrastructure dependency creates multiple fragile points where failures can cascade:

**Critical Path:**
```
Company Creation → Tax Cloning → Product Tax Assignment → 
Product Filtering → Sales Order Creation → Invoice Generation
```

If any step in this chain breaks, subsequent steps fail. The most likely breaking points are:
1. Tax infrastructure not created/cloned properly
2. Products not assigned correct company-specific taxes  
3. Product filtering returning empty results
4. Company IDs not propagating correctly through the flow

The verification script (`verify_bulk_generation.py`) checks most of these points but relies on the data actually being created first.
