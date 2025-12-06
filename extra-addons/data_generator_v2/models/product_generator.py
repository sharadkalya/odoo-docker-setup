# -*- coding: utf-8 -*-

"""
Product Generator
Generates test products with company-specific tax assignment.
"""

import logging
from odoo import models, api

_logger = logging.getLogger(__name__)


class ProductGenerator:
    """
    Helper class to generate product data in batches.
    Products are assigned company-specific taxes automatically.
    """
    
    def __init__(self, env, company):
        """
        Initialize generator.
        
        Args:
            env: Odoo environment
            company: res.company record to generate products for
        """
        self.env = env
        self.company = company
        self.product_model = env['product.product'].sudo()
        self.template_model = env['product.template'].sudo()
        
    def generate_products(self, count=50, batch_size=25):
        """
        Generate products in batches with company-specific taxes.
        
        Args:
            count: Total number of products to create
            batch_size: Number of products to create per batch
            
        Returns:
            dict: Summary with created product IDs and counts
        """
        _logger.info("="*70)
        _logger.info(f"Generating {count} products for company: {self.company.name}")
        _logger.info("="*70)
        
        try:
            # Get company taxes
            sales_tax = self.env['account.tax'].sudo().search([
                ('company_id', '=', self.company.id),
                ('type_tax_use', '=', 'sale')
            ], limit=1)
            
            purchase_tax = self.env['account.tax'].sudo().search([
                ('company_id', '=', self.company.id),
                ('type_tax_use', '=', 'purchase')
            ], limit=1)
            
            if not sales_tax or not purchase_tax:
                raise Exception(f"Taxes not found for company {self.company.name}")
            
            _logger.info(f"Using sales tax: {sales_tax.name}")
            _logger.info(f"Using purchase tax: {purchase_tax.name}")
            
            # Generate products in batches
            _logger.info(f"Creating {count} products...")
            products = self._generate_batch(
                count=count,
                batch_size=batch_size,
                sales_tax=sales_tax,
                purchase_tax=purchase_tax
            )
            _logger.info(f"✓ Created {len(products)} products")
            
            _logger.info("="*70)
            _logger.info(f"Product generation complete!")
            _logger.info(f"Total created: {len(products)}")
            _logger.info("="*70)
            
            return {
                'products': products.ids,
                'product_count': len(products),
            }
            
        except Exception as e:
            _logger.error(f"Error generating products: {e}", exc_info=True)
            raise
    
    def _generate_batch(self, count, batch_size, sales_tax, purchase_tax):
        """
        Generate products in batches.
        
        Args:
            count: Total number to create
            batch_size: Batch size
            sales_tax: Sales tax record
            purchase_tax: Purchase tax record
            
        Returns:
            recordset: Created product.template records
        """
        created_products = self.env['product.template']
        remaining = count
        batch_num = 1
        
        while remaining > 0:
            current_batch_size = min(batch_size, remaining)
            
            _logger.info(f"  Batch {batch_num}: Creating {current_batch_size} products...")
            
            try:
                batch_products = self._create_product_batch(
                    count=current_batch_size,
                    start_index=count - remaining + 1,
                    sales_tax=sales_tax,
                    purchase_tax=purchase_tax
                )
                
                created_products |= batch_products
                remaining -= current_batch_size
                batch_num += 1
                
            except Exception as e:
                _logger.error(f"Error in batch {batch_num}: {e}")
                raise
        
        return created_products
    
    def _create_product_batch(self, count, start_index, sales_tax, purchase_tax):
        """
        Create a single batch of products.
        
        Args:
            count: Number to create
            start_index: Starting index for naming
            sales_tax: Sales tax record
            purchase_tax: Purchase tax record
            
        Returns:
            recordset: Created product.template records
        """
        # Prepare batch data
        product_vals_list = []
        for i in range(count):
            idx = start_index + i
            name = f"{self.company.name} - PROD{idx:04d}"
            
            vals = {
                'name': name,
                'default_code': f"PROD{idx:04d}",  # Internal reference
                'company_id': self.company.id,
                'type': 'consu',  # Consumable product (no stock tracking)
                'list_price': 100.0 + (idx * 10),  # Sale price
                'standard_price': 50.0 + (idx * 5),  # Cost
                'taxes_id': [(6, 0, [sales_tax.id])],  # Customer taxes
                'supplier_taxes_id': [(6, 0, [purchase_tax.id])],  # Vendor taxes
            }
            
            product_vals_list.append(vals)
        
        # Batch create
        return self.template_model.create(product_vals_list)
