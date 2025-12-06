#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Data Verification Script
Verifies imported data and generates detailed report.
"""

import xmlrpc.client
from collections import defaultdict

# Odoo connection
URL = "http://localhost:8069"
DB = "odoo_db"
USERNAME = "admin@test.com"
PASSWORD = "password"


def connect():
    """Connect to Odoo"""
    print("\n" + "="*70)
    print("Connecting to Odoo...")
    print("="*70)
    
    common = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/common')
    uid = common.authenticate(DB, USERNAME, PASSWORD, {})
    
    if not uid:
        print("❌ Authentication failed!")
        return None, None
    
    print(f"✓ Connected (User ID: {uid})\n")
    
    models = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/object')
    return uid, models


def verify_companies(models, uid):
    """Verify companies"""
    print("="*70)
    print("COMPANIES")
    print("="*70)
    
    company_ids = models.execute_kw(
        DB, uid, PASSWORD,
        'res.company', 'search',
        [[]]
    )
    
    companies = models.execute_kw(
        DB, uid, PASSWORD,
        'res.company', 'read',
        [company_ids],
        {'fields': ['name', 'currency_id', 'country_id']}
    )
    
    print(f"\nTotal Companies: {len(companies)}")
    for company in companies:
        currency = company.get('currency_id', ['N/A'])[1] if company.get('currency_id') else 'N/A'
        country = company.get('country_id', ['N/A'])[1] if company.get('country_id') else 'N/A'
        print(f"  • {company['name']}")
        print(f"    Currency: {currency}, Country: {country}")
    
    return companies


def verify_taxes(models, uid, companies):
    """Verify taxes"""
    print("\n" + "="*70)
    print("TAXES")
    print("="*70)
    
    for company in companies:
        company_id = company['id']
        company_name = company['name']
        
        tax_ids = models.execute_kw(
            DB, uid, PASSWORD,
            'account.tax', 'search',
            [[['company_id', '=', company_id]]]
        )
        
        taxes = models.execute_kw(
            DB, uid, PASSWORD,
            'account.tax', 'read',
            [tax_ids],
            {'fields': ['name', 'amount', 'type_tax_use']}
        )
        
        print(f"\n{company_name}: {len(taxes)} taxes")
        for tax in taxes:
            print(f"  • {tax['name']}: {tax['amount']}% ({tax['type_tax_use']})")


def verify_products(models, uid):
    """Verify products"""
    print("\n" + "="*70)
    print("PRODUCTS")
    print("="*70)
    
    # Get categories
    cat_ids = models.execute_kw(
        DB, uid, PASSWORD,
        'product.category', 'search',
        [[]]
    )
    
    categories = models.execute_kw(
        DB, uid, PASSWORD,
        'product.category', 'read',
        [cat_ids],
        {'fields': ['name']}
    )
    
    print(f"\nProduct Categories: {len(categories)}")
    for cat in categories:
        # Count products in this category
        product_count = models.execute_kw(
            DB, uid, PASSWORD,
            'product.template', 'search_count',
            [[['categ_id', '=', cat['id']]]]
        )
        print(f"  • {cat['name']}: {product_count} products")
    
    # Total products
    total_products = models.execute_kw(
        DB, uid, PASSWORD,
        'product.template', 'search_count',
        [[]]
    )
    print(f"\nTotal Products: {total_products}")


def verify_employees(models, uid, companies):
    """Verify employees"""
    print("\n" + "="*70)
    print("EMPLOYEES")
    print("="*70)
    
    for company in companies:
        company_id = company['id']
        company_name = company['name']
        
        user_ids = models.execute_kw(
            DB, uid, PASSWORD,
            'res.users', 'search',
            [[['company_id', '=', company_id], ['share', '=', False]]]
        )
        
        users = models.execute_kw(
            DB, uid, PASSWORD,
            'res.users', 'read',
            [user_ids],
            {'fields': ['name', 'login', 'active']}
        )
        
        print(f"\n{company_name}: {len(users)} employees")
        for user in users:
            status = "✓ Active" if user['active'] else "✗ Inactive"
            print(f"  • {user['name']} ({user['login']}) - {status}")


def verify_contacts(models, uid, companies):
    """Verify contacts"""
    print("\n" + "="*70)
    print("CONTACTS")
    print("="*70)
    
    for company in companies:
        company_id = company['id']
        company_name = company['name']
        
        # Customers
        customer_count = models.execute_kw(
            DB, uid, PASSWORD,
            'res.partner', 'search_count',
            [[['company_id', '=', company_id], ['customer_rank', '>', 0]]]
        )
        
        # Suppliers
        supplier_count = models.execute_kw(
            DB, uid, PASSWORD,
            'res.partner', 'search_count',
            [[['company_id', '=', company_id], ['supplier_rank', '>', 0]]]
        )
        
        print(f"\n{company_name}:")
        print(f"  • Customers: {customer_count}")
        print(f"  • Suppliers: {supplier_count}")


def verify_sales_orders(models, uid, companies):
    """Verify sales orders"""
    print("\n" + "="*70)
    print("SALES ORDERS")
    print("="*70)
    
    for company in companies:
        company_id = company['id']
        company_name = company['name']
        
        # Get all orders for this company
        order_ids = models.execute_kw(
            DB, uid, PASSWORD,
            'sale.order', 'search',
            [[['company_id', '=', company_id]]]
        )
        
        orders = models.execute_kw(
            DB, uid, PASSWORD,
            'sale.order', 'read',
            [order_ids],
            {'fields': ['name', 'partner_id', 'user_id', 'amount_total', 'state', 'date_order']}
        )
        
        # Count by state
        states = defaultdict(int)
        total_amount = 0
        salespeople = defaultdict(int)
        
        for order in orders:
            states[order['state']] += 1
            total_amount += order.get('amount_total', 0)
            user_name = order['user_id'][1] if order.get('user_id') else 'N/A'
            salespeople[user_name] += 1
        
        print(f"\n{company_name}: {len(orders)} orders")
        print(f"  Total Amount: ${total_amount:,.2f}")
        
        print(f"\n  By State:")
        for state, count in sorted(states.items()):
            percentage = (count / len(orders) * 100) if orders else 0
            print(f"    • {state}: {count} ({percentage:.1f}%)")
        
        print(f"\n  By Salesperson:")
        for person, count in sorted(salespeople.items(), key=lambda x: x[1], reverse=True):
            print(f"    • {person}: {count} orders")
        
        # Show sample orders
        print(f"\n  Recent Orders (sample):")
        for order in sorted(orders, key=lambda x: x['date_order'], reverse=True)[:5]:
            customer = order['partner_id'][1] if order.get('partner_id') else 'N/A'
            user_name = order['user_id'][1] if order.get('user_id') else 'N/A'
            print(f"    • {order['name']}: {customer}, ${order.get('amount_total', 0):.2f}, {order['state']}")


def verify_order_lines(models, uid):
    """Verify order lines"""
    print("\n" + "="*70)
    print("ORDER LINES")
    print("="*70)
    
    line_count = models.execute_kw(
        DB, uid, PASSWORD,
        'sale.order.line', 'search_count',
        [[]]
    )
    
    print(f"\nTotal Order Lines: {line_count}")
    
    # Get sample lines
    line_ids = models.execute_kw(
        DB, uid, PASSWORD,
        'sale.order.line', 'search',
        [[]],
        {'limit': 5}
    )
    
    lines = models.execute_kw(
        DB, uid, PASSWORD,
        'sale.order.line', 'read',
        [line_ids],
        {'fields': ['order_id', 'product_id', 'product_uom_qty', 'price_unit', 'price_subtotal']}
    )
    
    print("\nSample Lines:")
    for line in lines:
        order = line['order_id'][1] if line.get('order_id') else 'N/A'
        product = line['product_id'][1] if line.get('product_id') else 'N/A'
        qty = line.get('product_uom_qty', 0)
        price = line.get('price_unit', 0)
        subtotal = line.get('price_subtotal', 0)
        print(f"  • {order}: {product} x {qty} @ ${price:.2f} = ${subtotal:.2f}")


def verify_invoices(models, uid, companies):
    """Verify invoices"""
    print("\n" + "="*70)
    print("INVOICES")
    print("="*70)
    
    for company in companies:
        company_id = company['id']
        company_name = company['name']
        
        # Get all invoices for this company
        invoice_ids = models.execute_kw(
            DB, uid, PASSWORD,
            'account.move', 'search',
            [[['company_id', '=', company_id], ['move_type', '=', 'out_invoice']]]
        )
        
        invoices = models.execute_kw(
            DB, uid, PASSWORD,
            'account.move', 'read',
            [invoice_ids],
            {'fields': ['name', 'partner_id', 'invoice_date', 'amount_total', 'state', 'payment_state']}
        )
        
        # Count by state
        states = defaultdict(int)
        payment_states = defaultdict(int)
        total_amount = 0
        
        for invoice in invoices:
            states[invoice['state']] += 1
            payment_states[invoice.get('payment_state', 'not_paid')] += 1
            total_amount += invoice.get('amount_total', 0)
        
        print(f"\n{company_name}: {len(invoices)} invoices")
        print(f"  Total Amount: ${total_amount:,.2f}")
        
        print(f"\n  By State:")
        for state, count in sorted(states.items()):
            percentage = (count / len(invoices) * 100) if invoices else 0
            print(f"    • {state}: {count} ({percentage:.1f}%)")
        
        print(f"\n  By Payment State:")
        for state, count in sorted(payment_states.items()):
            percentage = (count / len(invoices) * 100) if invoices else 0
            print(f"    • {state}: {count} ({percentage:.1f}%)")
        
        # Show sample invoices
        print(f"\n  Recent Invoices (sample):")
        for invoice in sorted(invoices, key=lambda x: x.get('invoice_date', ''), reverse=True)[:5]:
            customer = invoice['partner_id'][1] if invoice.get('partner_id') else 'N/A'
            date = invoice.get('invoice_date', 'N/A')
            print(f"    • {invoice['name']}: {customer}, ${invoice.get('amount_total', 0):.2f}, {invoice['state']}, {invoice.get('payment_state', 'N/A')}")


def verify_payments(models, uid, companies):
    """Verify payments"""
    print("\n" + "="*70)
    print("PAYMENTS")
    print("="*70)
    
    for company in companies:
        company_id = company['id']
        company_name = company['name']
        
        # Get all payments for this company
        payment_ids = models.execute_kw(
            DB, uid, PASSWORD,
            'account.payment', 'search',
            [[['company_id', '=', company_id], ['payment_type', '=', 'inbound']]]
        )
        
        payments = models.execute_kw(
            DB, uid, PASSWORD,
            'account.payment', 'read',
            [payment_ids],
            {'fields': ['name', 'partner_id', 'amount', 'date', 'state']}
        )
        
        total_amount = sum(p.get('amount', 0) for p in payments)
        
        print(f"\n{company_name}: {len(payments)} payments")
        print(f"  Total Amount: ${total_amount:,.2f}")
        
        # Show sample payments
        if payments:
            print(f"\n  Recent Payments (sample):")
            for payment in sorted(payments, key=lambda x: x.get('date', ''), reverse=True)[:5]:
                customer = payment['partner_id'][1] if payment.get('partner_id') else 'N/A'
                date = payment.get('date', 'N/A')
                print(f"    • {payment['name']}: {customer}, ${payment.get('amount', 0):.2f}, {date}, {payment.get('state', 'N/A')}")


def generate_summary(models, uid):
    """Generate overall summary"""
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70 + "\n")
    
    summaries = [
        ('Companies', 'res.company'),
        ('Taxes', 'account.tax'),
        ('Product Categories', 'product.category'),
        ('Products', 'product.template'),
        ('Employees', 'res.users', [['share', '=', False]]),
        ('Customers', 'res.partner', [['customer_rank', '>', 0]]),
        ('Suppliers', 'res.partner', [['supplier_rank', '>', 0]]),
        ('Sales Orders', 'sale.order'),
        ('Order Lines', 'sale.order.line'),
        ('Invoices', 'account.move', [['move_type', '=', 'out_invoice']]),
        ('Invoice Lines', 'account.move.line', [['parent_state', '!=', False]]),
        ('Payments', 'account.payment'),
    ]
    
    for item in summaries:
        description = item[0]
        model = item[1]
        domain = item[2] if len(item) > 2 else [[]]
        
        count = models.execute_kw(
            DB, uid, PASSWORD,
            model, 'search_count',
            [domain]
        )
        print(f"  ✓ {description}: {count}")


def main():
    """Main verification workflow"""
    print("\n" + "="*70)
    print("DATA VERIFICATION REPORT")
    print("="*70)
    
    # Connect
    uid, models = connect()
    if not uid:
        return
    
    # Run verifications
    companies = verify_companies(models, uid)
    verify_taxes(models, uid, companies)
    verify_products(models, uid)
    verify_employees(models, uid, companies)
    verify_contacts(models, uid, companies)
    verify_sales_orders(models, uid, companies)
    verify_order_lines(models, uid)
    verify_invoices(models, uid, companies)
    verify_payments(models, uid, companies)
    
    # Summary
    generate_summary(models, uid)
    
    print("\n" + "="*70)
    print("Verification Complete!")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
