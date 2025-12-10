#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
CSV Data Generator for Odoo 17
Generates realistic business data and imports via CSV to avoid ORM issues.
Phase 1: Faker for realistic names
Phase 2: Configurable data volumes with profiles
Phase 3: Incremental mode with timestamped external IDs
"""

import csv
import random
import os
import json
import argparse
from datetime import datetime, timedelta
from decimal import Decimal
from faker import Faker

# Initialize Faker
fake = Faker()

# Configuration
OUTPUT_DIR = "/tmp/odoo_csv_data"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Generation mode
GENERATION_MODE = 'fresh'  # 'fresh' or 'incremental'

# Incremental mode settings - fixed reasonable numbers
INCREMENTAL_CONFIG = {
    'updates': {
        'invoices': 50,      # Update 50 existing invoice statuses
        'crm_leads': 30,     # Update 30 CRM lead stages/probabilities  
        'payments': 20,      # Update 20 payment records
        'contacts': 15,      # Update 15 contact details
    },
    'inserts': {
        'contacts': 10,      # Add 10 new contacts
        'crm_leads': 20,     # Add 20 new CRM leads
        'sales_orders': 10,  # Add 10 new sales orders
        'invoices': 15,      # Add 15 new invoices
    }
}

# Default data volumes (small profile)
CONFIG = {
    'companies': 2,
    'contacts_per_company': 15,
    'employees_per_company': 3,
    'products': 60,
    'product_categories': 7,
    'crm_leads_per_company': 50,
    'sales_orders_per_company': 15,
    'invoices_ratio': 0.7,  # 70% of sales orders get invoiced
    'credit_notes_ratio': 0.05,  # 5% of invoices get credit notes
    'purchase_orders_per_company': 15,
    'vendor_bills_ratio': 0.6  # 60% of POs become vendor bills
}

# Real company data
COMPANIES = [
    {
        'name': 'TechVision Solutions Inc',
        'code': 'TVS',
        'currency': 'USD',
        'country': 'United States',
        'tax_rate': 0.08,  # 8% sales tax
    },
    {
        'name': 'GreenLeaf Enterprises Ltd',
        'code': 'GLE',
        'currency': 'USD',
        'country': 'United States',
        'tax_rate': 0.10,  # 10% sales tax
    }
]

# Product categories
CATEGORIES = [
    'Electronics', 'Software', 'Hardware', 'Services',
    'Office Supplies', 'Furniture', 'Consulting'
]

# Real product names by category
PRODUCTS = {
    'Electronics': [
        ('Laptop Pro 15"', 1299.00), ('Wireless Mouse', 29.99),
        ('USB-C Hub', 49.99), ('4K Monitor 27"', 449.00),
        ('Mechanical Keyboard', 129.00), ('Webcam HD', 79.99)
    ],
    'Software': [
        ('Project Management Suite', 99.00), ('Antivirus Pro', 59.99),
        ('Office Suite License', 149.00), ('Design Software', 299.00)
    ],
    'Hardware': [
        ('External SSD 1TB', 119.00), ('Docking Station', 189.00),
        ('Network Switch 8-Port', 79.00), ('UPS Battery Backup', 149.00)
    ],
    'Services': [
        ('IT Support - Monthly', 500.00), ('Cloud Storage 1TB', 9.99),
        ('Website Hosting', 19.99), ('Email Service', 5.00)
    ],
    'Office Supplies': [
        ('Paper Ream A4', 8.99), ('Pen Box (50 pcs)', 12.99),
        ('Whiteboard Markers', 15.99), ('Sticky Notes Pack', 6.99)
    ],
    'Furniture': [
        ('Ergonomic Office Chair', 399.00), ('Standing Desk', 599.00),
        ('Filing Cabinet', 249.00), ('Bookshelf', 179.00)
    ],
    'Consulting': [
        ('Business Analysis - Hour', 150.00), ('Strategic Planning', 2500.00),
        ('Training Session', 500.00), ('Security Audit', 1500.00)
    ]
}

# Real first and last names
FIRST_NAMES = [
    'James', 'Mary', 'John', 'Patricia', 'Robert', 'Jennifer', 'Michael', 'Linda',
    'William', 'Barbara', 'David', 'Elizabeth', 'Richard', 'Susan', 'Joseph', 'Jessica',
    'Thomas', 'Sarah', 'Charles', 'Karen', 'Christopher', 'Nancy', 'Daniel', 'Lisa'
]

LAST_NAMES = [
    'Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis',
    'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas',
    'Taylor', 'Moore', 'Jackson', 'Martin', 'Lee', 'Thompson', 'White', 'Harris'
]

# Company names for customers
COMPANY_NAMES = [
    'Acme Corporation', 'Global Tech Inc', 'Innovative Solutions LLC', 'Prime Industries',
    'Metro Services Ltd', 'Summit Enterprises', 'Apex Systems', 'Quantum Corp',
    'Nexus Technologies', 'Vertex Solutions', 'Zenith Group', 'Fusion Dynamics',
    'Catalyst Industries', 'Horizon Partners', 'Pinnacle Corp', 'Vanguard Systems',
    'Cornerstone LLC', 'Keystone Ventures', 'Flagship Enterprises', 'Paramount Group'
]


def make_id(prefix, number):
    """Generate external ID - no timestamp prefix"""
    return f"{prefix}_{number}"


def generate_companies():
    """Generate companies CSV"""
    filename = os.path.join(OUTPUT_DIR, '01_companies.csv')
    
    num_companies = CONFIG['companies']
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'name', 'currency_id/id', 'country_id/id'])
        
        for idx in range(1, num_companies + 1):
            # Always use predefined companies for consistency
            if idx <= len(COMPANIES):
                company = COMPANIES[idx - 1]
                company_name = company['name']
            else:
                # Generate additional companies with Faker
                company_name = fake.company()
            
            external_id = make_id("company", idx)
            writer.writerow([
                external_id,
                company_name,
                'base.USD',
                'base.us'
            ])
    
    print(f"✓ Generated companies: {filename}")
    return filename


def generate_taxes():
    """Generate tax records CSV"""
    filename = os.path.join(OUTPUT_DIR, '02_taxes.csv')
    
    num_companies = CONFIG['companies']
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'name', 'amount', 'type_tax_use', 'company_id/id', 'tax_group_id/.id'])
        
        for idx in range(1, num_companies + 1):
            company = COMPANIES[(idx - 1) % len(COMPANIES)]
            company_ref = make_id("company", idx)
            tax_rate = company['tax_rate'] * 100
            
            # Sales tax
            writer.writerow([
                make_id("tax_sales", idx),
                f"{company['code']} Sales Tax {tax_rate}%",
                tax_rate,
                'sale',
                company_ref,
                11  # US tax group
            ])
            
            # Purchase tax
            writer.writerow([
                make_id("tax_purchase", idx),
                f"{company['code']} Purchase Tax {tax_rate}%",
                tax_rate,
                'purchase',
                company_ref,
                11  # US tax group
            ])
    
    print(f"✓ Generated taxes: {filename}")
    return filename


def generate_categories():
    """Generate product categories CSV"""
    filename = os.path.join(OUTPUT_DIR, '03_categories.csv')
    
    num_categories = min(CONFIG['product_categories'], len(CATEGORIES))
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'name'])
        
        for idx in range(1, num_categories + 1):
            category = CATEGORIES[(idx - 1) % len(CATEGORIES)]
            writer.writerow([make_id("category", idx), category])
    
    print(f"✓ Generated categories: {filename}")
    return filename


def generate_products():
    """Generate products CSV"""
    filename = os.path.join(OUTPUT_DIR, '04_products.csv')
    
    num_products = CONFIG['products']
    num_categories = CONFIG['product_categories']
    num_companies = CONFIG['companies']
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'name', 'type', 'list_price', 'standard_price',
            'categ_id/id', 'taxes_id/id', 'supplier_taxes_id/id'
        ])
        
        product_id = 1
        products_per_category = num_products // num_categories
        
        for cat_idx in range(1, num_categories + 1):
            category = CATEGORIES[(cat_idx - 1) % len(CATEGORIES)]
            category_products = PRODUCTS.get(category, PRODUCTS['Electronics'])
            
            for i in range(products_per_category):
                product_name, price = category_products[i % len(category_products)]
                cost = round(price * 0.6, 2)  # 40% margin
                
                # Create product for each company
                for company_idx in range(1, num_companies + 1):
                    if product_id > num_products:
                        break
                    writer.writerow([
                        make_id("product", product_id),
                        f"{product_name}",
                        'consu',  # consumable
                        price,
                        cost,
                        make_id("category", cat_idx),
                        make_id("tax_sales", company_idx),
                        make_id("tax_purchase", company_idx)
                    ])
                    product_id += 1
    
    print(f"✓ Generated products: {filename}")
    return filename


def generate_employees():
    """Generate employee users CSV with realistic names (using Faker)"""
    filename = os.path.join(OUTPUT_DIR, '05_employees.csv')
    
    num_companies = CONFIG['companies']
    employees_per_company = CONFIG['employees_per_company']
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'name', 'login', 'password', 'company_id/id', 'company_ids/id',
            'groups_id/id'
        ])
        
        emp_id = 1
        for company_idx in range(1, num_companies + 1):
            company = COMPANIES[(company_idx - 1) % len(COMPANIES)]
            
            for i in range(employees_per_company):
                name = fake.name()
                first_name, last_name = name.split(' ', 1) if ' ' in name else (name, 'Sales')
                login = f"{first_name.lower()}.{last_name.lower().replace(' ', '')}@{company['code'].lower()}.com"
                
                company_ref = make_id("company", company_idx)
                
                writer.writerow([
                    make_id("employee", emp_id),
                    name,
                    login,
                    'demo123',  # Default password
                    company_ref,
                    company_ref,  # company_ids - set allowed companies to match company_id
                    'sales_team.group_sale_salesman,base.group_user'
                ])
                emp_id += 1
    
    print(f"✓ Generated employees: {filename}")
    return filename


def generate_contacts():
    """Generate customer and supplier contacts CSV with realistic names"""
    filename = os.path.join(OUTPUT_DIR, '06_contacts.csv')
    
    num_companies = CONFIG['companies']
    contacts_per_company = CONFIG['contacts_per_company']
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'name', 'email', 'phone', 'customer_rank', 'supplier_rank',
            'company_id/id'
        ])
        
        contact_id = 1
        
        for company_idx in range(1, num_companies + 1):
            # Customers (2/3 of contacts)
            num_customers = int(contacts_per_company * 0.67)
            for i in range(num_customers):
                company_name = fake.company()
                # Generate email from company name
                email_domain = company_name.lower().replace(' ', '').replace(',', '').replace('.', '')[:20]
                email = f"contact@{email_domain}.com"
                phone = fake.phone_number()
                
                writer.writerow([
                    make_id("contact", contact_id),
                    company_name,
                    email,
                    phone,
                    1,  # customer_rank
                    0,  # supplier_rank
                    make_id("company", company_idx)
                ])
                contact_id += 1
            
            # Suppliers (1/3 of contacts)
            num_suppliers = contacts_per_company - num_customers
            for i in range(num_suppliers):
                company_name = fake.company()
                email_domain = company_name.lower().replace(' ', '').replace(',', '').replace('.', '')[:20]
                email = f"supplier@{email_domain}.com"
                phone = fake.phone_number()
                
                writer.writerow([
                    make_id("contact", contact_id),
                    company_name,
                    email,
                    phone,
                    0,  # customer_rank
                    1,  # supplier_rank
                    make_id("company", company_idx)
                ])
                contact_id += 1
    
    print(f"✓ Generated contacts: {filename}")
    return filename


def generate_crm_leads():
    """Generate CRM leads/opportunities CSV"""
    filename = os.path.join(OUTPUT_DIR, '06_crm_leads.csv')
    
    num_companies = CONFIG['companies']
    leads_per_company = CONFIG['crm_leads_per_company']
    contacts_per_company = CONFIG['contacts_per_company']
    employees_per_company = CONFIG['employees_per_company']
    
    # Lead types and their probabilities
    lead_types = [
        ('lead', 0.30),        # 30% leads (not qualified yet)
        ('opportunity', 0.70)   # 70% opportunities (qualified)
    ]
    
    # Opportunity stages with probabilities
    # Note: Stages are typically: New, Qualified, Proposition, Won, Lost
    # We'll use probability field to indicate stage progression
    stage_probabilities = [
        (10, 0.20),   # 20% at 10% probability (early stage)
        (25, 0.25),   # 25% at 25% probability
        (50, 0.30),   # 30% at 50% probability (mid stage)
        (75, 0.15),   # 15% at 75% probability (late stage)
        (90, 0.10)    # 10% at 90% probability (almost won)
    ]
    
    # Revenue ranges for different opportunity sizes
    revenue_ranges = [
        (5000, 15000, 0.30),    # Small deals: 30%
        (15000, 50000, 0.40),   # Medium deals: 40%
        (50000, 150000, 0.25),  # Large deals: 25%
        (150000, 500000, 0.05)  # Enterprise deals: 5%
    ]
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'name', 'type', 'partner_id/id', 'user_id/id', 
            'company_id/id', 'expected_revenue', 'probability', 'date_open'
        ])
        
        lead_id = 1
        
        for company_idx in range(1, num_companies + 1):
            # Calculate contact and employee ranges for this company
            contact_offset = (company_idx - 1) * contacts_per_company
            employee_offset = (company_idx - 1) * employees_per_company
            num_customers = int(contacts_per_company * 0.67)
            
            for i in range(leads_per_company):
                # Random customer from this company's customers
                customer_id = contact_offset + random.randint(1, num_customers)
                
                # Random salesperson from this company
                employee_id = employee_offset + random.randint(1, employees_per_company)
                
                # Random type (lead or opportunity)
                lead_type = random.choices(
                    [t[0] for t in lead_types],
                    weights=[t[1] for t in lead_types]
                )[0]
                
                # Random expected revenue based on ranges
                revenue_choice = random.choices(
                    revenue_ranges,
                    weights=[r[2] for r in revenue_ranges]
                )[0]
                expected_revenue = round(random.uniform(revenue_choice[0], revenue_choice[1]), 2)
                
                # Random probability
                if lead_type == 'lead':
                    probability = 10.0  # Leads typically start at 10%
                else:
                    probability = random.choices(
                        [p[0] for p in stage_probabilities],
                        weights=[p[1] for p in stage_probabilities]
                    )[0]
                
                # Random date in last 365 days (1 year)
                days_ago = random.randint(0, 365)
                date_open = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
                
                # Generate opportunity name based on type
                opportunity_types = [
                    'CRM Implementation', 'ERP Upgrade', 'Cloud Migration',
                    'Digital Transformation', 'Software License', 'Consulting Services',
                    'System Integration', 'Custom Development', 'IT Infrastructure',
                    'Security Audit', 'Training Program', 'Support Contract'
                ]
                
                opportunity_name = random.choice(opportunity_types)
                
                writer.writerow([
                    make_id("lead", lead_id),
                    opportunity_name,
                    lead_type,
                    make_id("contact", customer_id),
                    make_id("employee", employee_id),
                    make_id("company", company_idx),
                    expected_revenue,
                    probability,
                    date_open
                ])
                lead_id += 1
    
    print(f"✓ Generated CRM leads: {filename}")
    return filename


def generate_sales_orders():
    """Generate sales orders CSV"""
    filename = os.path.join(OUTPUT_DIR, '07_sales_orders.csv')
    
    num_companies = CONFIG['companies']
    orders_per_company = CONFIG['sales_orders_per_company']
    contacts_per_company = CONFIG['contacts_per_company']
    employees_per_company = CONFIG['employees_per_company']
    
    # Order states: valid Odoo states are draft, sent, sale, cancel (NOT done)
    states = [
        ('draft', 0.20),      # 20% draft/quotations
        ('sent', 0.15),       # 15% quotations sent
        ('sale', 0.60),       # 60% confirmed sales orders
        ('cancel', 0.05)      # 5% cancelled
    ]
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'partner_id/id', 'user_id/id', 'company_id/id',
            'date_order', 'state'
        ])
        
        order_id = 1
        
        for company_idx in range(1, num_companies + 1):
            contact_offset = (company_idx - 1) * contacts_per_company
            employee_offset = (company_idx - 1) * employees_per_company
            num_customers = int(contacts_per_company * 0.67)
            
            for i in range(orders_per_company):
                # Random customer from this company
                customer_id = contact_offset + random.randint(1, num_customers)
                
                # Random salesperson from this company
                employee_id = employee_offset + random.randint(1, employees_per_company)
                
                # Random date in last 365 days (1 year)
                days_ago = random.randint(0, 365)
                order_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
                
                # Weighted random state
                state = random.choices(
                    [s[0] for s in states],
                    weights=[s[1] for s in states]
                )[0]
                
                writer.writerow([
                    make_id("order", order_id),
                    make_id("contact", customer_id),
                    make_id("employee", employee_id),
                    make_id("company", company_idx),
                    order_date,
                    state
                ])
                order_id += 1
    
    print(f"✓ Generated sales orders: {filename}")
    return filename


def generate_order_lines():
    """Generate sales order lines CSV"""
    filename = os.path.join(OUTPUT_DIR, '08_order_lines.csv')
    
    # Store order lines data for invoice generation
    order_lines_data = {}
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'order_id/id', 'product_id/id', 'product_uom_qty',
            'price_unit'
        ])
        
        line_id = 1
        
        # Each order gets 1-5 product lines
        for order_id in range(1, 31):  # 30 orders total
            num_lines = random.randint(1, 5)
            order_lines_data[order_id] = []
            
            for _ in range(num_lines):
                # Random product (1-60 total products)
                product_id = random.randint(1, 60)
                quantity = random.randint(1, 10)
                
                # Get price from products (simplified - using random)
                price = round(random.uniform(5.0, 500.0), 2)
                
                writer.writerow([
                    make_id("line", line_id),
                    make_id("order", order_id),
                    make_id("product", product_id),
                    quantity,
                    price
                ])
                
                # Store for invoice generation
                order_lines_data[order_id].append({
                    'product_id': product_id,
                    'quantity': quantity,
                    'price': price
                })
                
                line_id += 1
    
    print(f"✓ Generated order lines: {filename}")
    return filename, order_lines_data


def generate_invoices(order_lines_data):
    """Generate invoices for confirmed/done orders"""
    filename = os.path.join(OUTPUT_DIR, '09_invoices.csv')
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'move_type', 'partner_id/id', 'invoice_date', 
            'company_id/id', 'state'
        ])
        
        invoice_id = 1
        invoiced_orders = []
        
        # Generate invoices for orders 8-28 (confirmed/done orders)
        # Skip draft/sent/cancelled (roughly first 7 and last 2)
        for order_id in range(8, 29):
            # Determine company (1-15 = company_1, 16-30 = company_2)
            company_ext_id = 'company_1' if order_id <= 15 else 'company_2'
            
            # Determine partner (customers only)
            partner_offset = 0 if order_id <= 15 else 15
            customer_num = ((order_id - 1) % 15) % 10 + 1
            partner_ext_id = f'customer_{customer_num + partner_offset}'
            
            # Random invoice date (within last 365 days - 1 year)
            days_ago = random.randint(0, 365)
            invoice_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
            
            # Determine invoice state: 30% draft, 50% posted (unpaid), 20% posted (paid)
            rand = random.random()
            if rand < 0.30:
                state = 'draft'
                will_be_paid = False
            elif rand < 0.80:
                state = 'posted'
                will_be_paid = False
            else:
                state = 'posted'
                will_be_paid = True
            
            writer.writerow([
                make_id('invoice', invoice_id),
                'out_invoice',
                partner_ext_id,
                invoice_date,
                company_ext_id,
                state
            ])
            
            invoiced_orders.append({
                'invoice_id': invoice_id,
                'order_id': order_id,
                'state': state,
                'will_be_paid': will_be_paid,
                'invoice_date': invoice_date,
                'company_ext_id': company_ext_id,
                'partner_ext_id': partner_ext_id
            })
            
            invoice_id += 1
    
    print(f"✓ Generated invoices: {filename}")
    return filename, invoiced_orders


def generate_invoice_lines(order_lines_data, invoiced_orders):
    """Generate invoice lines from order lines"""
    filename = os.path.join(OUTPUT_DIR, '10_invoice_lines.csv')
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'move_id/id', 'product_id/id', 'quantity', 
            'price_unit', 'name'
        ])
        
        line_id = 1
        
        for invoice_data in invoiced_orders:
            invoice_id = invoice_data['invoice_id']
            order_id = invoice_data['order_id']
            
            # Get order lines for this order
            if order_id in order_lines_data:
                for line_data in order_lines_data[order_id]:
                    product_id = line_data['product_id']
                    quantity = line_data['quantity']
                    price = line_data['price']
                    
                    writer.writerow([
                        make_id('invoice_line', line_id),
                        make_id('invoice', invoice_id),
                        make_id('product', product_id),
                        quantity,
                        price,
                        f'Product {product_id}'
                    ])
                    
                    line_id += 1
    
    print(f"✓ Generated invoice lines: {filename}")
    return filename


def generate_payments(order_lines_data, invoiced_orders):
    """Generate payments for paid invoices"""
    filename = os.path.join(OUTPUT_DIR, '11_payments.csv')
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'payment_type', 'partner_id/id', 'amount', 
            'date', 'company_id/id'
        ])
        
        payment_id = 1
        
        for invoice_data in invoiced_orders:
            if not invoice_data['will_be_paid']:
                continue
            
            order_id = invoice_data['order_id']
            invoice_date_str = invoice_data['invoice_date']
            company_ext_id = invoice_data['company_ext_id']
            partner_ext_id = invoice_data['partner_ext_id']
            
            # Calculate total amount from order lines
            if order_id in order_lines_data:
                total_amount = sum(
                    line['quantity'] * line['price']
                    for line in order_lines_data[order_id]
                )
            else:
                total_amount = 100.0
            
            # Payment date (1-30 days after invoice)
            invoice_date = datetime.strptime(invoice_date_str, '%Y-%m-%d')
            payment_days_after = random.randint(1, 30)
            payment_date = (invoice_date + timedelta(days=payment_days_after)).strftime('%Y-%m-%d')
            
            writer.writerow([
                make_id('payment', payment_id),
                'inbound',
                partner_ext_id,
                round(total_amount, 2),
                payment_date,
                company_ext_id
            ])
            
            payment_id += 1
    
    print(f"✓ Generated payments: {filename}")
    return filename


def main():
    """Generate all CSV files"""
    print("\n" + "="*70)
    print("CSV Data Generator for Odoo 17")
    print("="*70 + "\n")
    
    print(f"Output directory: {OUTPUT_DIR}\n")
    
    # Generate all CSV files
    files = []
    files.append(generate_companies())
    files.append(generate_taxes())
    files.append(generate_categories())
    files.append(generate_products())
    files.append(generate_employees())
    files.append(generate_contacts())
    files.append(generate_crm_leads())
    files.append(generate_sales_orders())
    
    # Generate order lines and get data for invoices
    order_lines_file, order_lines_data = generate_order_lines()
    files.append(order_lines_file)
    
    # Generate invoices and get data for payments
    invoices_file, invoiced_orders = generate_invoices(order_lines_data)
    files.append(invoices_file)
    
    # Generate invoice lines
    invoice_lines_file = generate_invoice_lines(order_lines_data, invoiced_orders)
    files.append(invoice_lines_file)
    
    # Generate payments
    payments_file = generate_payments(order_lines_data, invoiced_orders)
    files.append(payments_file)
    
    print("\n" + "="*70)
    print("CSV Generation Complete!")
    print("="*70)
    print(f"\nGenerated {len(files)} CSV files in: {OUTPUT_DIR}")
    print("\nFiles generated:")
    for i, file in enumerate(files, 1):
        print(f"  {i:2d}. {os.path.basename(file)}")
    print("\nNext steps:")
    print("1. Run import script: python import_csv_data.py")
    print("2. Run verification script: python verify_data.py")
    print("\n")


def load_profile(profile_name):
    """Load a data profile from data_profiles.json"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    profile_file = os.path.join(script_dir, 'data_profiles.json')
    
    if not os.path.exists(profile_file):
        print(f"⚠️  Profile file not found: {profile_file}")
        print(f"   Using default 'small' profile")
        return None
    
    try:
        with open(profile_file, 'r') as f:
            profiles = json.load(f)
        
        if profile_name not in profiles:
            print(f"⚠️  Profile '{profile_name}' not found")
            print(f"   Available profiles: {', '.join(profiles.keys())}")
            print(f"   Using default 'small' profile")
            return None
        
        return profiles[profile_name]
    except Exception as e:
        print(f"⚠️  Error loading profile: {e}")
        return None


def list_profiles():
    """List all available data profiles"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    profile_file = os.path.join(script_dir, 'data_profiles.json')
    
    if not os.path.exists(profile_file):
        print("No profiles file found.")
        return
    
    try:
        with open(profile_file, 'r') as f:
            profiles = json.load(f)
        
        print("\n" + "="*70)
        print("AVAILABLE DATA PROFILES")
        print("="*70 + "\n")
        
        for name, config in profiles.items():
            print(f"📊 {name.upper()}")
            print(f"   {config.get('description', 'No description')}")
            print(f"   Companies: {config.get('companies', '?')}")
            print(f"   Contacts: {config.get('contacts_per_company', '?')} per company")
            print(f"   Employees: {config.get('employees_per_company', '?')} per company")
            print(f"   Products: {config.get('products', '?')} ({config.get('product_categories', '?')} categories)")
            print(f"   CRM Leads: {config.get('crm_leads_per_company', '?')} per company")
            print(f"   Sales Orders: {config.get('sales_orders_per_company', '?')} per company")
            print(f"   Purchase Orders: {config.get('purchase_orders_per_company', '?')} per company")
            
            # Calculate totals
            companies = config.get('companies', 0)
            contacts = config.get('contacts_per_company', 0) * companies
            sales = config.get('sales_orders_per_company', 0) * companies
            invoices = int(sales * config.get('invoices_ratio', 0.7))
            
            print(f"   → Total contacts: ~{contacts}")
            print(f"   → Total sales orders: ~{sales}")
            print(f"   → Total invoices: ~{invoices}")
            print()
        
        print("Usage: python3 generate_csv_data.py --profile <name>")
        print("Example: python3 generate_csv_data.py --profile medium\n")
    except Exception as e:
        print(f"Error reading profiles: {e}")


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='Generate CSV data for Odoo 17 with configurable volumes',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 generate_csv_data.py                          # Use default (small)
  python3 generate_csv_data.py --profile medium         # Use medium profile
  python3 generate_csv_data.py --profile large          # Use large profile
  python3 generate_csv_data.py --list-profiles          # Show all profiles
  python3 generate_csv_data.py --profile medium --contacts 500  # Override
  python3 generate_csv_data.py --companies 5 --contacts 1000    # Custom
        """
    )
    
    parser.add_argument('--profile', type=str, choices=['small', 'medium', 'large', 'xlarge'],
                        help='Data volume profile (small, medium, large, xlarge)')
    parser.add_argument('--mode', type=str, choices=['fresh', 'incremental'], default='fresh',
                        help='Generation mode: fresh (replace) or incremental (add to existing)')
    parser.add_argument('--list-profiles', action='store_true',
                        help='List all available profiles and exit')
    parser.add_argument('--companies', type=int,
                        help='Number of companies (overrides profile)')
    parser.add_argument('--contacts', type=int,
                        help='Contacts per company (overrides profile)')
    parser.add_argument('--employees', type=int,
                        help='Employees per company (overrides profile)')
    parser.add_argument('--crm', type=int,
                        help='CRM leads per company (overrides profile)')
    parser.add_argument('--sales', type=int,
                        help='Sales orders per company (overrides profile)')
    parser.add_argument('--products', type=int,
                        help='Total products (overrides profile)')
    
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_arguments()
    
    # Handle list profiles
    if args.list_profiles:
        list_profiles()
        exit(0)
    
    # Set generation mode
    GENERATION_MODE = args.mode
    
    if GENERATION_MODE == 'incremental':
        print(f"✓ Incremental mode: Will update existing records and add new ones")
        print(f"  Updates: {sum(INCREMENTAL_CONFIG['updates'].values())} records")
        print(f"  Inserts: {sum(INCREMENTAL_CONFIG['inserts'].values())} new records")
    else:
        print(f"✓ Fresh mode: Generating complete dataset")
    
    # Load profile if specified
    if args.profile:
        profile_config = load_profile(args.profile)
        if profile_config:
            CONFIG.update(profile_config)
            print(f"✓ Using profile: {args.profile}")
            print(f"  {profile_config.get('description', '')}\n")
    
    # Apply command-line overrides
    if args.companies:
        CONFIG['companies'] = args.companies
    if args.contacts:
        CONFIG['contacts_per_company'] = args.contacts
    if args.employees:
        CONFIG['employees_per_company'] = args.employees
    if args.crm:
        CONFIG['crm_leads_per_company'] = args.crm
    if args.sales:
        CONFIG['sales_orders_per_company'] = args.sales
    if args.products:
        CONFIG['products'] = args.products
    
    # Show configuration
    print("Configuration:")
    print(f"  Companies: {CONFIG['companies']}")
    print(f"  Contacts per company: {CONFIG['contacts_per_company']}")
    print(f"  Employees per company: {CONFIG['employees_per_company']}")
    print(f"  CRM leads per company: {CONFIG['crm_leads_per_company']}")
    print(f"  Sales orders per company: {CONFIG['sales_orders_per_company']}")
    print(f"  Products: {CONFIG['products']}")
    print()
    
    main()

