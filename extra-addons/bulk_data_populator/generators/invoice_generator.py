# -*- coding: utf-8 -*-
"""
Invoice Generator
"""

import random
import logging
from datetime import datetime
from . import utils

_logger = logging.getLogger(__name__)


def generate_invoices(env, count=100):
    """
    Generate invoices linked to sales/purchase orders
    
    Returns: (list of invoice IDs, error message if any)
    """
    if count <= 0:
        _logger.info("Skipping invoice generation (count=0)")
        return [], None
    
    _logger.info(f"Starting generation of {count:,} invoices...")
    
    start_time = datetime.now()
    AccountMove = env['account.move']
    SaleOrder = env['sale.order']
    PurchaseOrder = env['purchase.order']
    
    # Get confirmed orders
    sale_orders = SaleOrder.search([
        ('state', '=', 'sale'),
        ('invoice_status', '=', 'to invoice'),
    ], limit=500)
    purchase_orders = PurchaseOrder.search([('state', '=', 'purchase')], limit=500)
    
    if not sale_orders and not purchase_orders:
        return [], "No confirmed orders found - generate orders first"
    
    # 60% customer invoices, 40% vendor bills
    customer_count = int(count * 0.6)
    vendor_count = count - customer_count
    
    all_invoice_ids = []
    errors = []
    
    # Generate customer invoices
    if sale_orders:
        customer_ids, err = _generate_customer_invoices(
            env, sale_orders, customer_count, start_time
        )
        all_invoice_ids.extend(customer_ids)
        if err:
            errors.append(err)
    
    # Generate vendor bills
    if purchase_orders:
        vendor_ids, err = _generate_vendor_bills(
            env, purchase_orders, vendor_count, start_time
        )
        all_invoice_ids.extend(vendor_ids)
        if err:
            errors.append(err)
    
    # Update timestamps for successfully created invoices (0-180 days)
    if all_invoice_ids:
        utils.update_timestamps_sql(env, 'account.move', all_invoice_ids, days_back=180)
        
        # Auto-archive old draft invoices
        total_invoices = AccountMove.search_count([('move_type', 'in', ['out_invoice', 'in_invoice'])])
        if total_invoices > utils.MAX_ACTIVE_INVOICES:
            draft_invoices = AccountMove.search(
                [('move_type', 'in', ['out_invoice', 'in_invoice']), ('state', '=', 'draft')],
                order='create_date asc',
                limit=total_invoices - utils.MAX_ACTIVE_INVOICES
            )
            if draft_invoices:
                try:
                    for inv in draft_invoices:
                        try:
                            inv.button_cancel()
                        except:
                            pass
                    draft_invoices.write({'active': False})
                except:
                    pass
                env.cr.commit()
    
    error_msg = "; ".join(errors) if errors else None
    _logger.info(f"✓ Generated {len(all_invoice_ids):,} invoices" + (f" (errors: {error_msg})" if error_msg else ""))
    return all_invoice_ids, error_msg


def _generate_customer_invoices(env, sale_orders, count, start_time):
    """Generate customer invoices from sales orders"""
    _logger.info(f"Creating {count} customer invoices...")
    
    invoice_ids = []
    failed_count = 0
    batch_size = min(utils.INVOICE_BATCH_SIZE, count)
    
    for i in range(0, count, batch_size):
        batch_count = min(batch_size, count - i)
        progress = utils.get_progress_string(i, count, start_time)
        _logger.info(f"{progress} Creating customer invoices...")
        
        for j in range(batch_count):
            if not sale_orders:
                break
            
            order = random.choice(sale_orders)
            
            try:
                # Create invoice from order
                invoice = order._create_invoices()
                if invoice:
                    invoice_ids.extend(invoice.ids)
                    
                    # Post 80% of invoices so they get invoice numbers
                    if random.random() < 0.8:
                        try:
                            invoice.action_post()
                        except:
                            pass
            except Exception as e:
                failed_count += 1
                _logger.warning(f"Failed to create invoice from order {order.id}: {e}")
                continue
        
        env.cr.commit()
    
    error_msg = f"{failed_count} customer invoices failed" if failed_count > 0 else None
    return invoice_ids, error_msg


def _generate_vendor_bills(env, purchase_orders, count, start_time):
    """Generate vendor bills from purchase orders"""
    _logger.info(f"Creating {count} vendor bills...")
    
    invoice_ids = []
    failed_count = 0
    batch_size = min(utils.INVOICE_BATCH_SIZE, count)
    
    for i in range(0, count, batch_size):
        batch_count = min(batch_size, count - i)
        progress = utils.get_progress_string(i, count, start_time)
        _logger.info(f"{progress} Creating vendor bills...")
        
        for j in range(batch_count):
            if not purchase_orders:
                break
            
            order = random.choice(purchase_orders)
            
            try:
                # Create bill from purchase order
                invoice = order.action_create_invoice()
                if invoice:
                    invoice_ids.append(invoice.id)
                    
                    # Post 80% of invoices so they get invoice numbers
                    if random.random() < 0.8:
                        try:
                            invoice.action_post()
                        except:
                            pass
            except Exception as e:
                failed_count += 1
                _logger.warning(f"Failed to create bill from order {order.id}: {e}")
                continue
        
        env.cr.commit()
    
    error_msg = f"{failed_count} vendor bills failed" if failed_count > 0 else None
    return invoice_ids, error_msg
