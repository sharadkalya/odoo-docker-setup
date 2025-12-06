# -*- coding: utf-8 -*-
"""
Main controller for bulk data population - uses modular generators
"""

import logging
from datetime import datetime
from odoo import models, fields, api
from ..generators import (
    utils,
    user_generator,
    company_generator,
    partner_generator,
    product_category_generator,
    product_template_generator,
    crm_lead_generator,
    sales_order_generator,
    purchase_order_generator,
    invoice_generator,
    payment_generator
)

_logger = logging.getLogger(__name__)

# Cron jobs that interfere with data generation
INTERFERING_CRONS = [
    'CRM: enrich leads',
    'CRM%IAP%',
    'Lead%enrich%',
]


class BulkDataPopulatorController(models.TransientModel):
    """
    Simplified controller that orchestrates modular generators.
    Each generator handles its own error recovery and continues on failure.
    """
    _name = 'bulk.data.populator'
    _inherit = []  # Clear any inheritance
    _description = 'Bulk Data Populator (Modular)'

    # Standard Odoo wizard fields only - no custom fields
    profile = fields.Selection([
        ('small', 'Small (Testing - 100 each)'),
        ('medium', 'Medium (Demo)'),
        ('large', 'Large (Production)'),
        ('custom', 'Custom'),
    ], string='Profile', default='small', required=True)

    company_count = fields.Integer('Companies', default=3)
    partner_count = fields.Integer('Partners', default=100)
    product_category_count = fields.Integer('Product Categories', default=50)
    product_template_count = fields.Integer('Product Templates', default=100)
    lead_count = fields.Integer('CRM Leads', default=100)
    sale_order_count = fields.Integer('Sales Orders', default=100)
    purchase_order_count = fields.Integer('Purchase Orders', default=100)
    invoice_count = fields.Integer('Invoices', default=100)
    user_count = fields.Integer('Sales Users', default=10)
    payment_ratio = fields.Float('Payment Ratio', default=0.6, help='Percentage of invoices to pay (0.0-1.0)')

    @api.onchange('profile')
    def _onchange_profile(self):
        """Update counts based on profile selection"""
        if self.profile == 'small':
            self.company_count = 2  # Create 2 companies for multi-company testing
            self.partner_count = 100
            self.product_category_count = 50
            self.product_template_count = 100
            self.lead_count = 100
            self.sale_order_count = 100
            self.purchase_order_count = 100
            self.invoice_count = 100
            self.user_count = 10
            self.payment_ratio = 0.6
        elif self.profile == 'medium':
            self.company_count = 3
            self.partner_count = 5000
            self.product_category_count = 100
            self.product_template_count = 500
            self.lead_count = 2000
            self.sale_order_count = 10000
            self.purchase_order_count = 5000
            self.invoice_count = 8000
            self.user_count = 20
            self.payment_ratio = 0.6
        elif self.profile == 'large':
            self.company_count = 5
            self.partner_count = 20000
            self.product_category_count = 200
            self.product_template_count = 1000
            self.lead_count = 10000
            self.sale_order_count = 50000
            self.purchase_order_count = 25000
            self.invoice_count = 40000
            self.user_count = 50
            self.payment_ratio = 0.6

    def action_run_population(self):
        """Main entry point - orchestrates all generators with error handling"""
        _logger.info("=" * 70)
        _logger.info("STARTING BULK DATA POPULATION")
        _logger.info("=" * 70)
        _logger.info(f"Starting bulk data population from wizard...")
        _logger.info(f"Profile: {self.profile}")

        overall_start = datetime.now()
        results = {}
        errors = []

        # Disable interfering cron jobs
        cron_states = utils.disable_cron_jobs(self.env, INTERFERING_CRONS)

        try:
            # Step 0: Generate Companies
            _logger.info("\n" + "=" * 70)
            _logger.info("STEP 0: Generating Companies")
            _logger.info("=" * 70)
            company_ids, error = company_generator.generate_companies(
                self.env,
                count=self.company_count
            )
            results['companies'] = len(company_ids)
            if error:
                errors.append(f"Companies: {error}")
                _logger.error(f"Company generation error (continuing): {error}")
            
            # Filter to only NEW companies (exclude "My Company" ID:1)
            # This ensures users/data are distributed across the generated companies
            new_company_ids = [cid for cid in company_ids if cid != 1]
            
            # If no new companies were generated, fall back to default company
            if not new_company_ids:
                new_company_ids = [self.env.company.id]
                _logger.info(f"No new companies generated, using default company {self.env.company.name}")
            else:
                _logger.info(f"Will distribute data across {len(new_company_ids)} new companies (excluding My Company)")

            # Step 1: Generate Sales Users
            _logger.info("\n" + "=" * 70)
            _logger.info("STEP 1: Generating Sales Users")
            _logger.info("=" * 70)
            user_ids, error = user_generator.generate_users(
                self.env,
                count=self.user_count,
                company_ids=new_company_ids
            )
            results['users'] = len(user_ids)
            if error:
                errors.append(f"Users: {error}")
                _logger.error(f"User generation error (continuing): {error}")

            # Step 2: Generate Partners
            _logger.info("\n" + "=" * 70)
            _logger.info("STEP 2: Generating Partners")
            _logger.info("=" * 70)
            partner_ids, error = partner_generator.generate_partners(
                self.env, 
                count=self.partner_count,
                company_ids=new_company_ids
            )
            results['partners'] = len(partner_ids)
            if error:
                errors.append(f"Partners: {error}")
                _logger.error(f"Partner generation error (continuing): {error}")

            # Step 3: Generate Product Categories
            _logger.info("\n" + "=" * 70)
            _logger.info("STEP 3: Generating Product Categories")
            _logger.info("=" * 70)
            category_ids, error = product_category_generator.generate_product_categories(
                self.env,
                count=self.product_category_count
            )
            results['product_categories'] = len(category_ids)
            if error:
                errors.append(f"Product Categories: {error}")
                _logger.error(f"Product category generation error (continuing): {error}")

            # Step 4: Generate Product Templates
            _logger.info("\n" + "=" * 70)
            _logger.info("STEP 4: Generating Product Templates")
            _logger.info("=" * 70)
            template_ids, error = product_template_generator.generate_product_templates(
                self.env,
                count=self.product_template_count,
                company_ids=new_company_ids  # Pass company_ids so products use only these companies' taxes
            )
            results['product_templates'] = len(template_ids)
            if error:
                errors.append(f"Product Templates: {error}")
                _logger.error(f"Product template generation error (continuing): {error}")

            # Step 5: Generate CRM Leads
            _logger.info("\n" + "=" * 70)
            _logger.info("STEP 5: Generating CRM Leads")
            _logger.info("=" * 70)
            lead_ids, error = crm_lead_generator.generate_crm_leads(
                self.env,
                count=self.lead_count,
                company_ids=new_company_ids
            )
            results['leads'] = len(lead_ids)
            if error:
                errors.append(f"CRM Leads: {error}")
                _logger.error(f"CRM lead generation error (continuing): {error}")

            # Step 6: Generate Sales Orders
            _logger.info("\n" + "=" * 70)
            _logger.info("STEP 6: Generating Sales Orders")
            _logger.info("=" * 70)
            order_ids, error = sales_order_generator.generate_sales_orders(
                self.env,
                count=self.sale_order_count,
                company_ids=new_company_ids
            )
            results['sales_orders'] = len(order_ids)
            if error:
                errors.append(f"Sales Orders: {error}")
                _logger.error(f"Sales order generation error (continuing): {error}")

            # Step 7: Generate Purchase Orders
            _logger.info("\n" + "=" * 70)
            _logger.info("STEP 7: Generating Purchase Orders")
            _logger.info("=" * 70)
            po_ids, error = purchase_order_generator.generate_purchase_orders(
                self.env,
                count=self.purchase_order_count,
                company_ids=new_company_ids
            )
            results['purchase_orders'] = len(po_ids)
            if error:
                errors.append(f"Purchase Orders: {error}")
                _logger.error(f"Purchase order generation error (continuing): {error}")

            # Step 8: Generate Invoices
            _logger.info("\n" + "=" * 70)
            _logger.info("STEP 8: Generating Invoices")
            _logger.info("=" * 70)
            invoice_ids, error = invoice_generator.generate_invoices(
                self.env,
                count=self.invoice_count
            )
            results['invoices'] = len(invoice_ids)
            if error:
                errors.append(f"Invoices: {error}")
                _logger.error(f"Invoice generation error (continuing): {error}")

            # Step 9: Generate Payments (after invoices are created)
            _logger.info("\n" + "=" * 70)
            _logger.info("STEP 9: Generating Payments")
            _logger.info("=" * 70)
            payment_ids, error = payment_generator.generate_payments(
                self.env,
                payment_ratio=self.payment_ratio
            )
            results['payments'] = len(payment_ids)
            if error:
                errors.append(f"Payments: {error}")
                _logger.error(f"Payment generation error (continuing): {error}")

        finally:
            # Always restore cron jobs
            utils.restore_cron_jobs(self.env, cron_states)

        # Summary
        elapsed = (datetime.now() - overall_start).total_seconds()
        _logger.info("\n" + "=" * 70)
        _logger.info("BULK DATA POPULATION COMPLETE")
        _logger.info("=" * 70)
        _logger.info(f"Total time: {int(elapsed//60)}m {int(elapsed%60)}s")
        _logger.info("\nResults:")
        for key, value in results.items():
            _logger.info(f"  {key}: {value:,}")

        if errors:
            _logger.warning("\nErrors encountered (modules continued):")
            for error in errors:
                _logger.warning(f"  - {error}")

        return {'type': 'ir.actions.act_window_close'}
