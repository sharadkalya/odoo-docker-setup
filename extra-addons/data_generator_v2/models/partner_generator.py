# -*- coding: utf-8 -*-

"""
Partner Generator
Generates test customers and suppliers for a specific company.
"""

import logging
from odoo import models, api

_logger = logging.getLogger(__name__)


class PartnerGenerator:
    """
    Helper class to generate partner (customer/supplier) data in batches.
    Maintains isolation per company.
    """
    
    def __init__(self, env, company):
        """
        Initialize generator.
        
        Args:
            env: Odoo environment
            company: res.company record to generate partners for
        """
        self.env = env
        self.company = company
        self.partner_model = env['res.partner'].sudo()
        
    def generate_partners(self, count=100, batch_size=50):
        """
        Generate customers and suppliers in batches.
        
        Args:
            count: Total number of partners to create (split 50/50 customers/suppliers)
            batch_size: Number of partners to create per batch
            
        Returns:
            dict: Summary with created partner IDs and counts
        """
        _logger.info("="*70)
        _logger.info(f"Generating {count} partners for company: {self.company.name}")
        _logger.info("="*70)
        
        try:
            # Split count between customers and suppliers
            customer_count = count // 2
            supplier_count = count - customer_count
            
            # Generate customers
            _logger.info(f"Creating {customer_count} customers...")
            customers = self._generate_batch(
                partner_type='customer',
                count=customer_count,
                batch_size=batch_size
            )
            _logger.info(f"✓ Created {len(customers)} customers")
            
            # Generate suppliers
            _logger.info(f"Creating {supplier_count} suppliers...")
            suppliers = self._generate_batch(
                partner_type='supplier',
                count=supplier_count,
                batch_size=batch_size
            )
            _logger.info(f"✓ Created {len(suppliers)} suppliers")
            
            _logger.info("="*70)
            _logger.info(f"Partner generation complete!")
            _logger.info(f"Total created: {len(customers) + len(suppliers)}")
            _logger.info("="*70)
            
            return {
                'customers': customers.ids,
                'suppliers': suppliers.ids,
                'customer_count': len(customers),
                'supplier_count': len(suppliers),
                'total_count': len(customers) + len(suppliers),
            }
            
        except Exception as e:
            _logger.error(f"Error generating partners: {e}", exc_info=True)
            raise
    
    def _generate_batch(self, partner_type, count, batch_size):
        """
        Generate partners in batches.
        
        Args:
            partner_type: 'customer' or 'supplier'
            count: Total number to create
            batch_size: Batch size
            
        Returns:
            recordset: Created partner records
        """
        created_partners = self.env['res.partner']
        remaining = count
        batch_num = 1
        
        while remaining > 0:
            current_batch_size = min(batch_size, remaining)
            
            _logger.info(f"  Batch {batch_num}: Creating {current_batch_size} {partner_type}s...")
            
            try:
                batch_partners = self._create_partner_batch(
                    partner_type=partner_type,
                    count=current_batch_size,
                    start_index=count - remaining + 1
                )
                
                created_partners |= batch_partners
                remaining -= current_batch_size
                batch_num += 1
                
            except Exception as e:
                _logger.error(f"Error in batch {batch_num}: {e}")
                raise
        
        return created_partners
    
    def _create_partner_batch(self, partner_type, count, start_index):
        """
        Create a single batch of partners.
        
        Args:
            partner_type: 'customer' or 'supplier'
            count: Number to create
            start_index: Starting index for naming
            
        Returns:
            recordset: Created partners
        """
        is_customer = partner_type == 'customer'
        prefix = "CUST" if is_customer else "SUPP"
        
        # Prepare batch data
        partner_vals_list = []
        for i in range(count):
            idx = start_index + i
            name = f"{self.company.name} - {prefix}{idx:04d}"
            
            vals = {
                'name': name,
                'company_id': self.company.id,
                'customer_rank': 1 if is_customer else 0,
                'supplier_rank': 0 if is_customer else 1,
                'email': f"{prefix.lower()}{idx:04d}@{self.company.name.lower().replace(' ', '')}.test",
                'phone': f"+1-555-{(1000 + idx):04d}",
                # Removed zip to avoid fiscal position auto-detection issues
                'country_id': self.company.country_id.id if self.company.country_id else False,
            }
            
            partner_vals_list.append(vals)
        
        # Batch create
        return self.partner_model.create(partner_vals_list)
