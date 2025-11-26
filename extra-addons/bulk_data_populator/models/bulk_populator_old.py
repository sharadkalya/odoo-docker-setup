# -*- coding: utf-8 -*-

import logging
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any
from odoo import models, fields, api

_logger = logging.getLogger(__name__)

# Batch size constants for chunked processing
PARTNER_BATCH_SIZE = 1000
LEAD_BATCH_SIZE = 800
SALE_ORDER_BATCH_SIZE = 500
PURCHASE_ORDER_BATCH_SIZE = 500
INVOICE_BATCH_SIZE = 600
PRODUCT_BATCH_SIZE = 100


class BulkDataPopulator(models.TransientModel):
    """
    TransientModel for generating large volumes of demo data.
    Uses pure ORM operations with chunked batches to avoid memory issues.
    """
    _name = 'bulk.data.populator'
    _description = 'Bulk Data Populator'

    # Sample data for realistic generation
    FIRST_NAMES = [
        'James', 'Mary', 'John', 'Patricia', 'Robert', 'Jennifer', 'Michael', 'Linda',
        'William', 'Barbara', 'David', 'Elizabeth', 'Richard', 'Susan', 'Joseph', 'Jessica',
        'Thomas', 'Sarah', 'Charles', 'Karen', 'Christopher', 'Nancy', 'Daniel', 'Lisa',
        'Matthew', 'Betty', 'Anthony', 'Margaret', 'Mark', 'Sandra', 'Donald', 'Ashley',
        'Steven', 'Kimberly', 'Paul', 'Emily', 'Andrew', 'Donna', 'Joshua', 'Michelle',
        'Kenneth', 'Dorothy', 'Kevin', 'Carol', 'Brian', 'Amanda', 'George', 'Melissa',
        'Edward', 'Deborah', 'Ronald', 'Stephanie', 'Timothy', 'Rebecca', 'Jason', 'Sharon',
        'Jeffrey', 'Laura', 'Ryan', 'Cynthia', 'Jacob', 'Kathleen', 'Gary', 'Amy',
        'Nicholas', 'Shirley', 'Eric', 'Angela', 'Jonathan', 'Helen', 'Stephen', 'Anna',
        'Larry', 'Brenda', 'Justin', 'Pamela', 'Scott', 'Nicole', 'Brandon', 'Emma',
    ]

    LAST_NAMES = [
        'Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis',
        'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas',
        'Taylor', 'Moore', 'Jackson', 'Martin', 'Lee', 'Perez', 'Thompson', 'White',
        'Harris', 'Sanchez', 'Clark', 'Ramirez', 'Lewis', 'Robinson', 'Walker', 'Young',
        'Allen', 'King', 'Wright', 'Scott', 'Torres', 'Nguyen', 'Hill', 'Flores',
        'Green', 'Adams', 'Nelson', 'Baker', 'Hall', 'Rivera', 'Campbell', 'Mitchell',
        'Carter', 'Roberts', 'Gomez', 'Phillips', 'Evans', 'Turner', 'Diaz', 'Parker',
        'Cruz', 'Edwards', 'Collins', 'Reyes', 'Stewart', 'Morris', 'Morales', 'Murphy',
        'Cook', 'Rogers', 'Gutierrez', 'Ortiz', 'Morgan', 'Cooper', 'Peterson', 'Bailey',
        'Reed', 'Kelly', 'Howard', 'Ramos', 'Kim', 'Cox', 'Ward', 'Richardson',
    ]

    COMPANIES = [
        'Tech Solutions', 'Global Industries', 'Innovative Systems', 'Prime Enterprises',
        'Advanced Technologies', 'Dynamic Corporation', 'Elite Services', 'Premier Group',
        'Strategic Partners', 'Vision Systems', 'Quantum Solutions', 'Apex Industries',
        'Nexus Corporation', 'Fusion Technologies', 'Pinnacle Group', 'Summit Enterprises',
        'Horizon Solutions', 'Vertex Systems', 'Catalyst Corporation', 'Momentum Industries',
    ]

    CITIES = [
        'New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia',
        'San Antonio', 'San Diego', 'Dallas', 'San Jose', 'Austin', 'Jacksonville',
        'Fort Worth', 'Columbus', 'San Francisco', 'Charlotte', 'Indianapolis', 'Seattle',
        'Denver', 'Washington', 'Boston', 'Nashville', 'Baltimore', 'Portland',
    ]

    STREETS = [
        'Main Street', 'Oak Avenue', 'Park Road', 'Maple Drive', 'Cedar Lane',
        'Washington Boulevard', 'Lake Street', 'Hill Road', 'Elm Street', 'Forest Avenue',
        'Pine Street', 'River Road', 'Market Street', 'Church Street', 'Spring Street',
    ]

    PRODUCT_NAMES = [
        'Laptop Computer', 'Office Chair', 'Desk Lamp', 'Wireless Mouse', 'Keyboard',
        'Monitor 24"', 'USB Cable', 'Headphones', 'Webcam', 'Printer',
        'Paper A4', 'Pen Set', 'Notebook', 'Stapler', 'Calculator',
        'Phone Case', 'Charger', 'Battery Pack', 'Storage Box', 'Filing Cabinet',
    ]

    LEAD_NAMES = [
        'New Office Setup', 'IT Infrastructure Upgrade', 'Software License Renewal',
        'Cloud Migration Project', 'Website Redesign', 'Marketing Campaign',
        'Equipment Purchase', 'Training Program', 'Consulting Services',
        'Annual Maintenance Contract', 'Product Demo Request', 'Partnership Opportunity',
    ]

    # Helper Methods
    def _random_date_within(self, days: int, include_future: bool = False, future_days: int = 10) -> datetime:
        """Generate a random date within the last N days, optionally including future dates.
        
        Args:
            days: Number of past days to include
            include_future: If True, also include future dates
            future_days: Number of future days to include if include_future=True
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        if include_future:
            # Include future dates for pending/scheduled actions
            future_end = end_date + timedelta(days=future_days)
            total_days = days + future_days
            random_days = random.randint(0, total_days)
            return start_date + timedelta(days=random_days)
        else:
            random_days = random.randint(0, days)
            return start_date + timedelta(days=random_days)

    def _generate_email(self, first_name: str, last_name: str) -> str:
        """Generate a realistic email address."""
        domains = ['example.com', 'test.com', 'demo.com', 'sample.com', 'mail.com']
        separators = ['.', '_', '']
        separator = random.choice(separators)
        domain = random.choice(domains)
        return f"{first_name.lower()}{separator}{last_name.lower()}@{domain}"

    def _generate_phone(self) -> str:
        """Generate a realistic phone number."""
        area_code = random.randint(200, 999)
        exchange = random.randint(200, 999)
        number = random.randint(1000, 9999)
        return f"+1-{area_code}-{exchange}-{number}"

    def _ensure_product_catalog(self) -> List[int]:
        """
        Ensure a catalog of demo products exists, create if needed.
        Returns list of product IDs.
        """
        products = self.env['product.product'].search([('sale_ok', '=', True)], limit=50)
        
        if len(products) < 10:
            _logger.info("Creating demo product catalog...")
            product_data_list = []
            
            for i, name in enumerate(self.PRODUCT_NAMES):
                product_data_list.append({
                    'name': name,
                    'type': 'consu',
                    'list_price': round(random.uniform(10.0, 1000.0), 2),
                    'standard_price': round(random.uniform(5.0, 500.0), 2),
                    'sale_ok': True,
                    'purchase_ok': True,
                    'default_code': f'DEMO-{i+1:04d}',
                })
            
            new_products = self.env['product.product'].create(product_data_list)
            products |= new_products
            self.env.cr.commit()
            _logger.info(f"Created {len(new_products)} demo products")
        
        return products.ids

    def _generate_partner_data(self, is_customer: bool = True, is_supplier: bool = False) -> Dict[str, Any]:
        """Generate realistic partner data with customer/supplier flags."""
        is_company = random.choice([True, False])
        first_name = random.choice(self.FIRST_NAMES)
        last_name = random.choice(self.LAST_NAMES)
        
        if is_company:
            name = f"{random.choice(self.COMPANIES)} {random.choice(['Inc', 'LLC', 'Corp', 'Ltd'])}"
        else:
            name = f"{first_name} {last_name}"
        
        data = {
            'name': name,
            'email': self._generate_email(first_name, last_name),
            'phone': self._generate_phone(),
            'street': f"{random.randint(1, 9999)} {random.choice(self.STREETS)}",
            'city': random.choice(self.CITIES),
            'zip': f"{random.randint(10000, 99999)}",
            'country_id': self.env.ref('base.us').id,
            'is_company': is_company,
        }
        
        if is_customer:
            data['customer_rank'] = 1
        if is_supplier:
            data['supplier_rank'] = 1
            
        return data

    # Main Generation Methods
    
    @api.model
    def generate_partners(self, count: int = 50000, customer_ratio: float = 0.7, 
                         supplier_ratio: float = 0.3, batch_size: int = PARTNER_BATCH_SIZE):
        """
        Generate large volumes of partner records (customers and suppliers).
        
        :param count: Total number of partners to create
        :param customer_ratio: Ratio of partners that are customers (0.0-1.0)
        :param supplier_ratio: Ratio of partners that are suppliers (0.0-1.0)
        :param batch_size: Number of records per batch
        :return: Created partner recordset
        """
        _logger.info(f"Starting generation of {count} partners in batches of {batch_size}...")
        _logger.info(f"Customer ratio: {customer_ratio:.0%}, Supplier ratio: {supplier_ratio:.0%}")
        
        Partner = self.env['res.partner']
        all_partner_ids = []
        
        # Process in chunks
        for i in range(0, count, batch_size):
            current_batch_size = min(batch_size, count - i)
            _logger.info(f"Creating partners {i + 1} to {i + current_batch_size}...")
            
            # Prepare batch data
            partner_data_list = []
            for j in range(current_batch_size):
                is_customer = random.random() < customer_ratio
                is_supplier = random.random() < supplier_ratio
                # Ensure at least one role
                if not is_customer and not is_supplier:
                    is_customer = True
                    
                partner_data_list.append(
                    self._generate_partner_data(is_customer=is_customer, is_supplier=is_supplier)
                )
            
            # Bulk create
            partners = Partner.create(partner_data_list)
            all_partner_ids.extend(partners.ids)
            
            # Commit after each batch to free memory
            self.env.cr.commit()
            
            _logger.info(f"Batch complete. Total created: {len(all_partner_ids)}")
        
        _logger.info(f"Successfully generated {len(all_partner_ids)} partners")
        return Partner.browse(all_partner_ids)

    @api.model
    def generate_crm_leads(self, count: int = 50000, batch_size: int = LEAD_BATCH_SIZE):
        """
        Generate CRM leads and opportunities linked to existing partners.
        
        :param count: Total number of leads to create
        :param batch_size: Number of records per batch
        :return: Created lead recordset
        """
        _logger.info(f"Starting generation of {count} CRM leads in batches of {batch_size}...")
        
        # Get the main company
        main_company = self.env.company
        
        # Get existing customer partners from the same company
        partners = self.env['res.partner'].search([
            ('customer_rank', '>', 0),
            '|', ('company_id', '=', False), ('company_id', '=', main_company.id)
        ], limit=100000)
        if not partners:
            _logger.warning("No customers found. Creating leads without partner links.")
            partner_ids = []
        else:
            partner_ids = partners.ids
            _logger.info(f"Found {len(partner_ids)} existing customers from main company")
        
        # Get CRM stages
        stages = self.env['crm.stage'].search([])
        if not stages:
            _logger.warning("No CRM stages found. Leads will be created without stages.")
            stage_ids = []
        else:
            stage_ids = stages.ids
        
        Lead = self.env['crm.lead']
        all_lead_ids = []
        
        # Process in chunks
        for i in range(0, count, batch_size):
            current_batch_size = min(batch_size, count - i)
            _logger.info(f"Creating CRM leads {i + 1} to {i + current_batch_size}...")
            
            # Prepare batch data
            lead_data_list = []
            for j in range(current_batch_size):
                lead_type = random.choice(['lead', 'opportunity'])
                
                lead_data = {
                    'name': random.choice(self.LEAD_NAMES),
                    'type': lead_type,
                    'expected_revenue': round(random.uniform(1000.0, 500000.0), 2),
                    'probability': random.choice([10, 25, 50, 75, 90]),
                    'date_open': self._random_date_within(180),  # Past 6 months
                    'date_deadline': self._random_date_within(180, include_future=True, future_days=10) if random.random() < 0.4 else False,  # 40% have future deadlines
                }
                
                # Link to partner 70% of the time
                if partner_ids and random.random() < 0.7:
                    lead_data['partner_id'] = random.choice(partner_ids)
                
                # Assign stage if available
                if stage_ids:
                    lead_data['stage_id'] = random.choice(stage_ids)
                
                lead_data_list.append(lead_data)
            
            # Bulk create
            leads = Lead.create(lead_data_list)
            all_lead_ids.extend(leads.ids)
            
            # Commit after each batch
            self.env.cr.commit()
            
            _logger.info(f"Batch complete. Total created: {len(all_lead_ids)}")
        
        _logger.info(f"Successfully generated {len(all_lead_ids)} CRM leads")
        return Lead.browse(all_lead_ids)

    @api.model
    def generate_sales_orders(self, count: int = 200000, lines_per_order_min: int = 1,
                             lines_per_order_max: int = 5, batch_size: int = SALE_ORDER_BATCH_SIZE):
        """
        Generate large volumes of sales orders with multiple products and realistic states.
        
        :param count: Total number of sales orders to create
        :param lines_per_order_min: Minimum order lines per order
        :param lines_per_order_max: Maximum order lines per order
        :param batch_size: Number of records per batch
        :return: Created sale order recordset
        """
        _logger.info(f"Starting generation of {count} sales orders in batches of {batch_size}...")
        
        # Get the main company
        main_company = self.env.company
        
        # Get customer partners from the same company
        partners = self.env['res.partner'].search([
            ('customer_rank', '>', 0),
            '|', ('company_id', '=', False), ('company_id', '=', main_company.id)
        ], limit=100000)
        if not partners:
            _logger.error("No customers found. Please generate partners first.")
            return self.env['sale.order']
        
        partner_ids = partners.ids
        _logger.info(f"Found {len(partner_ids)} existing customers from main company")
        
        # Ensure product catalog
        product_ids = self._ensure_product_catalog()
        _logger.info(f"Using {len(product_ids)} products for order lines")
        
        SaleOrder = self.env['sale.order']
        all_order_ids = []
        
        # Possible states with weights (draft, sale, cancel are valid in Odoo 17)
        states = ['draft', 'sale', 'cancel']
        state_weights = [0.2, 0.7, 0.1]
        
        # Process in chunks
        for i in range(0, count, batch_size):
            current_batch_size = min(batch_size, count - i)
            _logger.info(f"Creating sales orders {i + 1} to {i + current_batch_size}...")
            
            # Prepare batch data
            order_data_list = []
            for j in range(current_batch_size):
                order_date = self._random_date_within(180)
                partner_id = random.choice(partner_ids)
                
                # Random number of order lines
                num_lines = random.randint(lines_per_order_min, lines_per_order_max)
                order_lines = []
                
                for line_num in range(num_lines):
                    product_id = random.choice(product_ids)
                    quantity = random.randint(1, 50)
                    price = round(random.uniform(10.0, 1000.0), 2)
                    
                    order_lines.append((0, 0, {
                        'product_id': product_id,
                        'product_uom_qty': quantity,
                        'price_unit': price,
                    }))
                
                order_data = {
                    'partner_id': partner_id,
                    'date_order': order_date,
                    'order_line': order_lines,
                }
                
                # Set state based on weights
                state = random.choices(states, weights=state_weights)[0]
                if state != 'draft':
                    order_data['state'] = state
                
                order_data_list.append(order_data)
            
            # Bulk create
            orders = SaleOrder.create(order_data_list)
            all_order_ids.extend(orders.ids)
            
            # Confirm some orders to set proper states
            for order in orders:
                if order.state in ['sent', 'sale', 'done']:
                    try:
                        order.action_confirm()
                        if order.state == 'done':
                            # Mark as done (simplified)
                            order.write({'state': 'done'})
                    except Exception as e:
                        _logger.debug(f"Could not confirm order: {e}")
            
            # Commit after each batch
            self.env.cr.commit()
            
            _logger.info(f"Batch complete. Total created: {len(all_order_ids)}")
        
        _logger.info(f"Successfully generated {len(all_order_ids)} sales orders")
        return SaleOrder.browse(all_order_ids)

    @api.model
    def generate_purchase_orders(self, count: int = 100000, lines_per_order_min: int = 1,
                                lines_per_order_max: int = 5, batch_size: int = PURCHASE_ORDER_BATCH_SIZE):
        """
        Generate purchase orders linked to supplier partners.
        
        :param count: Total number of purchase orders to create
        :param lines_per_order_min: Minimum order lines per order
        :param lines_per_order_max: Maximum order lines per order
        :param batch_size: Number of records per batch
        :return: Created purchase order recordset
        """
        _logger.info(f"Starting generation of {count} purchase orders in batches of {batch_size}...")
        
        # Get the main company
        main_company = self.env.company
        
        # Get supplier partners from the same company
        partners = self.env['res.partner'].search([
            ('supplier_rank', '>', 0),
            '|', ('company_id', '=', False), ('company_id', '=', main_company.id)
        ], limit=100000)
        if not partners:
            _logger.error("No suppliers found. Please generate partners with supplier flag first.")
            return self.env['purchase.order']
        
        partner_ids = partners.ids
        _logger.info(f"Found {len(partner_ids)} existing suppliers from main company")
        
        # Ensure product catalog
        product_ids = self._ensure_product_catalog()
        _logger.info(f"Using {len(product_ids)} products for order lines")
        
        PurchaseOrder = self.env['purchase.order']
        all_order_ids = []
        
        # Possible states (draft, purchase, cancel are valid in Odoo 17)
        states = ['draft', 'purchase', 'cancel']
        state_weights = [0.2, 0.7, 0.1]
        
        # Process in chunks
        for i in range(0, count, batch_size):
            current_batch_size = min(batch_size, count - i)
            _logger.info(f"Creating purchase orders {i + 1} to {i + current_batch_size}...")
            
            # Prepare batch data
            order_data_list = []
            for j in range(current_batch_size):
                order_date = self._random_date_within(180)
                partner_id = random.choice(partner_ids)
                
                # Random number of order lines
                num_lines = random.randint(lines_per_order_min, lines_per_order_max)
                order_lines = []
                
                for line_num in range(num_lines):
                    product_id = random.choice(product_ids)
                    quantity = random.randint(1, 100)
                    price = round(random.uniform(5.0, 800.0), 2)
                    
                    order_lines.append((0, 0, {
                        'product_id': product_id,
                        'product_qty': quantity,
                        'price_unit': price,
                        'date_planned': order_date,
                    }))
                
                order_data = {
                    'partner_id': partner_id,
                    'date_order': order_date,
                    'order_line': order_lines,
                }
                
                order_data_list.append(order_data)
            
            # Bulk create
            orders = PurchaseOrder.create(order_data_list)
            all_order_ids.extend(orders.ids)
            
            # Confirm some orders
            for order in orders:
                state = random.choices(states, weights=state_weights)[0]
                if state in ['purchase', 'done']:
                    try:
                        order.button_confirm()
                        if state == 'done':
                            order.write({'state': 'done'})
                    except Exception as e:
                        _logger.debug(f"Could not confirm purchase order: {e}")
            
            # Commit after each batch
            self.env.cr.commit()
            
            _logger.info(f"Batch complete. Total created: {len(all_order_ids)}")
        
        _logger.info(f"Successfully generated {len(all_order_ids)} purchase orders")
        return PurchaseOrder.browse(all_order_ids)

    @api.model
    def generate_invoices(self, count: int = 150000, batch_size: int = INVOICE_BATCH_SIZE):
        """
        Generate customer invoices and vendor bills.
        
        :param count: Total number of invoices to create
        :param batch_size: Number of records per batch
        :return: Created invoice recordset
        """
        _logger.info(f"Starting generation of {count} invoices in batches of {batch_size}...")
        
        # Get the main company
        main_company = self.env.company
        
        # Get customer and supplier partners from the same company
        customers = self.env['res.partner'].search([
            ('customer_rank', '>', 0),
            '|', ('company_id', '=', False), ('company_id', '=', main_company.id)
        ], limit=100000)
        suppliers = self.env['res.partner'].search([
            ('supplier_rank', '>', 0),
            '|', ('company_id', '=', False), ('company_id', '=', main_company.id)
        ], limit=100000)
        
        if not customers and not suppliers:
            _logger.error("No customers or suppliers found. Please generate partners first.")
            return self.env['account.move']
        
        customer_ids = customers.ids if customers else []
        supplier_ids = suppliers.ids if suppliers else []
        
        _logger.info(f"Found {len(customer_ids)} customers and {len(supplier_ids)} suppliers from main company")
        
        # Ensure product catalog
        product_ids = self._ensure_product_catalog()
        
        AccountMove = self.env['account.move']
        all_invoice_ids = []
        
        # Process in chunks
        for i in range(0, count, batch_size):
            current_batch_size = min(batch_size, count - i)
            _logger.info(f"Creating invoices {i + 1} to {i + current_batch_size}...")
            
            # Prepare batch data
            invoice_data_list = []
            for j in range(current_batch_size):
                # 60% customer invoices, 40% vendor bills
                is_customer_invoice = random.random() < 0.6
                
                if is_customer_invoice and customer_ids:
                    move_type = 'out_invoice'
                    partner_id = random.choice(customer_ids)
                elif supplier_ids:
                    move_type = 'in_invoice'
                    partner_id = random.choice(supplier_ids)
                else:
                    continue
                
                invoice_date = self._random_date_within(180)  # Past 6 months
                # Add due date - some in future for pending payments
                invoice_date_due = invoice_date + timedelta(days=random.choice([0, 15, 30, 45, 60]))  # Payment terms
                
                # Create invoice lines
                num_lines = random.randint(1, 5)
                invoice_lines = []
                
                for line_num in range(num_lines):
                    product_id = random.choice(product_ids)
                    product = self.env['product.product'].browse(product_id)
                    quantity = random.randint(1, 20)
                    price = round(random.uniform(10.0, 500.0), 2)
                    
                    # Get income/expense account
                    if move_type == 'out_invoice':
                        account = product.property_account_income_id or \
                                 product.categ_id.property_account_income_categ_id
                    else:
                        account = product.property_account_expense_id or \
                                 product.categ_id.property_account_expense_categ_id
                    
                    if not account:
                        # Fallback to default accounts
                        if move_type == 'out_invoice':
                            account = self.env['account.account'].search([
                                ('account_type', '=', 'income')
                            ], limit=1)
                        else:
                            account = self.env['account.account'].search([
                                ('account_type', '=', 'expense')
                            ], limit=1)
                    
                    if account:
                        invoice_lines.append((0, 0, {
                            'product_id': product_id,
                            'quantity': quantity,
                            'price_unit': price,
                            'account_id': account.id,
                        }))
                
                if invoice_lines:
                    invoice_data = {
                        'move_type': move_type,
                        'partner_id': partner_id,
                        'invoice_date': invoice_date,
                        'invoice_date_due': invoice_date_due,
                        'invoice_line_ids': invoice_lines,
                    }
                    
                    invoice_data_list.append(invoice_data)
            
            # Bulk create
            if invoice_data_list:
                invoices = AccountMove.create(invoice_data_list)
                all_invoice_ids.extend(invoices.ids)
                
                # Process invoices with different states:
                # 20% draft, 50% posted-unpaid, 30% posted-paid
                for invoice in invoices:
                    rand = random.random()
                    
                    if rand < 0.2:
                        # 20% stay as draft
                        pass
                    elif rand < 0.7:
                        # 50% posted but unpaid
                        try:
                            invoice.action_post()
                        except Exception as e:
                            _logger.debug(f"Could not post invoice: {e}")
                    else:
                        # 30% posted and paid
                        try:
                            invoice.action_post()
                            # Register payment
                            payment_method = self.env['account.payment.method'].search([
                                ('payment_type', '=', 'inbound' if invoice.move_type == 'out_invoice' else 'outbound')
                            ], limit=1)
                            
                            if payment_method:
                                payment = self.env['account.payment'].create({
                                    'payment_type': 'inbound' if invoice.move_type == 'out_invoice' else 'outbound',
                                    'partner_id': invoice.partner_id.id,
                                    'amount': invoice.amount_total,
                                    'date': invoice.invoice_date + timedelta(days=random.randint(1, 15)),
                                    'payment_method_id': payment_method.id,
                                })
                                payment.action_post()
                                
                                # Reconcile payment with invoice
                                invoice_line = invoice.line_ids.filtered(
                                    lambda l: l.account_id.account_type in ('asset_receivable', 'liability_payable')
                                )
                                payment_line = payment.line_ids.filtered(
                                    lambda l: l.account_id.account_type in ('asset_receivable', 'liability_payable')
                                )
                                
                                if invoice_line and payment_line:
                                    (invoice_line + payment_line).reconcile()
                        except Exception as e:
                            _logger.debug(f"Could not process payment for invoice: {e}")
                
                # Commit after each batch
                self.env.cr.commit()
            
            _logger.info(f"Batch complete. Total created: {len(all_invoice_ids)}")
        
        _logger.info(f"Successfully generated {len(all_invoice_ids)} invoices")
        return AccountMove.browse(all_invoice_ids)

    @api.model
    def run_full_population(self,
                           partner_count: int = 50000,
                           lead_count: int = 50000,
                           sale_order_count: int = 200000,
                           purchase_order_count: int = 100000,
                           invoice_count: int = 150000):
        """
        Master method to orchestrate full data population.
        
        :param partner_count: Number of partners to create
        :param lead_count: Number of CRM leads to create
        :param sale_order_count: Number of sales orders to create
        :param purchase_order_count: Number of purchase orders to create
        :param invoice_count: Number of invoices to create
        :return: Dictionary with all created records
        """
        _logger.info("=" * 80)
        _logger.info("STARTING FULL BULK DATA POPULATION")
        _logger.info("=" * 80)
        
        results = {}
        
        # Step 1: Generate partners (customers and suppliers)
        _logger.info("\n[1/5] Generating Partners...")
        partners = self.generate_partners(
            count=partner_count,
            customer_ratio=0.7,
            supplier_ratio=0.3
        )
        results['partners'] = partners
        
        # Step 2: Generate CRM leads
        _logger.info("\n[2/5] Generating CRM Leads...")
        leads = self.generate_crm_leads(count=lead_count)
        results['leads'] = leads
        
        # Step 3: Generate sales orders
        _logger.info("\n[3/5] Generating Sales Orders...")
        sales = self.generate_sales_orders(count=sale_order_count)
        results['sales_orders'] = sales
        
        # Step 4: Generate purchase orders
        _logger.info("\n[4/5] Generating Purchase Orders...")
        purchases = self.generate_purchase_orders(count=purchase_order_count)
        results['purchase_orders'] = purchases
        
        # Step 5: Generate invoices
        _logger.info("\n[5/5] Generating Invoices...")
        invoices = self.generate_invoices(count=invoice_count)
        results['invoices'] = invoices
        
        _logger.info("\n" + "=" * 80)
        _logger.info("BULK DATA POPULATION COMPLETE!")
        _logger.info("=" * 80)
        _logger.info(f"Partners created:        {len(partners):>10,}")
        _logger.info(f"CRM Leads created:       {len(leads):>10,}")
        _logger.info(f"Sales Orders created:    {len(sales):>10,}")
        _logger.info(f"Purchase Orders created: {len(purchases):>10,}")
        _logger.info(f"Invoices created:        {len(invoices):>10,}")
        _logger.info("=" * 80)
        
        return results


class BulkDataPopulatorWizard(models.TransientModel):
    """
    Wizard interface for bulk data generation with UI controls.
    """
    _name = 'bulk.data.populator.wizard'
    _description = 'Bulk Data Populator Wizard'

    # Profile selection
    profile = fields.Selection([
        ('small', 'Small (Test) - ~10K records'),
        ('medium', 'Medium (Demo) - ~100K records'),
        ('large', 'Large (Stress Test) - ~500K records'),
        ('custom', 'Custom - Specify counts below'),
    ], string='Data Profile', default='medium', required=True)

    # Individual counts
    partner_count = fields.Integer(string='Partners', default=10000)
    lead_count = fields.Integer(string='CRM Leads', default=10000)
    sale_order_count = fields.Integer(string='Sales Orders', default=50000)
    purchase_order_count = fields.Integer(string='Purchase Orders', default=20000)
    invoice_count = fields.Integer(string='Invoices', default=30000)

    # Enable/disable flags
    generate_partners = fields.Boolean(string='Generate Partners', default=True)
    generate_leads = fields.Boolean(string='Generate CRM Leads', default=True)
    generate_sales = fields.Boolean(string='Generate Sales Orders', default=True)
    generate_purchases = fields.Boolean(string='Generate Purchase Orders', default=True)
    generate_invoices = fields.Boolean(string='Generate Invoices', default=True)

    @api.onchange('profile')
    def _onchange_profile(self):
        """Update counts based on profile selection."""
        if self.profile == 'small':
            self.partner_count = 1000
            self.lead_count = 1000
            self.sale_order_count = 5000
            self.purchase_order_count = 2000
            self.invoice_count = 3000
        elif self.profile == 'medium':
            self.partner_count = 10000
            self.lead_count = 10000
            self.sale_order_count = 50000
            self.purchase_order_count = 20000
            self.invoice_count = 30000
        elif self.profile == 'large':
            self.partner_count = 50000
            self.lead_count = 50000
            self.sale_order_count = 200000
            self.purchase_order_count = 100000
            self.invoice_count = 150000

    def action_run_population(self):
        """Execute the bulk data population based on wizard settings."""
        self.ensure_one()
        
        populator = self.env['bulk.data.populator']
        
        _logger.info("Starting bulk data population from wizard...")
        _logger.info(f"Profile: {self.profile}")
        
        # Generate data based on flags
        if self.generate_partners:
            populator.generate_partners(count=self.partner_count)
        
        if self.generate_leads:
            populator.generate_crm_leads(count=self.lead_count)
        
        if self.generate_sales:
            populator.generate_sales_orders(count=self.sale_order_count)
        
        if self.generate_purchases:
            populator.generate_purchase_orders(count=self.purchase_order_count)
        
        if self.generate_invoices:
            populator.generate_invoices(count=self.invoice_count)
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Bulk Data Population Complete!',
                'message': 'All requested data has been generated successfully.',
                'type': 'success',
                'sticky': False,
            }
        }
