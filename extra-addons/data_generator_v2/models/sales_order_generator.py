# -*- coding: utf-8 -*-

"""
Sales Order Generator
Generates test sales orders with invoices for dashboard testing.
"""

import logging
import random
from datetime import datetime, timedelta
from odoo import models, api

_logger = logging.getLogger(__name__)


class SalesOrderGenerator:
    """
    Helper class to generate sales order data in batches.
    Orders are assigned to random salespeople with varied dates.
    """
    
    def __init__(self, env, company):
        """
        Initialize generator.
        
        Args:
            env: Odoo environment
            company: res.company record to generate orders for
        """
        self.env = env
        self.company = company
        self.order_model = env['sale.order'].sudo()
        
    def generate_orders(self, count=50, batch_size=20, confirm=True, create_invoices=True):
        """
        Generate sales orders in batches with optional confirmation and invoicing.
        
        Args:
            count: Total number of orders to create
            batch_size: Number of orders to create per batch
            confirm: Whether to confirm orders
            create_invoices: Whether to create invoices from confirmed orders
            
        Returns:
            dict: Summary with created order IDs and counts
        """
        _logger.info("="*70)
        _logger.info(f"Generating {count} sales orders for company: {self.company.name}")
        _logger.info("="*70)
        
        try:
            # Get necessary data
            customers = self._get_customers()
            products = self._get_products()
            salespeople = self._get_salespeople()
            
            if not customers:
                raise Exception("No customers found. Please generate partners first.")
            if not products:
                raise Exception("No products found. Please generate products first.")
            
            _logger.info(f"Using {len(customers)} customers, {len(products)} products, {len(salespeople)} salespeople")
            
            # Generate orders in batches
            _logger.info(f"Creating {count} sales orders...")
            orders = self._generate_batch(
                count=count,
                batch_size=batch_size,
                customers=customers,
                products=products,
                salespeople=salespeople
            )
            _logger.info(f"✓ Created {len(orders)} sales orders")
            
            confirmed_count = 0
            invoice_count = 0
            
            # Confirm orders if requested
            if confirm:
                _logger.info(f"Confirming {len(orders)} orders...")
                confirmed_count = self._confirm_orders(orders)
                _logger.info(f"✓ Confirmed {confirmed_count} orders")
                
                # Create invoices if requested
                if create_invoices:
                    _logger.info(f"Creating invoices from confirmed orders...")
                    invoice_count = self._create_invoices(orders)
                    _logger.info(f"✓ Created {invoice_count} invoices")
            
            _logger.info("="*70)
            _logger.info(f"Sales order generation complete!")
            _logger.info(f"Orders: {len(orders)}, Confirmed: {confirmed_count}, Invoiced: {invoice_count}")
            _logger.info("="*70)
            
            return {
                'orders': orders.ids,
                'order_count': len(orders),
                'confirmed_count': confirmed_count,
                'invoice_count': invoice_count,
            }
            
        except Exception as e:
            _logger.error(f"Error generating sales orders: {e}", exc_info=True)
            raise
    
    def _get_customers(self):
        """Get customers for this company"""
        return self.env['res.partner'].sudo().search([
            ('company_id', '=', self.company.id),
            ('customer_rank', '>', 0)
        ])
    
    def _get_products(self):
        """Get products for this company"""
        return self.env['product.product'].sudo().search([
            ('company_id', '=', self.company.id),
            ('sale_ok', '=', True)
        ])
    
    def _get_salespeople(self):
        """Get active users who can be salespeople"""
        users = self.env['res.users'].sudo().search([
            ('share', '=', False),
            ('active', '=', True),
        ])
        
        # If no users, use admin
        if not users:
            users = self.env.ref('base.user_admin')
        
        return users
    
    def _generate_batch(self, count, batch_size, customers, products, salespeople):
        """
        Generate orders in batches with error recovery.
        """
        created_orders = self.env['sale.order']
        remaining = count
        batch_num = 1
        
        while remaining > 0:
            current_batch_size = min(batch_size, remaining)
            
            _logger.info(f"  Batch {batch_num}: Creating {current_batch_size} orders...")
            
            try:
                batch_orders = self._create_order_batch(
                    count=current_batch_size,
                    customers=customers,
                    products=products,
                    salespeople=salespeople
                )
                
                created_orders |= batch_orders
                remaining -= current_batch_size
                batch_num += 1
                
            except Exception as e:
                _logger.error(f"Error in batch {batch_num}: {e}")
                # Continue with next batch instead of failing completely
                remaining -= current_batch_size
                batch_num += 1
        
        return created_orders
    
    def _create_order_batch(self, count, customers, products, salespeople):
        """
        Create a single batch of orders.
        """
        order_vals_list = []
        
        for i in range(count):
            try:
                vals = self._generate_order_data(customers, products, salespeople)
                order_vals_list.append(vals)
            except Exception as e:
                _logger.error(f"Error generating order {i}: {e}")
                continue
        
        # Batch create
        if order_vals_list:
            return self.order_model.create(order_vals_list)
        return self.env['sale.order']
    
    def _generate_order_data(self, customers, products, salespeople):
        """
        Generate single order data with random values.
        """
        customer = random.choice(customers)
        salesperson = random.choice(salespeople)
        
        # Random date within last 90 days
        days_ago = random.randint(0, 90)
        order_date = datetime.now() - timedelta(days=days_ago)
        
        # Generate order lines (1-5 products per order)
        line_count = random.randint(1, 5)
        order_lines = []
        
        for _ in range(line_count):
            product = random.choice(products)
            quantity = random.randint(1, 10)
            
            line_vals = {
                'product_id': product.id,
                'product_uom_qty': quantity,
                'price_unit': product.list_price,
            }
            order_lines.append((0, 0, line_vals))
        
        return {
            'partner_id': customer.id,
            'user_id': salesperson.id,
            'company_id': self.company.id,
            'date_order': order_date,
            'fiscal_position_id': False,  # Disable fiscal position to avoid zip_from/zip_to errors
            'order_line': order_lines,
        }
    
    def _confirm_orders(self, orders):
        """Confirm orders with error handling"""
        confirmed_count = 0
        
        for order in orders:
            try:
                order.action_confirm()
                confirmed_count += 1
            except Exception as e:
                _logger.error(f"Error confirming order {order.id}: {e}")
                continue
        
        return confirmed_count
    
    def _create_invoices(self, orders):
        """Create invoices from confirmed orders with improved error handling"""
        invoice_count = 0
        
        for order in orders:
            try:
                if order.state in ['sale', 'done']:
                    # Clear fiscal position if it's causing issues
                    # This prevents zip code range lookup errors
                    if order.fiscal_position_id:
                        order.sudo().write({'fiscal_position_id': False})
                    
                    # Create invoice
                    invoice = order.sudo()._create_invoices()
                    if invoice:
                        invoice_count += len(invoice)
                        _logger.info(f"Created invoice for order {order.name}")
            except Exception as e:
                _logger.warning(f"Error creating invoice for order {order.name}: {e}")
                # Continue with next order
                continue
        
        return invoice_count
