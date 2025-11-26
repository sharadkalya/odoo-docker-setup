"""Generate payment records for invoices"""
import logging
import random
from datetime import datetime, timedelta
from . import utils

_logger = logging.getLogger(__name__)


def generate_payments(env, count=None, payment_ratio=0.6):
    """
    Generate payment records for posted invoices
    
    Args:
        env: Odoo environment
        count: Number of payments to create (if None, pays payment_ratio of posted invoices)
        payment_ratio: Ratio of posted invoices to pay (default 0.6 = 60%)
        
    Returns:
        tuple: (list of payment IDs, error message or None)
    """
    _logger.info(f"Generating payments for invoices...")
    
    AccountMove = env['account.move']
    AccountPayment = env['account.payment']
    
    # Get posted unpaid invoices
    unpaid_invoices = AccountMove.search([
        ('state', '=', 'posted'),
        ('payment_state', 'in', ['not_paid', 'partial']),
        ('move_type', 'in', ['out_invoice', 'in_invoice'])
    ])
    
    if not unpaid_invoices:
        _logger.info("No unpaid invoices found to generate payments for")
        return [], None
    
    _logger.info(f"Found {len(unpaid_invoices)} unpaid invoices")
    
    # Determine how many to pay
    if count is None:
        count = int(len(unpaid_invoices) * payment_ratio)
    
    count = min(count, len(unpaid_invoices))
    _logger.info(f"Will create payments for {count} invoices ({int(payment_ratio*100)}% of unpaid)")
    
    # Randomly select invoices to pay
    invoices_to_pay = random.sample(list(unpaid_invoices), count)
    
    payment_ids = []
    failed_count = 0
    batch_size = utils.INVOICE_BATCH_SIZE
    
    start_time = datetime.now()
    
    for i in range(0, len(invoices_to_pay), batch_size):
        batch = invoices_to_pay[i:i+batch_size]
        progress = utils.get_progress_string(i, len(invoices_to_pay), start_time)
        _logger.info(f"{progress} Creating payments...")
        
        for invoice in batch:
            try:
                # Determine payment type based on invoice type
                if invoice.move_type == 'out_invoice':
                    payment_type = 'inbound'  # Customer payment
                    partner_type = 'customer'
                elif invoice.move_type == 'in_invoice':
                    payment_type = 'outbound'  # Vendor payment
                    partner_type = 'supplier'
                else:
                    continue
                
                # Get appropriate journal (bank/cash)
                journal = env['account.journal'].search([
                    ('type', 'in', ['bank', 'cash']),
                    ('company_id', '=', invoice.company_id.id)
                ], limit=1)
                
                if not journal:
                    _logger.warning(f"No bank/cash journal found for company {invoice.company_id.name}")
                    failed_count += 1
                    continue
                
                # Random payment date (between invoice date and today)
                if invoice.invoice_date:
                    days_after = random.randint(1, 30)
                    payment_date = invoice.invoice_date + timedelta(days=days_after)
                    if payment_date > datetime.now().date():
                        payment_date = datetime.now().date()
                else:
                    payment_date = datetime.now().date()
                
                # Create payment
                payment_vals = {
                    'payment_type': payment_type,
                    'partner_type': partner_type,
                    'partner_id': invoice.partner_id.id,
                    'amount': invoice.amount_residual,
                    'date': payment_date,
                    'journal_id': journal.id,
                    'currency_id': invoice.currency_id.id,
                    'ref': invoice.name or invoice.ref or '',
                }
                
                payment = AccountPayment.create(payment_vals)
                payment.action_post()
                
                # Reconcile payment with invoice
                invoice_line = invoice.line_ids.filtered(
                    lambda l: l.account_id.account_type in ['asset_receivable', 'liability_payable']
                )
                payment_line = payment.line_ids.filtered(
                    lambda l: l.account_id.account_type in ['asset_receivable', 'liability_payable']
                )
                
                if invoice_line and payment_line:
                    (invoice_line + payment_line).reconcile()
                
                payment_ids.append(payment.id)
                
            except Exception as e:
                failed_count += 1
                _logger.warning(f"Failed to create payment for invoice {invoice.id}: {e}")
                continue
        
        env.cr.commit()
    
    _logger.info(f"✓ Created {len(payment_ids)} payments for invoices")
    
    error_msg = f"{failed_count} payments failed" if failed_count > 0 else None
    return payment_ids, error_msg
