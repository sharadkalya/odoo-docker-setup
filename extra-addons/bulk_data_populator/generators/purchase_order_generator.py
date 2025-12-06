# -*- coding: utf-8 -*-
"""
Purchase Order Generator
"""

import random
import logging
from datetime import datetime
from . import utils

_logger = logging.getLogger(__name__)


def generate_purchase_orders(env, count=100, company_ids=None):
    """
    Generate purchase orders with realistic data
    
    Args:
        company_ids: Optional list of company IDs to distribute orders across
    
    Returns: (list of order IDs, error message if any)
    """
    if count <= 0:
        _logger.info("Skipping purchase order generation (count=0)")
        return [], None
    
    # Get available companies for distribution
    if company_ids:
        _logger.info(f"Distributing purchase orders across {len(company_ids)} companies")
    else:
        # Fall back to default company if none provided
        company_ids = [env.company.id]
    
    _logger.info(f"Starting generation of {count:,} purchase orders...")
    
    start_time = datetime.now()
    PurchaseOrder = env['purchase.order']
    Partner = env['res.partner']
    Product = env['product.product']
    
    # Get suppliers
    suppliers = Partner.search([('supplier_rank', '>', 0)], limit=500)
    if not suppliers:
        return [], "No suppliers found - generate partners first"
    
    # Get products
    products = Product.search([('purchase_ok', '=', True)], limit=500)
    if not products:
        return [], "No products found - generate product templates first"
    
    all_order_ids = []
    failed_batches = 0
    batch_size = min(utils.PURCHASE_ORDER_BATCH_SIZE, count)
    
    for i in range(0, count, batch_size):
        batch_count = min(batch_size, count - i)
        progress = utils.get_progress_string(i, count, start_time)
        _logger.info(f"{progress} Creating purchase orders...")
        
        try:
            batch_orders = []
            for j in range(batch_count):
                # Randomly assign company from available companies
                company_id = random.choice(company_ids)
                
                order_data = _generate_po_data(env, suppliers, products, company_id)
                batch_orders.append(order_data)
            
            # Create batch
            orders = PurchaseOrder.create(batch_orders)
            all_order_ids.extend(orders.ids)
            
            # Confirm some orders
            for order in orders:
                if random.random() < 0.6:  # 60% confirmed
                    try:
                        order.button_confirm()
                    except:
                        pass
            
            env.cr.commit()
            
        except Exception as e:
            _logger.error(f"Batch {i//batch_size + 1} failed: {e}. Continuing with next batch...")
            failed_batches += 1
            try:
                env.cr.rollback()
            except:
                pass
    
    # Update timestamps for successfully created records (0-180 days)
    if all_order_ids:
        utils.update_timestamps_sql(env, 'purchase.order', all_order_ids, days_back=180)
        
        # Cancel old draft orders if exceeds limit
        total_orders = PurchaseOrder.search_count([])
        if total_orders > utils.MAX_ACTIVE_ORDERS:
            draft_orders = PurchaseOrder.search(
                [('state', '=', 'draft')],
                order='create_date asc',
                limit=total_orders - utils.MAX_ACTIVE_ORDERS
            )
            if draft_orders:
                try:
                    draft_orders.button_cancel()
                except:
                    pass
                env.cr.commit()
    
    error_msg = f"{failed_batches} batches failed" if failed_batches > 0 else None
    _logger.info(f"✓ Generated {len(all_order_ids):,} purchase orders ({failed_batches} batches failed)")
    return all_order_ids, error_msg


def _generate_po_data(env, suppliers, products, company_id=None):
    """Generate realistic purchase order data"""
    partner = random.choice(suppliers)
    
    # Create order lines
    line_count = random.randint(1, 5)
    order_lines = []
    for _ in range(line_count):
        product = random.choice(products)
        qty = random.randint(10, 100)
        order_lines.append((0, 0, {
            'product_id': product.id,
            'product_qty': qty,
            'price_unit': product.standard_price or product.list_price * 0.6,
        }))
    
    data = {
        'partner_id': partner.id,
        'order_line': order_lines,
        'user_id': env.ref('base.user_admin').id,
        'origin': f'REQ/{random.randint(1000, 9999)}',  # Add source document
    }
    
    # Add company_id if provided
    if company_id:
        data['company_id'] = company_id
    
    return data
