# -*- coding: utf-8 -*-
"""
Sales Order Generator
"""

import random
import logging
from datetime import datetime
from . import utils

_logger = logging.getLogger(__name__)


def generate_sales_orders(env, count=100, company_ids=None):
    """
    Generate sales orders with realistic data
    
    Args:
        company_ids: Optional list of company IDs to distribute orders across
    
    Returns: (list of order IDs, error message if any)
    """
    if count <= 0:
        _logger.info("Skipping sales order generation (count=0)")
        return [], None
    
    Company = env['res.company']
    Tax = env['account.tax']
    
    # Determine which companies to use for sales orders
    if company_ids:
        target_companies = Company.browse(company_ids)
    else:
        # Use all companies that have sales taxes
        all_companies = Company.search([])
        target_companies = all_companies.filtered(
            lambda c: Tax.search_count([('company_id', '=', c.id), ('type_tax_use', '=', 'sale')]) > 0
        )
    
    if not target_companies:
        # Fallback to base company
        _logger.warning("No companies with taxes found, falling back to base company")
        target_companies = Company.browse(1)
    
    company_ids = target_companies.ids
    _logger.info(f"Will distribute sales orders across {len(company_ids)} companies: {', '.join(target_companies.mapped('name'))}")
    
    # Get all active sales users - they can be from any company
    User = env['res.users']
    active_users = User.search([
        ('share', '=', False),
        ('active', '=', True),
        ('id', '!=', 1)  # Exclude Administrator  
    ])
    
    if not active_users:
        _logger.warning("No active sales users found, falling back to all users")
        active_users = User.search([('share', '=', False), ('active', '=', True)])
    
    _logger.info(f"Starting generation of {count:,} sales orders assigned to {len(active_users)} users...")
    
    start_time = datetime.now()
    SaleOrder = env['sale.order']
    Partner = env['res.partner']
    
    # Get customers
    customers = Partner.search([('customer_rank', '>', 0)], limit=1000)
    if not customers:
        return [], "No customers found - generate partners first"
    
    # Get existing products (prefer generated ones with taxes)
    products = _get_products(env)
    if not products:
        return [], "No products found - generate product templates first"
    
    # Filter to ONLY invoiceable products with taxes (avoid delivery-based invoicing)
    products_with_taxes = [p for p in products if p.taxes_id and getattr(p, 'invoice_policy', '') == 'order']
    if not products_with_taxes:
        # Fix legacy/generated products that still use delivery-based invoicing
        templates_to_fix = env['product.template'].search([('invoice_policy', '=', 'delivery'), ('sale_ok', '=', True)])
        if templates_to_fix:
            templates_to_fix.write({'invoice_policy': 'order'})
            env.cr.commit()
            products = _get_products(env)
            products_with_taxes = [p for p in products if p.taxes_id and getattr(p, 'invoice_policy', '') == 'order']
    
    if not products_with_taxes:
        _logger.error("No invoiceable products with taxes found! Cannot create sales orders without taxes.")
        return [], "No products with company-specific taxes and invoice_policy='order' - generate products first"
    
    _logger.info(f"Using {len(products_with_taxes)} products with taxes (out of {len(products)} total products)")
    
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
                # Randomly select a user (from any company) to be the salesperson
                selected_user = random.choice(active_users)
                
                # Randomly select a company from companies with taxes
                order_company_id = random.choice(company_ids)
                
                order_data = _generate_order_data(env, customers, products_with_taxes, order_company_id, selected_user=selected_user)
                batch_orders.append(order_data)
                
                # Log first order's company for debugging
                if i == 0 and j == 0:
                    _logger.info(f"DEBUG: First order company_id = {order_data.get('company_id', 'NOT SET')}")
            
            # Create batch
            orders = SaleOrder.create(batch_orders)
            all_order_ids.extend(orders.ids)
            
            # Log actual company after creation
            if i == 0 and orders:
                first_order = orders[0]
                _logger.info(f"DEBUG: After creation, order {first_order.name} has company_id = {first_order.company_id.id} ({first_order.company_id.name})")
            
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


def _generate_order_data(env, customers, products, company_id=None, selected_user=None):
    """
    Generate realistic sales order data.
    
    Strategy: Filter products to only use those with taxes from the target company
    This ensures no "Incompatible companies" errors
    """
    partner = random.choice(customers)
    
    # Filter products to those with taxes from the target company
    if company_id:
        compatible_products = []
        for product in products:
            if product.taxes_id:
                # Check if product taxes belong to the target company
                product_tax_companies = set(product.taxes_id.mapped('company_id.id'))
                if company_id in product_tax_companies:
                    compatible_products.append(product)
        
        if compatible_products:
            products = compatible_products
            if len(compatible_products) < 10:
                _logger.warning(f"Only {len(compatible_products)} products available for company {company_id}")
        else:
            _logger.error(f"NO products found with taxes for company {company_id}! Cannot create sales order.")
            raise ValueError(f"No compatible products for company {company_id}")
    
    # Use the pre-selected user if provided, otherwise get users for the company
    if selected_user:
        users = selected_user
    else:
        User = env['res.users']
        users = User.search([('share', '=', False), ('active', '=', True)])
        if company_id:
            users = users.filtered(lambda u: (u.company_id and u.company_id.id == company_id) or company_id in u.company_ids.ids)
        if not users:
            users = env.ref('base.user_admin')
    
    # Get or create sales teams for team_id
    Team = env['crm.team']
    team_domain = ['|', ('company_id', '=', False), ('company_id', '=', company_id)] if company_id else []
    teams = Team.search(team_domain) if team_domain else Team.search([])
    if not teams:
        teams = Team.create([
            {'name': 'Direct Sales', 'company_id': company_id} if company_id else {'name': 'Direct Sales'},
            {'name': 'Online Sales', 'company_id': company_id} if company_id else {'name': 'Online Sales'},
            {'name': 'Wholesale', 'company_id': company_id} if company_id else {'name': 'Wholesale'}
        ])
        env.cr.commit()
    
    # Create order lines aligned with the chosen company
    line_count = random.randint(1, 5)
    order_lines = []
    order_company_id = company_id
    
    for _ in range(line_count):
        product = random.choice(products)
        qty = random.uniform(1, 20)  # Can be decimal for some products
        
        # Apply random discount (0-30%)
        discount = random.choice([0, 0, 0, 5, 10, 15, 20, 25, 30])  # Most have no discount
        
        # Base price with some variation
        base_price = product.list_price
        price_variation = random.uniform(0.95, 1.05)  # ±5% price variation
        price_unit = base_price * price_variation
        
        # Use product's taxes (already filtered to match company above)
        tax_ids = product.taxes_id.ids if product.taxes_id else []
        
        order_lines.append((0, 0, {
            'product_id': product.id,
            'name': product.name or f'Product {product.id}',  # Product description
            'product_uom_qty': qty,
            'product_uom': product.uom_id.id,
            'price_unit': round(price_unit, 2),
            'discount': discount,
            'tax_id': [(6, 0, tax_ids)] if tax_ids else False,
            'customer_lead': random.choice([0, 1, 3, 7, 14]),  # Delivery lead time in days
            'sequence': _ + 1,  # Line sequence
        }))
    
    # Random order validity days
    validity_days = random.choice([7, 15, 30, 60, 90])
    
    # Random payment term (company-independent or shared)
    PaymentTerm = env['account.payment.term']
    payment_terms = PaymentTerm.search([('company_id', '=', False)], limit=5)
    if not payment_terms:
        payment_terms = PaymentTerm.search([], limit=5)
    
    # Get warehouse for the user's company (REQUIRED field)
    # Each company should have its own warehouse
    Warehouse = env['stock.warehouse']
    warehouses = Warehouse.search([('company_id', '=', order_company_id)], limit=1) if order_company_id else Warehouse.search([], limit=1)
    if not warehouses:
        # Fallback to any warehouse if none found for this company
        warehouses = Warehouse.search([], limit=1)
    selected_warehouse = warehouses[0].id if warehouses else False
    
    # Don't filter fiscal positions and pricelists by company - use shared ones
    # This avoids company mismatch errors
    FiscalPosition = env['account.fiscal.position']
    fiscal_positions = FiscalPosition.search([('company_id', '=', False)])
    
    Pricelist = env['product.pricelist']
    pricelists = Pricelist.search([('company_id', '=', False)])
    if not pricelists:
        pricelists = Pricelist.search([], limit=5)
    
    data = {
        'partner_id': partner.id,
        'partner_invoice_id': partner.id,
        'partner_shipping_id': partner.id,
        'order_line': order_lines,
        'user_id': users.id if hasattr(users, 'id') else (random.choice(users).id if isinstance(users, list) or len(users) > 1 else users.id),
        'team_id': random.choice(teams).id if teams else False,
        'client_order_ref': f'PO-{random.randint(1000, 9999)}' if random.random() < 0.4 else False,  # 40% have customer PO
        'validity_date': False,  # Will be set by Odoo based on date_order + validity_days
        'payment_term_id': random.choice(payment_terms).id if payment_terms and random.random() < 0.6 else False,
        'fiscal_position_id': random.choice(fiscal_positions).id if fiscal_positions and random.random() < 0.2 else False,
        'pricelist_id': random.choice(pricelists).id if pricelists else False,
        'warehouse_id': selected_warehouse,  # False - let Odoo use default
        'note': f'Generated order for testing - Priority: {random.choice(["Normal", "High", "Urgent"])}' if random.random() < 0.3 else False,
    }
    
    # Set company explicitly to match the selected user's company
    # We're using shared taxes and no warehouse, so this should work
    if order_company_id:
        data['company_id'] = order_company_id
    
    return data


def _get_products(env):
    """Get existing products from database (created by product_template_generator)"""
    Product = env['product.product']
    products = Product.search([('sale_ok', '=', True)], limit=500)
    
    if len(products) < 10:
        _logger.warning(f"Only {len(products)} products found. Generate product templates first for better results.")
        # If no products exist, create a minimal set as fallback
        if len(products) == 0:
            _logger.info("Creating minimal product set as fallback...")
            ProductTemplate = env['product.template']
            Category = env['product.category']
            
            # Create a basic category if none exists
            category = Category.search([], limit=1)
            if not category:
                category = Category.create({'name': 'All Products'})
                env.cr.commit()
            
            # Create basic products
            UOM = env['uom.uom']
            uom_unit = env.ref('uom.product_uom_unit', raise_if_not_found=False)
            if not uom_unit:
                uom_unit = UOM.search([], limit=1)
            
            basic_products = [
                {'name': 'Product A', 'list_price': 100},
                {'name': 'Product B', 'list_price': 200},
                {'name': 'Product C', 'list_price': 300},
                {'name': 'Service A', 'list_price': 150, 'type': 'service'},
                {'name': 'Service B', 'list_price': 250, 'type': 'service'},
            ]
            
            for prod_data in basic_products:
                ProductTemplate.create({
                    'name': prod_data['name'],
                    'type': prod_data.get('type', 'consu'),
                    'list_price': prod_data['list_price'],
                    'categ_id': category.id,
                    'uom_id': uom_unit.id,
                    'uom_po_id': uom_unit.id,
                    'sale_ok': True,
                    'purchase_ok': True,
                })
            env.cr.commit()
            
            # Fetch products again
            products = Product.search([('sale_ok', '=', True)], limit=500)
            _logger.info(f"✓ Created {len(products)} fallback products")
    
    return products
