#!/usr/bin/env python3
"""
Check the status of bulk data generation
"""
import xmlrpc.client

# Connection details
url = 'http://localhost:8069'
db = 'odoo_db'
username = 'admin@test.com'
password = 'password'

# Authenticate
common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

if not uid:
    print("❌ Authentication failed!")
    exit(1)

models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

print("📊 Current Data Counts:")
print("=" * 60)

# Count records
partners = models.execute_kw(db, uid, password, 'res.partner', 'search_count', 
    [[('customer_rank', '>', 0)]])
suppliers = models.execute_kw(db, uid, password, 'res.partner', 'search_count', 
    [[('supplier_rank', '>', 0)]])
leads = models.execute_kw(db, uid, password, 'crm.lead', 'search_count', [[]])
sales = models.execute_kw(db, uid, password, 'sale.order', 'search_count', [[]])
purchases = models.execute_kw(db, uid, password, 'purchase.order', 'search_count', [[]])
invoices = models.execute_kw(db, uid, password, 'account.move', 'search_count', 
    [[('move_type', 'in', ['out_invoice', 'in_invoice'])]])

print(f"  Customers:       {partners:>6,}")
print(f"  Suppliers:       {suppliers:>6,}")
print(f"  CRM Leads:       {leads:>6,}")
print(f"  Sales Orders:    {sales:>6,}")
print(f"  Purchase Orders: {purchases:>6,}")
print(f"  Invoices:        {invoices:>6,}")
print("=" * 60)

# Expected for Small profile
expected = {
    'partners': 500,
    'leads': 300,
    'sales': 1000,
    'purchases': 500,
    'invoices': 800
}

print("\n📈 Small Profile Progress:")
print(f"  Partners:        {partners}/{expected['partners']} ({100*partners//expected['partners'] if partners <= expected['partners'] else 100}%)")
print(f"  Leads:           {leads}/{expected['leads']} ({100*leads//expected['leads'] if leads <= expected['leads'] else 100}%)")
print(f"  Sales Orders:    {sales}/{expected['sales']} ({100*sales//expected['sales'] if sales <= expected['sales'] else 100}%)")
print(f"  Purchase Orders: {purchases}/{expected['purchases']} ({100*purchases//expected['purchases'] if purchases <= expected['purchases'] else 100}%)")
print(f"  Invoices:        {invoices}/{expected['invoices']} ({100*invoices//expected['invoices'] if invoices <= expected['invoices'] else 100}%)")

if invoices < expected['invoices']:
    print(f"\n⚠️  Generation appears incomplete (stuck at {invoices}/{expected['invoices']} invoices)")
    print("   The process likely crashed during invoice generation.")
elif all([
    partners >= expected['partners'],
    leads >= expected['leads'],
    sales >= expected['sales'],
    purchases >= expected['purchases'],
    invoices >= expected['invoices']
]):
    print("\n✅ Generation complete!")
else:
    print("\n⏳ Generation in progress...")
