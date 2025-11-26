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
    
    # Update timestamps for successfully created records (0-180 days)
    if all_order_ids:
        utils.update_timestamps_sql(env, 'sale.order', all_order_ids, days_back=180)
        
        # Also update sale.order.line timestamps to match parent orders
        _logger.info("Updating sale.order.line timestamps...")
        SaleOrderLine = env['sale.order.line']
        line_ids = SaleOrderLine.search([('order_id', 'in', all_order_ids)]).ids
        if line_ids:
            utils.update_sale_order_line_timestamps_sql(env, line_ids, days_back=180)
        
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
    
    # Get or create sales teams for team_id
    Team = env['crm.team']
    teams = Team.search([])
    if not teams:
        teams = Team.create([
            {'name': 'Direct Sales'},
            {'name': 'Online Sales'},
            {'name': 'Wholesale'}
        ])
        env.cr.commit()
    
    # Create order lines with comprehensive fields
    line_count = random.randint(1, 5)
    order_lines = []
    for _ in range(line_count):
        product = random.choice(products)
        qty = random.uniform(1, 20)  # Can be decimal for some products
        
        # Apply random discount (0-30%)
        discount = random.choice([0, 0, 0, 5, 10, 15, 20, 25, 30])  # Most have no discount
        
        # Base price with some variation
        base_price = product.list_price
        price_variation = random.uniform(0.95, 1.05)  # ±5% price variation
        price_unit = base_price * price_variation
        
        order_lines.append((0, 0, {
            'product_id': product.id,
            'name': product.name or f'Product {product.id}',  # Product description
            'product_uom_qty': qty,
            'product_uom': product.uom_id.id,
            'price_unit': round(price_unit, 2),
            'discount': discount,
            'tax_id': [(6, 0, product.taxes_id.ids)] if product.taxes_id else False,
            'customer_lead': random.choice([0, 1, 3, 7, 14]),  # Delivery lead time in days
            'sequence': _ + 1,  # Line sequence
        }))
    
    # Random order validity days
    validity_days = random.choice([7, 15, 30, 60, 90])
    
    # Random payment term
    PaymentTerm = env['account.payment.term']
    payment_terms = PaymentTerm.search([], limit=5)
    
    # Random warehouse/location
    Warehouse = env['stock.warehouse']
    warehouses = Warehouse.search([])
    
    # Random fiscal position for tax mapping
    FiscalPosition = env['account.fiscal.position']
    fiscal_positions = FiscalPosition.search([])
    
    # Random pricelist
    Pricelist = env['product.pricelist']
    pricelists = Pricelist.search([])
    
    data = {
        'partner_id': partner.id,
        'partner_invoice_id': partner.id,
        'partner_shipping_id': partner.id,
        'order_line': order_lines,
        'user_id': random.choice(users).id if isinstance(users, list) or len(users) > 1 else users.id,
        'team_id': random.choice(teams).id if teams else False,
        'client_order_ref': f'PO-{random.randint(1000, 9999)}' if random.random() < 0.4 else False,  # 40% have customer PO
        'validity_date': False,  # Will be set by Odoo based on date_order + validity_days
        'payment_term_id': random.choice(payment_terms).id if payment_terms and random.random() < 0.6 else False,
        'fiscal_position_id': random.choice(fiscal_positions).id if fiscal_positions and random.random() < 0.2 else False,
        'pricelist_id': random.choice(pricelists).id if pricelists else False,
        'warehouse_id': random.choice(warehouses).id if warehouses else False,
        'note': f'Generated order for testing - Priority: {random.choice(["Normal", "High", "Urgent"])}' if random.random() < 0.3 else False,
    }
    
    return data


def _ensure_products(env):
    """Ensure products exist with comprehensive data"""
    Product = env['product.product']
    products = Product.search([('sale_ok', '=', True)], limit=100)
    
    if len(products) < 20:
        _logger.info("Creating comprehensive product catalog...")
        
        # Product categories
        Category = env['product.category']
        categories = Category.search([], limit=10)
        if not categories:
            categories = Category.create([
                {'name': 'Electronics'},
                {'name': 'Office Supplies'},
                {'name': 'Furniture'},
                {'name': 'Services'},
                {'name': 'Software'}
            ])
            env.cr.commit()
        
        # Get or create UOMs
        UOM = env['uom.uom']
        uom_unit = env.ref('uom.product_uom_unit', raise_if_not_found=False)
        uom_dozen = env.ref('uom.product_uom_dozen', raise_if_not_found=False)
        uom_hour = env.ref('uom.product_uom_hour', raise_if_not_found=False)
        uoms = [u for u in [uom_unit, uom_dozen, uom_hour] if u]
        if not uoms:
            uoms = [UOM.search([], limit=1)]
        
        # Get taxes
        Tax = env['account.tax']
        sale_taxes = Tax.search([('type_tax_use', '=', 'sale')], limit=3)
        
        product_types = ['consu', 'service', 'product']
        product_names = [
            'Laptop Computer', 'Office Chair', 'Standing Desk', 'Monitor 27"', 
            'Wireless Mouse', 'Mechanical Keyboard', 'Desk Lamp', 'Filing Cabinet',
            'Consulting Hours', 'Software License', 'Training Session', 'Support Package',
            'Printer Paper', 'USB Cable', 'Network Switch', 'Conference Phone',
            'Whiteboard', 'Projector', 'Meeting Table', 'Ergonomic Keyboard',
            'Webcam HD', 'Headset', 'Docking Station', 'External Drive',
            'Cloud Storage', 'Mobile Device', 'Tablet', 'Smart Display',
            'Cable Management', 'Power Strip', 'Monitor Arm', 'Laptop Stand',
            'Notebook Set', 'Pen Set', 'Calculator', 'Stapler',
            'Paper Shredder', 'Label Maker', 'Laminator', 'Scanner',
            'Coffee Maker', 'Water Cooler', 'Microwave', 'Mini Fridge',
            'Air Purifier', 'Fan', 'Heater', 'Desk Organizer',
            'Bookshelf', 'Storage Box', 'Plant Pot', 'Wall Clock'
        ]
        
        products_data = []
        for i, name in enumerate(product_names[:50]):  # Create 50 products
            product_type = random.choice(product_types)
            
            # Price ranges based on product type
            if 'Hours' in name or 'License' in name or 'Training' in name:
                price = random.uniform(50, 500)
            elif 'Computer' in name or 'Desk' in name or 'Chair' in name:
                price = random.uniform(200, 2000)
            else:
                price = random.uniform(10, 500)
            
            products_data.append({
                'name': name,
                'type': product_type,
                'list_price': round(price, 2),
                'standard_price': round(price * random.uniform(0.4, 0.7), 2),  # Cost price
                'sale_ok': True,
                'purchase_ok': True,
                'categ_id': random.choice(categories).id,
                'uom_id': random.choice(uoms).id,
                'uom_po_id': random.choice(uoms).id,
                'taxes_id': [(6, 0, [random.choice(sale_taxes).id])] if sale_taxes and random.random() < 0.8 else False,
                'description_sale': f'High quality {name.lower()} for your business needs.',
                'default_code': f'PROD-{i+1:04d}',  # Internal reference/SKU
                'barcode': f'{random.randint(1000000000000, 9999999999999)}' if random.random() < 0.5 else False,
                'weight': round(random.uniform(0.1, 50), 2) if product_type != 'service' else 0,
                'volume': round(random.uniform(0.01, 2), 3) if product_type != 'service' else 0,
            })
        
        products = Product.create(products_data)
        env.cr.commit()
        _logger.info(f"✓ Created {len(products)} products with comprehensive data")
    
    return products
