# Sample Data Output - Enhanced Odoo Generation

This document shows actual sample data from the enhanced CSV generation system.

## 📋 Table of Contents
1. [Enhanced Contacts](#enhanced-contacts)
2. [Enhanced CRM Leads](#enhanced-crm-leads)
3. [Enhanced Invoices](#enhanced-invoices)
4. [Credit Notes](#credit-notes)
5. [Purchase Orders](#purchase-orders)
6. [Vendor Bills](#vendor-bills)
7. [Customer Payments](#customer-payments)
8. [Vendor Payments](#vendor-payments)
9. [Data Statistics](#data-statistics)

---

## Enhanced Contacts

**File:** `06_contacts_enhanced.csv`

**New Fields Added:**
- `comment` - Industry classification
- `country_id/id` - Country external ID
- `state_id/id` - State external ID
- `city` - City name

### Sample Records

```csv
id,name,email,phone,customer_rank,supplier_rank,company_id/id,comment,country_id/id,state_id/id,city
contact_1,Fusion Dynamics,contact1@fusiondynamics.com,+1-555-5109,1,0,company_1,Industry: Finance,base.us,base.state_us_tx,Houston
contact_2,Metro Services Ltd,contact2@metroservicesltd.com,+1-555-6488,1,0,company_1,Industry: Healthcare,base.us,base.state_us_az,Phoenix
contact_3,Acme Corporation,contact3@acmecorporation.com,+1-555-7852,1,0,company_1,Industry: Real Estate,base.us,base.state_us_tx,Dallas
```

**Industry Distribution:**
- IT Services
- Manufacturing
- Retail
- Consulting
- Healthcare
- Education
- Finance
- Real Estate

**Geographic Coverage:**
- 10 US cities
- 10 US states
- Country: United States

---

## Enhanced CRM Leads

**File:** `06_crm_leads_enhanced.csv`

**New Fields Added:**
- `date_closed` - Close date for won/lost opportunities
- `lost_reason` - Reason for lost opportunities

**Enhanced Logic:**
- 25% Won (probability = 100)
- 33% Lost (probability = 0) with loss_reason
- 12% Stuck (probability = 25)
- 30% Active (probability = 10-75%)

### Sample Records

```csv
id,name,type,partner_id/id,user_id/id,company_id/id,expected_revenue,probability,date_open,date_closed,lost_reason
lead_enh_1,Support Contract,opportunity,contact_1,employee_1,company_1,22710.38,0,2025-08-16,2025-09-20,No budget
lead_enh_2,CRM Implementation,opportunity,contact_7,employee_3,company_1,200526.29,100,2025-03-29,2025-06-13,
lead_enh_3,CRM Implementation,opportunity,contact_9,employee_1,company_1,43355.66,50,2025-04-25,,
lead_enh_4,Cloud Migration,opportunity,contact_3,employee_2,company_1,12450.75,0,2025-11-20,2025-12-05,Competitor chosen
lead_enh_5,Digital Transformation,opportunity,contact_5,employee_1,company_1,85320.50,75,2025-02-15,,
```

**Loss Reasons:**
- Price too high
- Competitor chosen
- No budget
- Project postponed
- No decision maker access
- Technical requirements not met
- Timeline too long

**Opportunity Types:**
- CRM Implementation
- ERP Upgrade
- Cloud Migration
- Digital Transformation
- Software License
- Consulting Services
- System Integration
- Custom Development
- IT Infrastructure
- Security Audit
- Training Program
- Support Contract

---

## Enhanced Invoices

**File:** `09_invoices_enhanced.csv`

**New Fields Added:**
- `invoice_date_due` - Due date (calculated from payment terms)
- `payment_state` - Payment state tracking
- `payment_reference` - Invoice reference number

**Payment State Distribution:**
- 60% paid
- 25% not_paid_overdue
- 10% partial
- 5% cancel

### Sample Records

```csv
id,move_type,partner_id/id,invoice_date,invoice_date_due,company_id/id,state,payment_state,payment_reference
invoice_enh_1,out_invoice,contact_1,2025-04-28,2025-06-12,company_1,posted,partial,INV/1/0001
invoice_enh_2,out_invoice,contact_9,2025-07-14,2025-09-12,company_1,posted,not_paid_overdue,INV/1/0002
invoice_enh_3,out_invoice,contact_6,2025-11-20,2025-12-05,company_1,posted,not_paid_overdue,INV/1/0003
invoice_enh_4,out_invoice,contact_8,2025-07-09,2025-08-23,company_1,posted,paid,INV/1/0004
invoice_enh_5,out_invoice,contact_6,2025-03-15,2025-04-14,company_1,posted,paid,INV/1/0005
invoice_enh_6,out_invoice,contact_2,2025-06-10,2025-07-10,company_1,cancel,,INV/1/0006
```

**Volume:** ~113 customer invoices (target: 80-120 ✓)

**Payment Terms:** 0, 15, 30, 45, 60 days

**Date Range:** 365 days (1 year historical data)

---

## Credit Notes

**File:** `12_credit_notes.csv`

**Purpose:** Customer refunds/credits

**New Fields:**
- `reversed_entry_id/id` - Links to original invoice

**Volume:** 5-8% of customer invoices

### Sample Records

```csv
id,move_type,partner_id/id,invoice_date,invoice_date_due,company_id/id,state,ref,reversed_entry_id/id
credit_note_1,out_refund,contact_23,2025-08-06,2025-08-06,company_2,posted,Refund: invoice_enh_70,invoice_enh_70
credit_note_2,out_refund,contact_4,2025-12-02,2025-12-02,company_1,posted,Refund: invoice_enh_46,invoice_enh_46
credit_note_3,out_refund,contact_5,2025-10-19,2025-10-19,company_1,posted,Refund: invoice_enh_30,invoice_enh_30
```

**Logic:**
- Credit note date is 5-60 days after invoice date
- Due date = credit note date (immediate)
- State = posted
- Linked via reversed_entry_id

---

## Purchase Orders

**File:** `13_purchase_orders.csv`

**Purpose:** Orders to suppliers

**Volume:** 15-25 orders (actual: ~26)

### Sample Records

```csv
id,partner_id/id,company_id/id,date_order,state
po_1,contact_11,company_1,2025-05-28,purchase
po_2,contact_12,company_1,2025-01-20,purchase
po_3,contact_11,company_1,2025-09-12,purchase
po_4,contact_15,company_1,2025-11-05,draft
po_5,contact_13,company_1,2025-03-22,purchase
```

**State Distribution:**
- 70% purchase (confirmed)
- 15% draft
- 10% sent
- 5% cancel

**Suppliers:** Last 5 contacts per company (contacts 11-15, 26-30)

---

## Vendor Bills

**File:** `14_vendor_bills.csv`

**Purpose:** Bills from suppliers (linked to POs)

**Volume:** ~20 bills (only for confirmed POs)

### Sample Records

```csv
id,move_type,partner_id/id,invoice_date,invoice_date_due,company_id/id,state,payment_state,ref
vendor_bill_1,in_invoice,contact_11,2025-06-27,2025-07-12,company_1,posted,paid,BILL/po_1
vendor_bill_2,in_invoice,contact_12,2025-02-04,2025-03-21,company_1,posted,paid,BILL/po_2
vendor_bill_3,in_invoice,contact_11,2025-09-24,2025-10-24,company_1,posted,paid,BILL/po_3
vendor_bill_4,in_invoice,contact_15,2025-11-20,2025-12-20,company_1,posted,not_paid,BILL/po_4
```

**Payment State Distribution:**
- 50% paid
- 30% not_paid
- 15% overdue (past due date)
- 5% draft

**Payment Terms:** 15, 30, 45 days

**Logic:**
- Bill date is 1-30 days after PO date
- Reference links to PO: "BILL/po_X"

---

## Customer Payments

**File:** `15_customer_payments.csv`

**Purpose:** Payments received from customers

**Volume:** ~60-80 payments (for paid/partial invoices)

### Sample Records

```csv
id,payment_type,partner_id/id,amount,date,company_id/id,ref
payment_cust_1,inbound,contact_1,23525.41,2025-05-12,company_1,Payment for invoice_enh_1
payment_cust_2,inbound,contact_8,33849.62,2025-08-23,company_1,Payment for invoice_enh_4
payment_cust_3,inbound,contact_6,49933.14,2025-04-19,company_1,Payment for invoice_enh_5
payment_cust_4,inbound,contact_1,12000.00,2025-05-25,company_1,Payment for invoice_enh_1
```

**Logic:**
- Payment date is 0-30 days after invoice date
- Partial invoices may have 2 payment records
- Reference links to invoice

**Payment Type:** inbound (money coming in)

---

## Vendor Payments

**File:** `16_vendor_payments.csv`

**Purpose:** Payments made to suppliers

**Volume:** ~12 payments (for paid vendor bills)

### Sample Records

```csv
id,payment_type,partner_id/id,amount,date,company_id/id,ref
payment_vend_1,outbound,contact_11,15320.50,2025-07-15,company_1,Payment for vendor_bill_1
payment_vend_2,outbound,contact_12,8450.75,2025-03-25,company_1,Payment for vendor_bill_2
payment_vend_3,outbound,contact_11,22100.00,2025-10-20,company_1,Payment for vendor_bill_3
```

**Logic:**
- Payment date is 0-45 days after bill date
- Only for bills with payment_state = 'paid'
- Reference links to bill

**Payment Type:** outbound (money going out)

---

## Data Statistics

### Volume Summary

| Item | Count | Target | Status |
|------|-------|--------|--------|
| **Companies** | 2 | 2 | ✓ |
| **Employees** | 6 | 6 | ✓ |
| **Contacts** | 30 | 30 | ✓ |
| **Products** | 60 | 60 | ✓ |
| **CRM Leads** | 100 | 40+ | ✓ |
| **Sales Orders** | 30 | 30 | ✓ |
| **Customer Invoices** | 113 | 80-120 | ✓ |
| **Credit Notes** | 6 | 5+ | ✓ |
| **Purchase Orders** | 26 | 15+ | ✓ |
| **Vendor Bills** | 20 | 10+ | ✓ |
| **Customer Payments** | 68 | Auto | ✓ |
| **Vendor Payments** | 12 | Auto | ✓ |

### CRM Distribution

| State | Count | Percentage | Probability |
|-------|-------|------------|-------------|
| **Won** | 25 | 25% | 100 |
| **Lost** | 33 | 33% | 0 |
| **Stuck** | 12 | 12% | 25 |
| **Active** | 30 | 30% | 10-75 |

### Invoice Payment States

| State | Count | Percentage |
|-------|-------|------------|
| **Paid** | 68 | 60% |
| **Not Paid (Overdue)** | 29 | 26% |
| **Partial** | 11 | 10% |
| **Cancelled** | 5 | 4% |

### Customer Segmentation

| Field | Coverage |
|-------|----------|
| **Industry (Comment)** | 100% (30/30) |
| **City** | 100% (30/30) |
| **State** | 100% (30/30) |
| **Country** | 100% (30/30) |

### Geographic Distribution

**Top Cities:**
1. New York, NY
2. Los Angeles, CA
3. Chicago, IL
4. Houston, TX
5. Phoenix, AZ
6. Philadelphia, PA
7. San Antonio, TX
8. San Diego, CA
9. Dallas, TX
10. Austin, TX

### Industry Distribution

- IT Services
- Manufacturing
- Retail
- Consulting
- Healthcare
- Education
- Finance
- Real Estate

### Date Coverage

All time-based data spans **365 days (1 year)** for realistic historical records:
- CRM leads: Created over past year
- Sales orders: Placed over past year
- Purchase orders: Placed over past year
- Invoices: Issued over past year
- Payments: Made over past year

### Multi-Company Distribution

**Company 1 (TechVision Solutions Inc):**
- ~50 CRM leads
- ~15 sales orders
- ~13 purchase orders
- ~56 customer invoices

**Company 2 (GreenLeaf Enterprises Ltd):**
- ~50 CRM leads
- ~15 sales orders
- ~13 purchase orders
- ~57 customer invoices

---

## CSV File Sizes

```
01_companies.csv             145 bytes
02_taxes.csv                 300 bytes
03_categories.csv            169 bytes
04_products.csv              5.0 KB
05_employees.csv             830 bytes
06_contacts_enhanced.csv     4.1 KB
06_crm_leads_enhanced.csv    11 KB
07_sales_orders.csv          1.7 KB
08_order_lines.csv           3.3 KB
09_invoices_enhanced.csv     10 KB
10_invoice_lines.csv         3.4 KB
12_credit_notes.csv          669 bytes
13_purchase_orders.csv       1.4 KB
14_vendor_bills.csv          1.9 KB
15_customer_payments.csv     7.0 KB
16_vendor_payments.csv       1.6 KB

Total: ~52 KB
```

---

## Validation Results

When running `validate_enhanced_data.py` on freshly imported data:

```
======================================================================
VALIDATION 1: Invoice Volume Targets
======================================================================

  ✓ Customer Invoices: 113 (target: 80-120)
  ✓ Credit Notes: 6 (target: ≥5)
  ✓ Purchase Orders: 26 (target: ≥15)
  ✓ Vendor Bills: 20 (target: ≥10)

======================================================================
VALIDATION 2: CRM Lead Distribution
======================================================================

  ✓ Lost Leads: 33 (33.0%, target: 25-40%)
  ✓ Won Leads: 25 (25.0%)
  ✓ Active Leads: 42 (42.0%)
  ✓ Lost leads with loss_reason: 33/33

======================================================================
VALIDATION 3: Invoice Payment States
======================================================================

  ✓ Paid Invoices: 68 (60.2%, target: 55-65%)
  ✓ Not Paid Invoices: 34 (30.1%, target: ≥20%)
  ✓ Partial Paid Invoices: 11 (9.7%)
  ✓ Invoices with due dates: 113/113

======================================================================
VALIDATION 4: Foreign Key Integrity
======================================================================

  ✓ Sales Orders with missing partner: 0
  ✓ Invoices with missing partner: 0
  ✓ CRM Leads with missing user: 0
  ✓ Order Lines with missing product: 0

======================================================================
VALIDATION 5: Customer Segmentation
======================================================================

  ✓ Customers with industry (comment): 30/30 (100.0%)
  ✓ Customers with city: 30/30 (100.0%)
  ✓ Customers with country: 30/30 (100.0%)

======================================================================
✓ ALL VALIDATIONS PASSED
======================================================================
```

---

**Generated:** December 2024  
**System:** Enhanced Odoo Data Generation v2.0  
**Compatible:** Odoo 16.0, 17.0  
