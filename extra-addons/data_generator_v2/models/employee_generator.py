# -*- coding: utf-8 -*-

"""
Employee Generator
Generates test employees/users with salesperson access for the company.
"""

import logging
from odoo import models, api

_logger = logging.getLogger(__name__)


class EmployeeGenerator:
    """
    Helper class to generate employee/user data in batches.
    Creates users with sales access for realistic order distribution.
    """
    
    def __init__(self, env, company):
        """
        Initialize generator.
        
        Args:
            env: Odoo environment
            company: res.company record to generate employees for
        """
        self.env = env
        self.company = company
        self.user_model = env['res.users'].sudo()
        
    def generate_employees(self, count=5, batch_size=5):
        """
        Generate employees/users in batches.
        
        Args:
            count: Total number of employees to create
            batch_size: Number of employees to create per batch
            
        Returns:
            dict: Summary with created user IDs and counts
        """
        _logger.info("="*70)
        _logger.info(f"Generating {count} employees for company: {self.company.name}")
        _logger.info("="*70)
        
        try:
            # Generate employees
            _logger.info(f"Creating {count} salespeople...")
            employees = self._generate_batch(
                count=count,
                batch_size=batch_size
            )
            _logger.info(f"✓ Created {len(employees)} employees")
            
            _logger.info("="*70)
            _logger.info(f"Employee generation complete!")
            _logger.info(f"Total created: {len(employees)}")
            _logger.info("="*70)
            
            return {
                'employees': employees.ids,
                'employee_count': len(employees),
            }
            
        except Exception as e:
            _logger.error(f"Error generating employees: {e}", exc_info=True)
            raise
    
    def _generate_batch(self, count, batch_size):
        """
        Generate employees in batches.
        """
        created_employees = self.env['res.users']
        remaining = count
        batch_num = 1
        
        while remaining > 0:
            current_batch_size = min(batch_size, remaining)
            
            _logger.info(f"  Batch {batch_num}: Creating {current_batch_size} employees...")
            
            try:
                batch_employees = self._create_employee_batch(
                    count=current_batch_size,
                    start_index=count - remaining + 1
                )
                
                created_employees |= batch_employees
                remaining -= current_batch_size
                batch_num += 1
                
            except Exception as e:
                _logger.error(f"Error in batch {batch_num}: {e}")
                # Continue with next batch
                remaining -= current_batch_size
                batch_num += 1
        
        return created_employees
    
    def _create_employee_batch(self, count, start_index):
        """
        Create a single batch of employees.
        """
        user_vals_list = []
        
        # Get required groups for salespeople
        groups_to_add = []
        
        # Sales User group (required for sales access)
        sales_user_group = self.env.ref('sales_team.group_sale_salesman', raise_if_not_found=False)
        if sales_user_group:
            groups_to_add.append(sales_user_group.id)
        
        # Base user group (internal user)
        base_user_group = self.env.ref('base.group_user', raise_if_not_found=False)
        if base_user_group:
            groups_to_add.append(base_user_group.id)
        
        # Contact Creation group
        contact_group = self.env.ref('base.group_partner_manager', raise_if_not_found=False)
        if contact_group:
            groups_to_add.append(contact_group.id)
        
        for i in range(count):
            idx = start_index + i
            name = f"{self.company.name} - Sales{idx:02d}"
            login = f"sales{idx:02d}@{self.company.name.lower().replace(' ', '')}.test"
            
            vals = {
                'name': name,
                'login': login,
                'email': login,
                'password': 'sales123',  # Default password for testing
                'active': True,  # Make user active immediately
                'company_id': self.company.id,
                'company_ids': [(6, 0, [self.company.id])],
                'groups_id': [(6, 0, groups_to_add)],
            }
            
            user_vals_list.append(vals)
        
        # Batch create
        created_users = self.user_model.create(user_vals_list)
        
        _logger.info(f"Created {len(created_users)} users with groups: {groups_to_add}")
        
        return created_users
