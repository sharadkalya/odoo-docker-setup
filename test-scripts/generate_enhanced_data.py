#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ENHANCED CSV Data Generator for Odoo 17 - Business Realism Extensions
Extends existing generator with: CRM losses, payment states, credit notes, 
purchases, vendor bills, customer segmentation
Phase 1: Faker for realistic names
Phase 2: Auto-detect volumes from base generation
"""

import csv
import random
import os
from datetime import datetime, timedelta
from faker import Faker

# Initialize Faker
fake = Faker()

# Use existing OUTPUT_DIR
OUTPUT_DIR = "/tmp/odoo_csv_data"

# Auto-detected configuration (will be populated by detect_config())
DETECTED_CONFIG = {}

# New data for enhancements
INDUSTRIES = ['IT Services', 'Manufacturing', 'Retail', 'Consulting', 'Healthcare', 'Education', 'Finance', 'Real Estate']

CRM_LOSS_REASONS = [
    'Price too high',
    'Competitor chosen',
    'No budget',
    'Project postponed',
    'No decision maker access',
    'Technical requirements not met',
    'Timeline too long'
]

PURCHASE_PRODUCTS = [
    ('Office Supplies Bulk', 500.00),
    ('IT Equipment', 2500.00),
    ('Software Licenses', 1200.00),
    ('Furniture Set', 3500.00),
    ('Server Hardware', 8000.00),
    ('Network Equipment', 1800.00),
    ('Cleaning Services', 800.00),
    ('Consulting Services', 5000.00),
]


def detect_config():
    """Auto-detect configuration from generated base CSV files"""
    config = {}
    
    # Count companies
    companies_file = os.path.join(OUTPUT_DIR, '01_companies.csv')
    if os.path.exists(companies_file):
        with open(companies_file, 'r') as f:
            config['num_companies'] = len(f.readlines()) - 1  # Exclude header
    
    # Count contacts
    contacts_file = os.path.join(OUTPUT_DIR, '06_contacts.csv')
    if os.path.exists(contacts_file):
        with open(contacts_file, 'r') as f:
            reader = csv.DictReader(f)
            contacts = list(reader)
            config['total_contacts'] = len(contacts)
            if config.get('num_companies'):
                config['contacts_per_company'] = config['total_contacts'] // config['num_companies']
                # Count customers vs suppliers
                customers = sum(1 for c in contacts if c['customer_rank'] == '1')
                config['customers_per_company'] = customers // config['num_companies']
    
    # Count employees
    employees_file = os.path.join(OUTPUT_DIR, '05_employees.csv')
    if os.path.exists(employees_file):
        with open(employees_file, 'r') as f:
            total_employees = len(f.readlines()) - 1
            if config.get('num_companies'):
                config['employees_per_company'] = total_employees // config['num_companies']
    
    # Count sales orders
    sales_file = os.path.join(OUTPUT_DIR, '07_sales_orders.csv')
    if os.path.exists(sales_file):
        with open(sales_file, 'r') as f:
            total_orders = len(f.readlines()) - 1
            if config.get('num_companies'):
                config['sales_orders_per_company'] = total_orders // config['num_companies']
    
    return config

def enhance_contacts_with_segmentation():
    """Read existing contacts and create enhanced version with realistic segmentation"""
    input_file = os.path.join(OUTPUT_DIR, '06_contacts.csv')
    output_file = os.path.join(OUTPUT_DIR, '06_contacts_enhanced.csv')
    
    if not os.path.exists(input_file):
        print(f"⚠️ {input_file} not found, skipping contact enhancement")
        return None
    
    with open(input_file, 'r') as infile:
        reader = csv.DictReader(infile)
        contacts = list(reader)
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'name', 'email', 'phone', 'customer_rank', 'supplier_rank',
            'company_id/id', 'comment', 'country_id/id', 'city'
        ])
        
        for contact in contacts:
            industry = random.choice(INDUSTRIES)
            # Use Faker for realistic city
            city = fake.city()
            
            writer.writerow([
                contact['id'],
                contact['name'],
                contact['email'],
                contact['phone'],
                contact['customer_rank'],
                contact['supplier_rank'],
                contact['company_id/id'],
                f"Industry: {industry}",  # Use comment field instead of industry_id
                'base.us',  # United States
                city
            ])
    
    print(f"✓ Enhanced contacts with segmentation: {output_file}")
    return output_file


def generate_crm_leads_enhanced():
    """Generate enhanced CRM leads with WON/LOST/STUCK states"""
    filename = os.path.join(OUTPUT_DIR, '06_crm_leads_enhanced.csv')
    
    # Enhanced stage distributions
    # 30-35% LOST, 10-15% STUCK, rest WON or IN_PROGRESS
    stage_types = [
        ('won', 0.25, 100),      # 25% won, probability=100
        ('lost', 0.33, 0),       # 33% lost, probability=0
        ('stuck', 0.12, 25),     # 12% stuck/dormant, probability=25
        ('active', 0.30, None),  # 30% active (various probabilities)
    ]
    
    active_probabilities = [10, 25, 50, 75]
    
    opportunity_types = [
        'CRM Implementation', 'ERP Upgrade', 'Cloud Migration',
        'Digital Transformation', 'Software License', 'Consulting Services',
        'System Integration', 'Custom Development', 'IT Infrastructure',
        'Security Audit', 'Training Program', 'Support Contract'
    ]
    
    revenue_ranges = [
        (5000, 15000, 0.30),
        (15000, 50000, 0.40),
        (50000, 150000, 0.25),
        (150000, 500000, 0.05)
    ]
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'name', 'type', 'partner_id/id', 'user_id/id', 
            'company_id/id', 'expected_revenue', 'probability', 
            'date_open', 'date_closed', 'description'
        ])
        
        lead_id = 1
        
        num_companies = DETECTED_CONFIG.get('num_companies', 2)
        contacts_per_company = DETECTED_CONFIG.get('contacts_per_company', 15)
        customers_per_company = DETECTED_CONFIG.get('customers_per_company', 10)
        employees_per_company = DETECTED_CONFIG.get('employees_per_company', 3)
        
        # Generate 50 leads per company (or scale based on volume)
        leads_per_company = 50
        if contacts_per_company > 50:
            # Scale up for larger datasets
            leads_per_company = min(contacts_per_company * 5, 1000)
        
        for company_idx in range(1, num_companies + 1):
            customer_offset = (company_idx - 1) * contacts_per_company
            employee_offset = (company_idx - 1) * employees_per_company
            
            for i in range(leads_per_company):
                # Random customer from this company's customers
                customer_id = customer_offset + random.randint(1, customers_per_company)
                
                # Random salesperson from this company
                employee_id = employee_offset + random.randint(1, employees_per_company)
                
                # Determine stage type
                stage_info = random.choices(
                    stage_types,
                    weights=[s[1] for s in stage_types]
                )[0]
                
                stage_type, _, base_prob = stage_info
                
                # Set probability based on stage
                if base_prob is None:
                    probability = random.choice(active_probabilities)
                else:
                    probability = base_prob
                
                # Revenue
                revenue_choice = random.choices(
                    revenue_ranges,
                    weights=[r[2] for r in revenue_ranges]
                )[0]
                expected_revenue = round(random.uniform(revenue_choice[0], revenue_choice[1]), 2)
                
                # Dates
                days_ago = random.randint(1, 365)  # At least 1 day ago to avoid division errors
                date_open = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
                
                # Close date for won/lost
                date_closed = ''
                lost_reason = ''
                
                if stage_type in ['won', 'lost']:
                    # Close date is after open date but within last 300 days
                    max_close_days = min(days_ago - 1, 300)
                    close_days_ago = random.randint(0, max(0, max_close_days))  # Ensure non-negative
                    date_closed = (datetime.now() - timedelta(days=close_days_ago)).strftime('%Y-%m-%d')
                    
                    if stage_type == 'lost':
                        lost_reason = random.choice(CRM_LOSS_REASONS)
                
                opportunity_name = random.choice(opportunity_types)
                lead_type = 'opportunity' if stage_type != 'lead' else 'lead'
                
                # Build description with loss reason if applicable
                description = ''
                if stage_type == 'lost' and lost_reason:
                    description = f"Lost reason: {lost_reason}"
                
                writer.writerow([
                    f"lead_enh_{lead_id}",
                    opportunity_name,
                    lead_type,
                    f"contact_{customer_id}",
                    f"employee_{employee_id}",
                    f"company_{company_idx}",
                    expected_revenue,
                    probability,
                    date_open,
                    date_closed,
                    description
                ])
                lead_id += 1
    
    print(f"✓ Generated enhanced CRM leads (with WON/LOST): {filename}")
    return filename, lead_id - 1


def generate_enhanced_invoices():
    """Generate enhanced customer invoices with proper payment states"""
    filename = os.path.join(OUTPUT_DIR, '09_invoices_enhanced.csv')
    
    # Payment state distribution
    # 60% PAID, 25% OVERDUE, 10% PARTIAL, 5% CANCELLED
    payment_states = [
        ('paid', 0.60),
        ('not_paid_overdue', 0.25),
        ('partial', 0.10),
        ('cancel', 0.05)
    ]
    
    invoice_data = []
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'move_type', 'partner_id/id', 'invoice_date', 'invoice_date_due',
            'company_id/id', 'state', 'payment_state', 'payment_reference'
        ])
        
        invoice_id = 1
        
        for company_idx in [1, 2]:
            # Generate 50-60 invoices per company
            num_invoices = random.randint(50, 60)
            
            for i in range(num_invoices):
                customer_offset = (company_idx - 1) * 15
                customer_id = customer_offset + random.randint(1, 10)
                
                # Invoice date
                days_ago = random.randint(0, 365)
                invoice_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
                
                # Payment state
                p_state_choice = random.choices(
                    payment_states,
                    weights=[p[1] for p in payment_states]
                )[0]
                
                p_state = p_state_choice[0]
                
                # Due date logic
                payment_terms_days = random.choice([0, 15, 30, 45, 60])
                due_date = (datetime.strptime(invoice_date, '%Y-%m-%d') + timedelta(days=payment_terms_days)).strftime('%Y-%m-%d')
                
                # For overdue: ensure due_date < today
                if p_state == 'not_paid_overdue':
                    overdue_days = random.randint(1, 90)
                    due_date = (datetime.now() - timedelta(days=overdue_days)).strftime('%Y-%m-%d')
                    invoice_date = (datetime.strptime(due_date, '%Y-%m-%d') - timedelta(days=payment_terms_days)).strftime('%Y-%m-%d')
                
                # State
                if p_state == 'cancel':
                    state = 'cancel'
                    payment_state = ''
                else:
                    state = 'posted'
                    payment_state = p_state if p_state != 'cancel' else ''
                
                payment_ref = f"INV/{company_idx}/{invoice_id:04d}"
                
                writer.writerow([
                    f"invoice_enh_{invoice_id}",
                    'out_invoice',
                    f"contact_{customer_id}",
                    invoice_date,
                    due_date,
                    f"company_{company_idx}",
                    state,
                    payment_state,
                    payment_ref
                ])
                
                invoice_data.append({
                    'id': f"invoice_enh_{invoice_id}",
                    'company_idx': company_idx,
                    'customer_id': customer_id,
                    'invoice_date': invoice_date,
                    'payment_state': p_state,
                    'state': state
                })
                
                invoice_id += 1
    
    print(f"✓ Generated enhanced invoices: {filename}")
    return filename, invoice_data


def generate_credit_notes(invoice_data):
    """Generate credit notes (5-8% of invoices)"""
    filename = os.path.join(OUTPUT_DIR, '12_credit_notes.csv')
    
    # Select 5-8% of invoices for credit notes
    num_credit_notes = max(int(len(invoice_data) * random.uniform(0.05, 0.08)), 5)
    eligible_invoices = [inv for inv in invoice_data if inv['state'] == 'posted']
    selected_invoices = random.sample(eligible_invoices, min(num_credit_notes, len(eligible_invoices)))
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'move_type', 'partner_id/id', 'invoice_date', 'invoice_date_due',
            'company_id/id', 'state', 'ref', 'reversed_entry_id/id'
        ])
        
        for idx, inv in enumerate(selected_invoices, 1):
            # Credit note date is after invoice date
            invoice_date_obj = datetime.strptime(inv['invoice_date'], '%Y-%m-%d')
            cn_days_after = random.randint(5, 60)
            cn_date = (invoice_date_obj + timedelta(days=cn_days_after)).strftime('%Y-%m-%d')
            cn_due_date = cn_date  # Credit notes typically due immediately
            
            writer.writerow([
                f"credit_note_{idx}",
                'out_refund',
                f"contact_{inv['customer_id']}",
                cn_date,
                cn_due_date,
                f"company_{inv['company_idx']}",
                'posted',
                f"Refund: {inv['id']}",
                inv['id']
            ])
    
    print(f"✓ Generated credit notes: {filename}")
    return filename


def generate_purchase_orders():
    """Generate purchase orders"""
    filename = os.path.join(OUTPUT_DIR, '13_purchase_orders.csv')
    
    po_states = [
        ('draft', 0.15),
        ('sent', 0.10),
        ('purchase', 0.70),
        ('cancel', 0.05)
    ]
    
    po_data = []
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'partner_id/id', 'company_id/id', 'date_order', 'state'
        ])
        
        po_id = 1
        
        for company_idx in [1, 2]:
            # 12-15 POs per company
            num_pos = random.randint(12, 15)
            
            for i in range(num_pos):
                # Supplier (last 5 contacts per company are suppliers)
                supplier_offset = (company_idx - 1) * 15 + 10
                supplier_id = supplier_offset + random.randint(1, 5)
                
                # PO date
                days_ago = random.randint(0, 365)
                po_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
                
                # State
                state = random.choices(
                    [s[0] for s in po_states],
                    weights=[s[1] for s in po_states]
                )[0]
                
                writer.writerow([
                    f"po_{po_id}",
                    f"contact_{supplier_id}",
                    f"company_{company_idx}",
                    po_date,
                    state
                ])
                
                po_data.append({
                    'id': f"po_{po_id}",
                    'company_idx': company_idx,
                    'supplier_id': supplier_id,
                    'date': po_date,
                    'state': state
                })
                
                po_id += 1
    
    print(f"✓ Generated purchase orders: {filename}")
    return filename, po_data


def generate_vendor_bills(po_data):
    """Generate vendor bills linked to purchase orders"""
    filename = os.path.join(OUTPUT_DIR, '14_vendor_bills.csv')
    
    # Bill states
    bill_states = [
        ('posted_paid', 0.50),
        ('posted_not_paid', 0.30),
        ('posted_overdue', 0.15),
        ('draft', 0.05)
    ]
    
    # Only create bills for confirmed POs
    confirmed_pos = [po for po in po_data if po['state'] == 'purchase']
    
    bill_data = []
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'move_type', 'partner_id/id', 'invoice_date', 'invoice_date_due',
            'company_id/id', 'state', 'payment_state', 'ref'
        ])
        
        for idx, po in enumerate(confirmed_pos, 1):
            # Bill date after PO date
            po_date_obj = datetime.strptime(po['date'], '%Y-%m-%d')
            bill_days_after = random.randint(1, 30)
            bill_date = (po_date_obj + timedelta(days=bill_days_after)).strftime('%Y-%m-%d')
            
            # Bill state
            bill_state_choice = random.choices(
                bill_states,
                weights=[s[1] for s in bill_states]
                )[0]
            
            bill_state = bill_state_choice[0]
            
            # Due date
            payment_terms = random.choice([15, 30, 45])
            due_date = (datetime.strptime(bill_date, '%Y-%m-%d') + timedelta(days=payment_terms)).strftime('%Y-%m-%d')
            
            # For overdue bills
            if bill_state == 'posted_overdue':
                overdue_days = random.randint(1, 60)
                due_date = (datetime.now() - timedelta(days=overdue_days)).strftime('%Y-%m-%d')
                bill_date = (datetime.strptime(due_date, '%Y-%m-%d') - timedelta(days=payment_terms)).strftime('%Y-%m-%d')
            
            # Map state
            if bill_state == 'draft':
                state = 'draft'
                payment_state = ''
            else:
                state = 'posted'
                if 'paid' in bill_state:
                    payment_state = 'paid'
                elif 'overdue' in bill_state:
                    payment_state = 'not_paid'
                else:
                    payment_state = 'not_paid'
            
            writer.writerow([
                f"vendor_bill_{idx}",
                'in_invoice',
                f"contact_{po['supplier_id']}",
                bill_date,
                due_date,
                f"company_{po['company_idx']}",
                state,
                payment_state,
                f"BILL/{po['id']}"
            ])
            
            bill_data.append({
                'id': f"vendor_bill_{idx}",
                'company_idx': po['company_idx'],
                'payment_state': payment_state,
                'bill_date': bill_date
            })
    
    print(f"✓ Generated vendor bills: {filename}")
    return filename, bill_data


def generate_customer_payments(invoice_data):
    """Generate customer payments for paid/partial invoices"""
    filename = os.path.join(OUTPUT_DIR, '15_customer_payments.csv')
    
    # Filter invoices that need payments
    payable_invoices = [inv for inv in invoice_data if inv['payment_state'] in ['paid', 'partial']]
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'payment_type', 'partner_id/id', 'amount', 'date',
            'company_id/id', 'ref'
        ])
        
        payment_id = 1
        
        for inv in payable_invoices:
            # Payment date after invoice date
            inv_date_obj = datetime.strptime(inv['invoice_date'], '%Y-%m-%d')
            payment_days_after = random.randint(0, 30)
            payment_date = (inv_date_obj + timedelta(days=payment_days_after)).strftime('%Y-%m-%d')
            
            # Amount (dummy - will be calculated by Odoo)
            amount = round(random.uniform(500, 50000), 2)
            
            # Partial payments get 1-2 payment records
            num_payments = 2 if inv['payment_state'] == 'partial' and random.random() > 0.5 else 1
            
            for p in range(num_payments):
                partial_amount = amount / num_payments if num_payments > 1 else amount
                
                writer.writerow([
                    f"payment_cust_{payment_id}",
                    'inbound',
                    f"contact_{inv['customer_id']}",
                    round(partial_amount, 2),
                    payment_date,
                    f"company_{inv['company_idx']}",
                    f"Payment for {inv['id']}"
                ])
                
                payment_id += 1
    
    print(f"✓ Generated customer payments: {filename}")
    return filename


def generate_vendor_payments(bill_data):
    """Generate vendor payments for paid bills"""
    filename = os.path.join(OUTPUT_DIR, '16_vendor_payments.csv')
    
    # Filter bills that are paid
    paid_bills = [bill for bill in bill_data if bill['payment_state'] == 'paid']
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'payment_type', 'partner_id/id', 'amount', 'date',
            'company_id/id', 'ref'
        ])
        
        payment_id = 1
        
        for bill in paid_bills:
            # Payment date after bill date
            bill_date_obj = datetime.strptime(bill['bill_date'], '%Y-%m-%d')
            payment_days_after = random.randint(0, 45)
            payment_date = (bill_date_obj + timedelta(days=payment_days_after)).strftime('%Y-%m-%d')
            
            # Amount
            amount = round(random.uniform(500, 20000), 2)
            
            writer.writerow([
                f"payment_vend_{payment_id}",
                'outbound',
                f"contact_{bill['company_idx'] * 15 - 4}",  # Approximate supplier
                amount,
                payment_date,
                f"company_{bill['company_idx']}",
                f"Payment for {bill['id']}"
            ])
            
            payment_id += 1
    
    print(f"✓ Generated vendor payments: {filename}")
    return filename


def main():
    """Generate all enhanced CSV files"""
    print("\n" + "="*70)
    print("ENHANCED CSV DATA GENERATION - Business Realism Extensions")
    print("="*70 + "\n")
    
    # Detect configuration from base CSV files
    global DETECTED_CONFIG
    DETECTED_CONFIG = detect_config()
    
    print("Detected configuration:")
    print(f"  Companies: {DETECTED_CONFIG.get('num_companies', '?')}")
    print(f"  Contacts: {DETECTED_CONFIG.get('total_contacts', '?')} total ({DETECTED_CONFIG.get('contacts_per_company', '?')} per company)")
    print(f"  Employees: {DETECTED_CONFIG.get('employees_per_company', '?')} per company")
    print(f"  Sales orders: {DETECTED_CONFIG.get('sales_orders_per_company', '?')} per company")
    print()
    
    new_files = []
    modified_files = []
    
    # 1. Enhance contacts with segmentation
    contacts_file = enhance_contacts_with_segmentation()
    if contacts_file:
        modified_files.append(contacts_file)
    
    # 2. Generate enhanced CRM leads with WON/LOST
    crm_file, num_leads = generate_crm_leads_enhanced()
    new_files.append(crm_file)
    
    # 3. Generate enhanced invoices with payment states
    inv_file, invoice_data = generate_enhanced_invoices()
    new_files.append(inv_file)
    
    # 4. Generate credit notes
    cn_file = generate_credit_notes(invoice_data)
    new_files.append(cn_file)
    
    # 5. Generate purchase orders
    po_file, po_data = generate_purchase_orders()
    new_files.append(po_file)
    
    # 6. Generate vendor bills
    vb_file, bill_data = generate_vendor_bills(po_data)
    new_files.append(vb_file)
    
    # 7. Generate customer payments
    cp_file = generate_customer_payments(invoice_data)
    new_files.append(cp_file)
    
    # 8. Generate vendor payments
    vp_file = generate_vendor_payments(bill_data)
    new_files.append(vp_file)
    
    print("\n" + "="*70)
    print("GENERATION COMPLETE")
    print("="*70)
    print(f"\nNew files: {len(new_files)}")
    for f in new_files:
        print(f"  • {os.path.basename(f)}")
    
    print(f"\nModified files: {len(modified_files)}")
    for f in modified_files:
        print(f"  • {os.path.basename(f)}")
    
    # Validation
    print("\n" + "="*70)
    print("DATA VOLUME VALIDATION")
    print("="*70)
    
    checks = [
        (len(invoice_data), 80, 120, "Customer Invoices"),
        (len([i for i in invoice_data if i['payment_state'] == 'not_paid_overdue']), 20, None, "Overdue Invoices"),
        (len(po_data), 15, None, "Purchase Orders"),
    ]
    
    all_passed = True
    for actual, min_val, max_val, name in checks:
        status = "✓" if actual >= min_val else "✗"
        range_str = f"{min_val}-{max_val}" if max_val else f"≥{min_val}"
        print(f"  {status} {name}: {actual} (target: {range_str})")
        if actual < min_val:
            all_passed = False
    
    if not all_passed:
        print("\n❌ VALIDATION FAILED: Some thresholds not met")
        return 1
    
    print("\n✓ All validations passed!")
    print("\n" + "="*70 + "\n")
    
    return 0


if __name__ == "__main__":
    exit(main())
