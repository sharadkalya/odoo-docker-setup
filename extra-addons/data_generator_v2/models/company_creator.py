# -*- coding: utf-8 -*-
"""
Company Creator - Phase 1
Creates companies with complete tax infrastructure
"""

import logging
import random
from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)


class CompanyCreator(models.TransientModel):
    """
    Create a company with complete tax and accounting infrastructure.
    
    This wizard ensures every created company has:
    - Company record (res.company)
    - Partner record (res.partner)
    - Tax groups with proper country linkage
    - Sales and purchase taxes
    - Accounting journals (sale, purchase, cash, bank)
    
    Usage:
        1. User fills in company name
        2. Click "Create Company"
        3. Validation ensures infrastructure is complete
        4. Success notification returned
    """
    _name = 'datagen.company.creator'
    _description = 'Create Test Company with Infrastructure'

    # ===========================
    # FIELDS
    # ===========================
    
    name = fields.Char(
        string='Company Name',
        required=True,
        help='Name of the test company to create'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        required=True,
        default=lambda self: self.env.ref('base.USD', raise_if_not_found=False) or self.env['res.currency'].search([], limit=1)
    )
    
    country_id = fields.Many2one(
        'res.country',
        string='Country',
        required=True,
        default=lambda self: self.env.ref('base.us', raise_if_not_found=False) or self.env['res.country'].search([], limit=1)
    )
    
    # ===========================
    # MAIN ACTION
    # ===========================
    
    def action_create_company(self):
        """
        Main entry point - creates company with full infrastructure.
        
        Returns:
            dict: Notification action to show success/failure to user
        """
        self.ensure_one()
        
        try:
            _logger.info("="*70)
            _logger.info(f"Creating company: {self.name}")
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
    
    # ===========================
    # COMPANY CREATION
    # ===========================
    
    def _create_company_record(self):
        """
        Create res.company and its partner record.
        
        Returns:
            res.company: The created company
        """
        # Use sudo() to bypass access rights for company creation
        Partner = self.env['res.partner'].sudo()
        Company = self.env['res.company'].sudo()
        
        # Generate company email and website
        company_slug = self.name.lower().replace(' ', '').replace(',', '')[:20]
        
        # Create partner first (required for company)
        partner_vals = {
            'name': self.name,
            'is_company': True,
            'email': f'info@{company_slug}.com',
            'phone': self._generate_phone(),
            'website': f'https://www.{company_slug}.com',
            'street': f'{random.randint(100, 9999)} Business Park Drive',
            'city': random.choice(['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix']),
            'zip': f'{random.randint(10000, 99999)}',
            'country_id': self.country_id.id,
        }
        
        partner = Partner.create(partner_vals)
        
        # Create company
        company_vals = {
            'name': self.name,
            'partner_id': partner.id,
            'currency_id': self.currency_id.id,
            'email': partner.email,
            'phone': partner.phone,
            'website': partner.website,
        }
        
        company = Company.create(company_vals)
        self.env.cr.commit()
        
        return company
    
    # ===========================
    # TAX INFRASTRUCTURE
    # ===========================
    
    def _setup_tax_infrastructure(self, company):
        """
        Create tax groups and taxes for the company.
        
        Strategy:
        1. Create tax group with country linkage
        2. Create sales tax (15%)
        3. Create purchase tax (15%)
        
        This ensures products can use these taxes without compatibility errors.
        
        Args:
            company (res.company): The company to setup taxes for
        """
        # Use sudo() to bypass access rights for infrastructure creation
        Tax = self.env['account.tax'].sudo()
        TaxGroup = self.env['account.tax.group'].sudo()
        
        # Create tax group
        tax_group = TaxGroup.create({
            'name': f'{company.name} - Tax Group',
            'company_id': company.id,
            'country_id': self.country_id.id,
        })
        
        # Create sales tax
        sales_tax = Tax.create({
            'name': 'Sales Tax 15%',
            'amount': 15.0,
            'amount_type': 'percent',
            'type_tax_use': 'sale',
            'company_id': company.id,
            'tax_group_id': tax_group.id,
            'description': 'S15',
            'price_include': False,
            'include_base_amount': False,
        })
        
        # Create purchase tax
        purchase_tax = Tax.create({
            'name': 'Purchase Tax 15%',
            'amount': 15.0,
            'amount_type': 'percent',
            'type_tax_use': 'purchase',
            'company_id': company.id,
            'tax_group_id': tax_group.id,
            'description': 'P15',
            'price_include': False,
            'include_base_amount': False,
        })
        
        self.env.cr.commit()
        
        _logger.info(f"   - Created tax group: {tax_group.name}")
        _logger.info(f"   - Created sales tax: {sales_tax.name}")
        _logger.info(f"   - Created purchase tax: {purchase_tax.name}")
    
    # ===========================
    # JOURNAL SETUP
    # ===========================
    
    def _setup_journals(self, company):
        """
        Create accounting journals for the company.
        
        Creates:
        - Sales journal
        - Purchase journal
        - Cash journal
        - Bank journal
        
        Journal codes are made globally unique using company ID prefix.
        
        Args:
            company (res.company): The company to setup journals for
        """
        # Use sudo() to bypass access rights for infrastructure creation
        Journal = self.env['account.journal'].sudo()
        
        # Company-specific code prefix to ensure uniqueness
        code_prefix = f'C{company.id}'
        
        journals_to_create = [
            {
                'name': f'{company.name} - Sales',
                'code': f'{code_prefix}_SAL',
                'type': 'sale',
                'company_id': company.id,
            },
            {
                'name': f'{company.name} - Purchases',
                'code': f'{code_prefix}_PUR',
                'type': 'purchase',
                'company_id': company.id,
            },
            {
                'name': f'{company.name} - Cash',
                'code': f'{code_prefix}_CSH',
                'type': 'cash',
                'company_id': company.id,
            },
            {
                'name': f'{company.name} - Bank',
                'code': f'{code_prefix}_BNK',
                'type': 'bank',
                'company_id': company.id,
            },
        ]
        
        for journal_vals in journals_to_create:
            journal = Journal.create(journal_vals)
            _logger.info(f"   - Created journal: {journal.name} ({journal.code})")
        
        self.env.cr.commit()
    
    # ===========================
    # VALIDATION
    # ===========================
    
    def _validate_infrastructure(self, company):
        """
        Validate that all infrastructure was created correctly.
        
        Raises UserError if:
        - No sales taxes found
        - No purchase taxes found
        - No journals found
        
        Args:
            company (res.company): The company to validate
        """
        # Use sudo() to check infrastructure (same privilege level as creation)
        Tax = self.env['account.tax'].sudo()
        Journal = self.env['account.journal'].sudo()
        
        # Check taxes
        sales_taxes = Tax.search([
            ('company_id', '=', company.id),
            ('type_tax_use', '=', 'sale')
        ])
        
        purchase_taxes = Tax.search([
            ('company_id', '=', company.id),
            ('type_tax_use', '=', 'purchase')
        ])
        
        if not sales_taxes:
            raise UserError(f"Company '{company.name}' has no sales taxes! Infrastructure creation failed.")
        
        if not purchase_taxes:
            raise UserError(f"Company '{company.name}' has no purchase taxes! Infrastructure creation failed.")
        
        # Check journals
        journals = Journal.search([
            ('company_id', '=', company.id)
        ])
        
        if not journals:
            raise UserError(f"Company '{company.name}' has no journals! Infrastructure creation failed.")
        
        _logger.info(f"   - Validation: {len(sales_taxes)} sales taxes")
        _logger.info(f"   - Validation: {len(purchase_taxes)} purchase taxes")
        _logger.info(f"   - Validation: {len(journals)} journals")
    
    # ===========================
    # UTILITIES
    # ===========================
    
    def _generate_phone(self):
        """Generate a realistic US phone number"""
        area_code = random.randint(200, 999)
        exchange = random.randint(200, 999)
        number = random.randint(1000, 9999)
        return f"+1-{area_code}-{exchange}-{number}"
