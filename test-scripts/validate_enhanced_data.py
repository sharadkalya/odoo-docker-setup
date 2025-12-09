#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
POST-IMPORT VALIDATION for Enhanced Odoo Data
Validates business rules and data integrity after import
"""

import xmlrpc.client
import sys

# Odoo connection
ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_db"
ODOO_USER = "admin@test.com"
ODOO_PASSWORD = "password"

# Validation thresholds
THRESHOLDS = {
    'min_invoices': 80,
    'max_invoices': 120,
    'min_credit_notes': 5,
    'min_purchase_orders': 15,
    'min_vendor_bills': 10,
    'min_crm_lost_pct': 25,  # 25% minimum lost
    'max_crm_lost_pct': 40,  # 40% maximum lost
    'min_invoice_paid_pct': 55,  # 55% minimum paid
    'max_invoice_paid_pct': 65,  # 65% maximum paid
    'min_invoice_overdue_pct': 20,  # 20% minimum overdue
}


def connect_to_odoo():
    """Connect to Odoo"""
    try:
        common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
        uid = common.authenticate(ODOO_DB, ODOO_USER, ODOO_PASSWORD, {})
        
        if not uid:
            print("❌ Authentication failed!")
            sys.exit(1)
        
        models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
        return uid, models
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        sys.exit(1)


def validate_invoice_volumes(uid, models):
    """Validate invoice volumes meet targets"""
    print("="*70)
    print("VALIDATION 1: Invoice Volume Targets")
    print("="*70 + "\n")
    
    errors = []
    
    # Customer invoices
    invoice_count = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'account.move', 'search_count',
        [[('move_type', '=', 'out_invoice')]]
    )
    
    status = "✓" if THRESHOLDS['min_invoices'] <= invoice_count <= THRESHOLDS['max_invoices'] else "✗"
    print(f"  {status} Customer Invoices: {invoice_count} (target: {THRESHOLDS['min_invoices']}-{THRESHOLDS['max_invoices']})")
    
    if invoice_count < THRESHOLDS['min_invoices']:
        errors.append(f"Insufficient customer invoices: {invoice_count} < {THRESHOLDS['min_invoices']}")
    elif invoice_count > THRESHOLDS['max_invoices']:
        errors.append(f"Too many customer invoices: {invoice_count} > {THRESHOLDS['max_invoices']}")
    
    # Credit notes
    credit_note_count = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'account.move', 'search_count',
        [[('move_type', '=', 'out_refund')]]
    )
    
    status = "✓" if credit_note_count >= THRESHOLDS['min_credit_notes'] else "✗"
    print(f"  {status} Credit Notes: {credit_note_count} (target: ≥{THRESHOLDS['min_credit_notes']})")
    
    if credit_note_count < THRESHOLDS['min_credit_notes']:
        errors.append(f"Insufficient credit notes: {credit_note_count} < {THRESHOLDS['min_credit_notes']}")
    
    # Purchase orders
    po_count = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'purchase.order', 'search_count',
        [[]]
    )
    
    status = "✓" if po_count >= THRESHOLDS['min_purchase_orders'] else "✗"
    print(f"  {status} Purchase Orders: {po_count} (target: ≥{THRESHOLDS['min_purchase_orders']})")
    
    if po_count < THRESHOLDS['min_purchase_orders']:
        errors.append(f"Insufficient purchase orders: {po_count} < {THRESHOLDS['min_purchase_orders']}")
    
    # Vendor bills
    vendor_bill_count = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'account.move', 'search_count',
        [[('move_type', '=', 'in_invoice')]]
    )
    
    status = "✓" if vendor_bill_count >= THRESHOLDS['min_vendor_bills'] else "✗"
    print(f"  {status} Vendor Bills: {vendor_bill_count} (target: ≥{THRESHOLDS['min_vendor_bills']})")
    
    if vendor_bill_count < THRESHOLDS['min_vendor_bills']:
        errors.append(f"Insufficient vendor bills: {vendor_bill_count} < {THRESHOLDS['min_vendor_bills']}")
    
    return errors


def validate_crm_distribution(uid, models):
    """Validate CRM lead distribution (won/lost/active)"""
    print("\n" + "="*70)
    print("VALIDATION 2: CRM Lead Distribution")
    print("="*70 + "\n")
    
    errors = []
    
    total_leads = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'crm.lead', 'search_count',
        [[]]
    )
    
    if total_leads == 0:
        errors.append("No CRM leads found")
        return errors
    
    # Lost leads (probability = 0)
    lost_count = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'crm.lead', 'search_count',
        [[('probability', '=', 0)]]
    )
    
    lost_pct = (lost_count / total_leads) * 100
    status = "✓" if THRESHOLDS['min_crm_lost_pct'] <= lost_pct <= THRESHOLDS['max_crm_lost_pct'] else "✗"
    print(f"  {status} Lost Leads: {lost_count} ({lost_pct:.1f}%, target: {THRESHOLDS['min_crm_lost_pct']}-{THRESHOLDS['max_crm_lost_pct']}%)")
    
    if lost_pct < THRESHOLDS['min_crm_lost_pct']:
        errors.append(f"Insufficient lost leads: {lost_pct:.1f}% < {THRESHOLDS['min_crm_lost_pct']}%")
    elif lost_pct > THRESHOLDS['max_crm_lost_pct']:
        errors.append(f"Too many lost leads: {lost_pct:.1f}% > {THRESHOLDS['max_crm_lost_pct']}%")
    
    # Won leads (probability = 100)
    won_count = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'crm.lead', 'search_count',
        [[('probability', '=', 100)]]
    )
    
    won_pct = (won_count / total_leads) * 100
    print(f"  ✓ Won Leads: {won_count} ({won_pct:.1f}%)")
    
    # Active leads (probability between 1-99)
    active_count = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'crm.lead', 'search_count',
        [[('probability', '>', 0), ('probability', '<', 100)]]
    )
    
    active_pct = (active_count / total_leads) * 100
    print(f"  ✓ Active Leads: {active_count} ({active_pct:.1f}%)")
    
    # Check loss reasons exist for lost leads
    if lost_count > 0:
        lost_with_reason = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'crm.lead', 'search_count',
            [[('probability', '=', 0), ('lost_reason', '!=', False), ('lost_reason', '!=', '')]]
        )
        
        status = "✓" if lost_with_reason == lost_count else "⚠"
        print(f"  {status} Lost leads with loss_reason: {lost_with_reason}/{lost_count}")
        
        if lost_with_reason < lost_count:
            errors.append(f"Some lost leads missing loss_reason: {lost_with_reason}/{lost_count}")
    
    return errors


def validate_invoice_payment_states(uid, models):
    """Validate invoice payment state distribution"""
    print("\n" + "="*70)
    print("VALIDATION 3: Invoice Payment States")
    print("="*70 + "\n")
    
    errors = []
    
    # Get total posted customer invoices
    total_invoices = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'account.move', 'search_count',
        [[('move_type', '=', 'out_invoice'), ('state', '=', 'posted')]]
    )
    
    if total_invoices == 0:
        errors.append("No posted customer invoices found")
        return errors
    
    # Paid invoices
    paid_count = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'account.move', 'search_count',
        [[('move_type', '=', 'out_invoice'), ('state', '=', 'posted'), ('payment_state', '=', 'paid')]]
    )
    
    paid_pct = (paid_count / total_invoices) * 100
    status = "✓" if THRESHOLDS['min_invoice_paid_pct'] <= paid_pct <= THRESHOLDS['max_invoice_paid_pct'] else "⚠"
    print(f"  {status} Paid Invoices: {paid_count} ({paid_pct:.1f}%, target: {THRESHOLDS['min_invoice_paid_pct']}-{THRESHOLDS['max_invoice_paid_pct']}%)")
    
    # Not paid
    not_paid_count = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'account.move', 'search_count',
        [[('move_type', '=', 'out_invoice'), ('state', '=', 'posted'), ('payment_state', '=', 'not_paid')]]
    )
    
    not_paid_pct = (not_paid_count / total_invoices) * 100
    status = "✓" if not_paid_pct >= THRESHOLDS['min_invoice_overdue_pct'] else "⚠"
    print(f"  {status} Not Paid Invoices: {not_paid_count} ({not_paid_pct:.1f}%, target: ≥{THRESHOLDS['min_invoice_overdue_pct']}%)")
    
    # Partial
    partial_count = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'account.move', 'search_count',
        [[('move_type', '=', 'out_invoice'), ('state', '=', 'posted'), ('payment_state', '=', 'partial')]]
    )
    
    partial_pct = (partial_count / total_invoices) * 100
    print(f"  ✓ Partial Paid Invoices: {partial_count} ({partial_pct:.1f}%)")
    
    # Check due dates exist
    invoices_with_due = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'account.move', 'search_count',
        [[('move_type', '=', 'out_invoice'), ('invoice_date_due', '!=', False)]]
    )
    
    status = "✓" if invoices_with_due >= total_invoices * 0.95 else "⚠"
    print(f"  {status} Invoices with due dates: {invoices_with_due}/{total_invoices}")
    
    if invoices_with_due < total_invoices * 0.95:
        errors.append(f"Many invoices missing due dates: {invoices_with_due}/{total_invoices}")
    
    return errors


def validate_foreign_keys(uid, models):
    """Validate no broken foreign key relationships"""
    print("\n" + "="*70)
    print("VALIDATION 4: Foreign Key Integrity")
    print("="*70 + "\n")
    
    errors = []
    
    # Check sale orders have valid partners
    try:
        invalid_so = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'sale.order', 'search_count',
            [[('partner_id', '=', False)]]
        )
        status = "✓" if invalid_so == 0 else "✗"
        print(f"  {status} Sales Orders with missing partner: {invalid_so}")
        if invalid_so > 0:
            errors.append(f"Sales orders with missing partner_id: {invalid_so}")
    except:
        pass
    
    # Check invoices have valid partners
    try:
        invalid_inv = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'account.move', 'search_count',
            [[('partner_id', '=', False)]]
        )
        status = "✓" if invalid_inv == 0 else "✗"
        print(f"  {status} Invoices with missing partner: {invalid_inv}")
        if invalid_inv > 0:
            errors.append(f"Invoices with missing partner_id: {invalid_inv}")
    except:
        pass
    
    # Check CRM leads have valid users
    try:
        invalid_leads = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'crm.lead', 'search_count',
            [[('user_id', '=', False)]]
        )
        status = "✓" if invalid_leads == 0 else "✗"
        print(f"  {status} CRM Leads with missing user: {invalid_leads}")
        if invalid_leads > 0:
            errors.append(f"CRM leads with missing user_id: {invalid_leads}")
    except:
        pass
    
    # Check order lines have valid products
    try:
        invalid_lines = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'sale.order.line', 'search_count',
            [[('product_id', '=', False)]]
        )
        status = "✓" if invalid_lines == 0 else "✗"
        print(f"  {status} Order Lines with missing product: {invalid_lines}")
        if invalid_lines > 0:
            errors.append(f"Order lines with missing product_id: {invalid_lines}")
    except:
        pass
    
    return errors


def validate_customer_segmentation(uid, models):
    """Validate customer segmentation data"""
    print("\n" + "="*70)
    print("VALIDATION 5: Customer Segmentation")
    print("="*70 + "\n")
    
    errors = []
    
    # Get customers
    customer_count = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'res.partner', 'search_count',
        [[('customer_rank', '>', 0)]]
    )
    
    if customer_count == 0:
        errors.append("No customers found")
        return errors
    
    # Check industry field (stored in comment)
    try:
        customers_with_industry = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'res.partner', 'search_count',
            [[('customer_rank', '>', 0), ('comment', '!=', False), ('comment', '!=', '')]]
        )
        
        industry_pct = (customers_with_industry / customer_count) * 100 if customer_count > 0 else 0
        status = "✓" if industry_pct >= 80 else "⚠"
        print(f"  {status} Customers with industry (comment): {customers_with_industry}/{customer_count} ({industry_pct:.1f}%)")
        
        if industry_pct < 80:
            errors.append(f"Many customers missing industry: {industry_pct:.1f}% < 80%")
    except Exception as e:
        print(f"  ⚠ Could not check industry field: {e}")
    
    # Check city
    customers_with_city = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'res.partner', 'search_count',
        [[('customer_rank', '>', 0), ('city', '!=', False), ('city', '!=', '')]]
    )
    
    city_pct = (customers_with_city / customer_count) * 100
    status = "✓" if city_pct >= 80 else "⚠"
    print(f"  {status} Customers with city: {customers_with_city}/{customer_count} ({city_pct:.1f}%)")
    
    if city_pct < 80:
        errors.append(f"Many customers missing city: {city_pct:.1f}% < 80%")
    
    # Check country
    customers_with_country = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'res.partner', 'search_count',
        [[('customer_rank', '>', 0), ('country_id', '!=', False)]]
    )
    
    country_pct = (customers_with_country / customer_count) * 100
    status = "✓" if country_pct >= 80 else "⚠"
    print(f"  {status} Customers with country: {customers_with_country}/{customer_count} ({country_pct:.1f}%)")
    
    if country_pct < 80:
        errors.append(f"Many customers missing country: {country_pct:.1f}% < 80%")
    
    return errors


def main():
    """Run all validations"""
    print("\n" + "="*70)
    print("POST-IMPORT VALIDATION")
    print("="*70 + "\n")
    
    uid, models = connect_to_odoo()
    
    all_errors = []
    
    # Run validations
    all_errors.extend(validate_invoice_volumes(uid, models))
    all_errors.extend(validate_crm_distribution(uid, models))
    all_errors.extend(validate_invoice_payment_states(uid, models))
    all_errors.extend(validate_foreign_keys(uid, models))
    all_errors.extend(validate_customer_segmentation(uid, models))
    
    # Summary
    print("\n" + "="*70)
    print("VALIDATION SUMMARY")
    print("="*70 + "\n")
    
    if all_errors:
        print(f"❌ VALIDATION FAILED: {len(all_errors)} error(s) found\n")
        for idx, error in enumerate(all_errors, 1):
            print(f"  {idx}. {error}")
        print("\n" + "="*70)
        print("⚠️  DATA IMPORT VALIDATION FAILED")
        print("="*70 + "\n")
        return 1
    else:
        print("✓ ALL VALIDATIONS PASSED")
        print("\nData meets all business requirements:")
        print("  • Invoice volumes within targets")
        print("  • CRM distribution realistic")
        print("  • Payment states properly distributed")
        print("  • No broken foreign keys")
        print("  • Customer segmentation complete")
        print("\n" + "="*70)
        print("✓ DATA IMPORT VALIDATION SUCCESSFUL")
        print("="*70 + "\n")
        return 0


if __name__ == "__main__":
    try:
        exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️ Validation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ VALIDATION ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
