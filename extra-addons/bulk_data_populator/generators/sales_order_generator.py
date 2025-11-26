# -*- coding: utf-8 -*-
"""
Sales Order Generator
"""

import random
import logging
from datetime import datetime
from . import utils

_logger = logging.getLogger(__name__)


def generate_sales_orders(env, count=100):
    """
    Generate sales orders with realistic data
    
    Returns: (list of order IDs, error message if any)
    """
    _logger.info(f"Starting generation of {count:,} sales orders...")
    
    start_time = datetime.now()
    SaleOrder = env['sale.order']
    Partner = env['res.partner']
    
    # Get customers
    customers = Partner.search([('customer_rank', '>', 0)], limit=1000)
    if not customers:
        return [], "No customers found - generate partners first"
    
    # Ensure product catalog
    products = _ensure_products(env)
    if not products:
        return [], "Failed to create products"
    
    all_order_ids = []
    failed_batches = 0
    batch_size = min(utils.SALE_ORDER_BATCH_SIZE, count)
    
    for i in range(0, count, batch_size):
        batch_count = min(batch_size, count - i)
        progress = utils.get_progress_string(i, count, start_time)
        _logger.info(f"{progress} Creating sales orders...")
        
        try:
            batch_orders = []
            for j in range(batch_count):
                order_data = _generate_order_data(env, customers, products)
                batch_orders.append(order_data)
            
            # Create batch
            orders = SaleOrder.create(batch_orders)
            all_order_ids.extend(orders.ids)
            
            # Confirm some orders
            for order in orders:
                if random.random() < 0.7:  # 70% confirmed
                    try:
                        order.action_confirm()
                    except:
                        pass  # Skip if confirmation fails
            
            env.cr.commit()
            
        except Exception as e:
            _logger.error(f"Batch {i//batch_size + 1} failed: {e}. Continuing with next batch...")
            failed_batches += 1
            try:
                env.cr.rollback()
            except:
                pass
    
    # Update timestamps for successfully created records
    if all_order_ids:
        utils.update_timestamps_sql(env, 'sale.order', all_order_ids)
        
        # Cancel old draft orders if exceeds limit
        total_orders = SaleOrder.search_count([])
        if total_orders > utils.MAX_ACTIVE_ORDERS:
            draft_orders = SaleOrder.search(
                [('state', '=', 'draft')],
                order='create_date asc',
                limit=total_orders - utils.MAX_ACTIVE_ORDERS
            )
            if draft_orders:
                try:
                    draft_orders.action_cancel()
                except:
                    pass
                env.cr.commit()
    
    error_msg = f"{failed_batches} batches failed" if failed_batches > 0 else None
    _logger.info(f"✓ Generated {len(all_order_ids):,} sales orders ({failed_batches} batches failed)")
    return all_order_ids, error_msg


def _generate_order_data(env, customers, products):
    """Generate realistic sales order data"""
    partner = random.choice(customers)
    
    # Get available users for sales assignment
    User = env['res.users']
    users = User.search([('share', '=', False), ('active', '=', True)])
    if not users:
        users = env.ref('base.user_admin')
    
    # Create order lines
    line_count = random.randint(1, 5)
    order_lines = []
    for _ in range(line_count):
        product = random.choice(products)
        qty = random.randint(1, 10)
        order_lines.append((0, 0, {
            'product_id': product.id,
            'product_uom_qty': qty,
            'price_unit': product.list_price,
        }))
    
    data = {
        'partner_id': partner.id,
        'order_line': order_lines,
        'user_id': random.choice(users).id if isinstance(users, list) or len(users) > 1 else users.id,
    }
    
    return data


def _ensure_products(env):
    """Ensure products exist"""
    Product = env['product.product']
    products = Product.search([('sale_ok', '=', True)], limit=50)
    
    if len(products) < 10:
        _logger.info("Creating basic products...")
        products = Product.create([
            {
                'name': f'Product {i}',
                'type': 'consu',
                'list_price': random.uniform(10, 1000),
                'sale_ok': True,
            }
            for i in range(1, 21)
        ])
        env.cr.commit()
    
    return products
