#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
CSV Data Generator for Odoo 17
Generates realistic business data and imports via CSV to avoid ORM issues.
"""

import csv
import random
import os
from datetime import datetime, timedelta
from decimal import Decimal

# Configuration
OUTPUT_DIR = "/tmp/odoo_csv_data"
os.makedirs(OUTPUT_DIR, exist_ok=True)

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


def generate_companies():
    """Generate companies CSV"""
    filename = os.path.join(OUTPUT_DIR, '01_companies.csv')
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'name', 'currency_id/id', 'country_id/id'])
        
        for idx, company in enumerate(COMPANIES, 1):
            external_id = f"company_{idx}"
            writer.writerow([
                external_id,
                company['name'],
                'base.USD',
                'base.us'
            ])
    
    print(f"✓ Generated companies: {filename}")
    return filename


def generate_taxes():
    """Generate tax records CSV"""
    filename = os.path.join(OUTPUT_DIR, '02_taxes.csv')
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'name', 'amount', 'type_tax_use', 'company_id/id', 'tax_group_id/.id'])
        
        for idx, company in enumerate(COMPANIES, 1):
            company_ref = f"company_{idx}"
            tax_rate = company['tax_rate'] * 100
            
            # Sales tax
            writer.writerow([
                f"tax_sales_{idx}",
                f"{company['code']} Sales Tax {tax_rate}%",
                tax_rate,
                'sale',
                company_ref,
                11  # US tax group
            ])
            
            # Purchase tax
            writer.writerow([
                f"tax_purchase_{idx}",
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
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'name'])
        
        for idx, category in enumerate(CATEGORIES, 1):
            writer.writerow([f"category_{idx}", category])
    
    print(f"✓ Generated categories: {filename}")
    return filename


def generate_products():
    """Generate products CSV"""
    filename = os.path.join(OUTPUT_DIR, '04_products.csv')
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'name', 'type', 'list_price', 'standard_price',
            'categ_id/id', 'taxes_id/id', 'supplier_taxes_id/id'
        ])
        
        product_id = 1
        for cat_idx, (category, products) in enumerate(PRODUCTS.items(), 1):
            for product_name, price in products:
                cost = round(price * 0.6, 2)  # 40% margin
                
                # Products for both companies
                for company_idx in [1, 2]:
                    writer.writerow([
                        f"product_{product_id}",
                        f"{product_name}",
                        'consu',  # consumable
                        price,
                        cost,
                        f"category_{cat_idx}",
                        f"tax_sales_{company_idx}",
                        f"tax_purchase_{company_idx}"
                    ])
                    product_id += 1
    
    print(f"✓ Generated products: {filename}")
    return filename


def generate_employees():
    """Generate employee users CSV"""
    filename = os.path.join(OUTPUT_DIR, '05_employees.csv')
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'name', 'login', 'password', 'company_id/id', 'company_ids/id',
            'groups_id/id'
        ])
        
        emp_id = 1
        for company_idx, company in enumerate(COMPANIES, 1):
            # 3 salespeople per company
            for i in range(3):
                first_name = random.choice(FIRST_NAMES)
                last_name = random.choice(LAST_NAMES)
                name = f"{first_name} {last_name}"
                login = f"{first_name.lower()}.{last_name.lower()}@{company['code'].lower()}.com"
                
                company_ref = f"company_{company_idx}"
                
                writer.writerow([
                    f"employee_{emp_id}",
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
    """Generate customer and supplier contacts CSV"""
    filename = os.path.join(OUTPUT_DIR, '06_contacts.csv')
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'id', 'name', 'email', 'phone', 'customer_rank', 'supplier_rank',
            'company_id/id'
        ])
        
        contact_id = 1
        
        for company_idx in [1, 2]:
            # 10 customers per company
            for i in range(10):
                company_name = random.choice(COMPANY_NAMES)
                email = f"contact{contact_id}@{company_name.lower().replace(' ', '')}.com"
                phone = f"+1-555-{random.randint(1000, 9999)}"
                
                writer.writerow([
                    f"contact_{contact_id}",
                    company_name,
                    email,
                    phone,
                    1,  # customer_rank
                    0,  # supplier_rank
                    f"company_{company_idx}"
                ])
                contact_id += 1
            
            # 5 suppliers per company
            for i in range(5):
                company_name = f"{random.choice(COMPANY_NAMES)} Supplies"
                email = f"supplier{contact_id}@{company_name.lower().replace(' ', '')}.com"
                phone = f"+1-555-{random.randint(1000, 9999)}"
                
                writer.writerow([
                    f"contact_{contact_id}",
                    company_name,
                    email,
                    phone,
                    0,  # customer_rank
                    1,  # supplier_rank
                    f"company_{company_idx}"
                ])
                contact_id += 1
    
    print(f"✓ Generated contacts: {filename}")
    return filename


def generate_crm_leads():
    """Generate CRM leads/opportunities CSV"""
    filename = os.path.join(OUTPUT_DIR, '06_crm_leads.csv')
    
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
        
        for company_idx in [1, 2]:
            # 20 leads/opportunities per company
            for i in range(20):
                # Random customer (from the 10 customers for this company)
                customer_offset = (company_idx - 1) * 15
                customer_id = customer_offset + random.randint(1, 10)
                
                # Random salesperson (3 per company)
                employee_offset = (company_idx - 1) * 3
                employee_id = employee_offset + random.randint(1, 3)
                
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
                    f"lead_{lead_id}",
                    opportunity_name,
                    lead_type,
                    f"contact_{customer_id}",
                    f"employee_{employee_id}",
                    f"company_{company_idx}",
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
        
        for company_idx in [1, 2]:
            # 15 orders per company
            for i in range(15):
                # Random customer (1-10 for this company)
                customer_offset = (company_idx - 1) * 15
                customer_id = customer_offset + random.randint(1, 10)
                
                # Random salesperson (3 per company)
                employee_offset = (company_idx - 1) * 3
                employee_id = employee_offset + random.randint(1, 3)
                
                # Random date in last 365 days (1 year)
                days_ago = random.randint(0, 365)
                order_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
                
                # Weighted random state
                state = random.choices(
                    [s[0] for s in states],
                    weights=[s[1] for s in states]
                )[0]
                
                writer.writerow([
                    f"order_{order_id}",
                    f"contact_{customer_id}",
                    f"employee_{employee_id}",
                    f"company_{company_idx}",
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
                    f"line_{line_id}",
                    f"order_{order_id}",
                    f"product_{product_id}",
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
                f'invoice_{invoice_id}',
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
                        f'invoice_line_{line_id}',
                        f'invoice_{invoice_id}',
                        f'product_{product_id}',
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
                f'payment_{payment_id}',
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


if __name__ == "__main__":
    main()
