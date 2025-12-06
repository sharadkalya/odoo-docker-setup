# -*- coding: utf-8 -*-

"""
Unified Data Generator Wizard
Single screen for creating companies and generating test data.
"""

import logging
from odoo import models, fields, api, _
from odoo.exceptions import UserError
from .partner_generator import PartnerGenerator
from .product_generator import ProductGenerator
from .employee_generator import EmployeeGenerator
from .sales_order_generator import SalesOrderGenerator

_logger = logging.getLogger(__name__)


class DataGeneratorWizard(models.TransientModel):
    """
    Unified wizard for:
    1. Creating test companies with infrastructure
    2. Generating test data (partners, products, etc.) for selected company
    """
    _name = 'data.generator.wizard'
    _description = 'Data Generator Wizard'
    
    # ========================================
    # SECTION 1: COMPANY CREATION FIELDS
    # ========================================
    
    company_name = fields.Char(
        string='Company Name',
        help='Name of the new company to create'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.ref('base.USD', raise_if_not_found=False)
    )
    
    country_id = fields.Many2one(
        'res.country',
        string='Country',
        default=lambda self: self.env.ref('base.us', raise_if_not_found=False)
    )
    
    # ========================================
    # SECTION 2: DATA GENERATION FIELDS
    # ========================================
    
    company_id = fields.Many2one(
        'res.company',
        string='Select Company',
        help='Choose company to generate data for'
    )
    
    partner_count = fields.Integer(
        string='Partners',
        default=100,
        help='Number of partners (customers + suppliers) to generate'
    )
    
    product_count = fields.Integer(
        string='Products',
        default=50,
        help='Number of products to generate'
    )
    
    employee_count = fields.Integer(
        string='Employees',
        default=5,
        help='Number of employees/salespeople to generate'
    )
    
    order_count = fields.Integer(
        string='Sales Orders',
        default=30,
        help='Number of sales orders to generate'
    )
    
    confirm_orders = fields.Boolean(
        string='Confirm Orders',
        default=True,
        help='Automatically confirm generated orders'
    )
    
    create_invoices = fields.Boolean(
        string='Create Invoices',
        default=True,
        help='Automatically create invoices from confirmed orders'
    )
    
    # ========================================
    # COMPANY CREATION ACTIONS
    # ========================================
    
    def action_create_company(self):
        """
        Create company with full infrastructure.
        Reuses logic from company_creator.py
        """
        self.ensure_one()
        
        if not self.company_name:
            raise UserError(_("Please enter a company name"))
        
        try:
            _logger.info("="*70)
            _logger.info(f"Creating company: {self.company_name}")
            _logger.info("="*70)
            
            # Step 1: Create company record
            company = self._create_company_record()
            _logger.info(f"✓ Created company record (ID: {company.id})")
            
            # Step 2: Setup tax infrastructure
            self._setup_tax_infrastructure(company)
            _logger.info(f"✓ Tax infrastructure created")
            
            # Step 3: Setup accounting journals
            self._setup_journals(company)
            _logger.info(f"✓ Accounting journals created")
            
            # Step 4: Validate everything was created
            self._validate_infrastructure(company)
            _logger.info(f"✓ Validation passed")
            
            _logger.info("="*70)
            _logger.info(f"Company '{company.name}' created successfully!")
            _logger.info("="*70)
            
            # Set the newly created company as selected for data generation
            self.company_id = company.id
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Success!',
                    'message': f"Company '{company.name}' created with complete infrastructure.",
                    'type': 'success',
                    'sticky': False,
                }
            }
            
        except Exception as e:
            _logger.error(f"Failed to create company: {e}", exc_info=True)
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Error',
                    'message': f"Failed to create company: {str(e)}",
                    'type': 'danger',
                    'sticky': True,
                }
            }
    
    def _create_company_record(self):
        """Create company and partner records with sudo"""
        company = self.env['res.company'].sudo().create({
            'name': self.company_name,
            'currency_id': self.currency_id.id,
            'country_id': self.country_id.id,
        })
        return company
    
    def _setup_tax_infrastructure(self, company):
        """Setup tax groups and taxes for company with sudo"""
        # Create tax group
        tax_group = self.env['account.tax.group'].sudo().create({
            'name': f'{company.name} - Tax Group',
            'company_id': company.id,
        })
        _logger.info(f"   - Created tax group: {tax_group.name}")
        
        # Create sales tax (15%)
        self.env['account.tax'].sudo().create({
            'name': f'{company.name} - Sales Tax 15%',
            'type_tax_use': 'sale',
            'amount': 15.0,
            'amount_type': 'percent',
            'company_id': company.id,
            'tax_group_id': tax_group.id,
        })
        
        # Create purchase tax (15%)
        self.env['account.tax'].sudo().create({
            'name': f'{company.name} - Purchase Tax 15%',
            'type_tax_use': 'purchase',
            'amount': 15.0,
            'amount_type': 'percent',
            'company_id': company.id,
            'tax_group_id': tax_group.id,
        })
    
    def _setup_journals(self, company):
        """Setup accounting journals for company with sudo"""
        journal_types = [
            ('sale', 'Sales', f'C{company.id}_SA'),
            ('purchase', 'Purchases', f'C{company.id}_PU'),
            ('cash', 'Cash', f'C{company.id}_CS'),
            ('bank', 'Bank', f'C{company.id}_BN'),
        ]
        
        for jtype, jname, jcode in journal_types:
            journal = self.env['account.journal'].sudo().create({
                'name': f'{company.name} - {jname}',
                'code': jcode,
                'type': jtype,
                'company_id': company.id,
            })
            _logger.info(f"   - Created journal: {journal.name} ({journal.code})")
    
    def _validate_infrastructure(self, company):
        """Validate all infrastructure was created correctly with sudo"""
        # Check taxes
        taxes = self.env['account.tax'].sudo().search([
            ('company_id', '=', company.id)
        ])
        if len(taxes) < 2:
            raise UserError(_("Tax creation failed"))
        
        # Check journals
        journals = self.env['account.journal'].sudo().search([
            ('company_id', '=', company.id)
        ])
        if len(journals) < 4:
            raise UserError(_("Journal creation failed"))
    
    # ========================================
    # DATA GENERATION ACTIONS
    # ========================================
    
    def action_generate_partners(self):
        """Generate partners for selected company"""
        self.ensure_one()
        
        if not self.company_id:
            raise UserError(_("Please select a company first"))
        
        if self.partner_count <= 0:
            raise UserError(_("Please enter a valid partner count"))
        
        try:
            # Use partner generator
            generator = PartnerGenerator(self.env, self.company_id)
            result = generator.generate_partners(count=self.partner_count)
            
            message = (
                f"Generated {result['total_count']} partners:\n"
                f"• {result['customer_count']} customers\n"
                f"• {result['supplier_count']} suppliers"
            )
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Success!',
                    'message': message,
                    'type': 'success',
                    'sticky': False,
                }
            }
            
        except Exception as e:
            _logger.error(f"Failed to generate partners: {e}", exc_info=True)
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Error',
                    'message': f"Failed to generate partners: {str(e)}",
                    'type': 'danger',
                    'sticky': True,
                }
            }
    
    def action_generate_products(self):
        """Generate products for selected company"""
        self.ensure_one()
        
        if not self.company_id:
            raise UserError(_("Please select a company first"))
        
        if self.product_count <= 0:
            raise UserError(_("Please enter a valid product count"))
        
        try:
            # Use product generator
            generator = ProductGenerator(self.env, self.company_id)
            result = generator.generate_products(count=self.product_count)
            
            message = f"Generated {result['product_count']} products with company-specific taxes"
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Success!',
                    'message': message,
                    'type': 'success',
                    'sticky': False,
                }
            }
            
        except Exception as e:
            _logger.error(f"Failed to generate products: {e}", exc_info=True)
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Error',
                    'message': f"Failed to generate products: {str(e)}",
                    'type': 'danger',
                    'sticky': True,
                }
            }
    
    def action_generate_employees(self):
        """Generate employees/salespeople for selected company"""
        self.ensure_one()
        
        if not self.company_id:
            raise UserError(_("Please select a company first"))
        
        if self.employee_count <= 0:
            raise UserError(_("Please enter a valid employee count"))
        
        try:
            # Use employee generator
            generator = EmployeeGenerator(self.env, self.company_id)
            result = generator.generate_employees(count=self.employee_count)
            
            message = f"Generated {result['employee_count']} employees/salespeople"
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Success!',
                    'message': message,
                    'type': 'success',
                    'sticky': False,
                }
            }
            
        except Exception as e:
            _logger.error(f"Failed to generate employees: {e}", exc_info=True)
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Error',
                    'message': f"Failed to generate employees: {str(e)}",
                    'type': 'danger',
                    'sticky': True,
                }
            }
    
    def action_generate_orders(self):
        """Generate sales orders for selected company"""
        self.ensure_one()
        
        if not self.company_id:
            raise UserError(_("Please select a company first"))
        
        if self.order_count <= 0:
            raise UserError(_("Please enter a valid order count"))
        
        try:
            # Use sales order generator
            generator = SalesOrderGenerator(self.env, self.company_id)
            result = generator.generate_orders(
                count=self.order_count,
                confirm=self.confirm_orders,
                create_invoices=self.create_invoices
            )
            
            message = (
                f"Generated {result['order_count']} sales orders\n"
                f"• Confirmed: {result['confirmed_count']}\n"
                f"• Invoiced: {result['invoice_count']}"
            )
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Success!',
                    'message': message,
                    'type': 'success',
                    'sticky': False,
                }
            }
            
        except Exception as e:
            _logger.error(f"Failed to generate sales orders: {e}", exc_info=True)
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Error',
                    'message': f"Failed to generate sales orders: {str(e)}",
                    'type': 'danger',
                    'sticky': True,
                }
            }
