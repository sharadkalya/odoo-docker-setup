# -*- coding: utf-8 -*-
"""
Partner (Customer/Supplier) Generator
"""

import random
import logging
from datetime import datetime
from . import utils

_logger = logging.getLogger(__name__)


def generate_partners(env, count=100, customer_ratio=0.7, supplier_ratio=0.3, company_ids=None):
    """
    Generate partners (customers and suppliers) with realistic data
    
    Args:
        company_ids: Optional list of company IDs to distribute partners across
    
    Returns: (list of partner IDs, error message if any)
    """
    if count <= 0:
        _logger.info("Skipping partner generation (count=0)")
        return [], None
    
    # Get available companies for distribution
    if company_ids:
        _logger.info(f"Distributing partners across {len(company_ids)} companies")
    else:
        # Fall back to default company if none provided
        company_ids = [env.company.id]
    
    _logger.info(f"Starting generation of {count:,} partners...")
    _logger.info(f"Customer ratio: {customer_ratio:.0%}, Supplier ratio: {supplier_ratio:.0%}")
    
    start_time = datetime.now()
    Partner = env['res.partner']
    all_partner_ids = []
    failed_batches = 0
    
    batch_size = min(utils.PARTNER_BATCH_SIZE, count)
    
    for i in range(0, count, batch_size):
        batch_count = min(batch_size, count - i)
        progress = utils.get_progress_string(i, count, start_time)
        _logger.info(f"{progress} Creating partners...")
        
        try:
            batch_partners = []
            for j in range(batch_count):
                # Determine type and segment
                rand = random.random()
                is_customer = rand < customer_ratio
                is_supplier = (not is_customer) or (rand < (customer_ratio + supplier_ratio))
                
                segment = _assign_segment() if is_customer else None
                
                # Note: not passing company_id - partners are shared across all companies
                partner_data = _generate_partner_data(env, is_customer, is_supplier, segment)
                batch_partners.append(partner_data)
            
            # Create batch
            partners = Partner.create(batch_partners)
            all_partner_ids.extend(partners.ids)
            env.cr.commit()
            
        except Exception as e:
            _logger.error(f"Batch {i//batch_size + 1} failed: {e}. Continuing with next batch...")
            failed_batches += 1
            try:
                env.cr.rollback()
            except:
                pass
    
    # Update timestamps for successfully created records (0-180 days)
    if all_partner_ids:
        utils.update_timestamps_sql(env, 'res.partner', all_partner_ids, days_back=180)
    
    # Check if exceeds UI limits
    total_partners = Partner.search_count([])
    if total_partners > utils.MAX_ACTIVE_PARTNERS:
        _logger.warning(f"Total partners ({total_partners:,}) exceeds recommended limit ({utils.MAX_ACTIVE_PARTNERS:,})")
    
    error_msg = f"{failed_batches} batches failed" if failed_batches > 0 else None
    _logger.info(f"✓ Generated {len(all_partner_ids):,} partners ({failed_batches} batches failed)")
    return all_partner_ids, error_msg


def _generate_partner_data(env, is_customer=True, is_supplier=False, segment=None):
    """Generate realistic partner data (shared across all companies)"""
    is_company = random.choice([True, False])
    first_name = random.choice(utils.FIRST_NAMES)
    last_name = random.choice(utils.LAST_NAMES)
    
    if is_company:
        company_info = random.choice(utils.COMPANIES)
        company_name = company_info[0] if isinstance(company_info, tuple) else company_info
        name = company_name
    else:
        name = f"{first_name} {last_name}"
        company_name = None
    
    data = {
        'name': name,
        'email': utils.generate_email(first_name, last_name, company_name),
        'phone': utils.generate_phone(),
        'street': f"{random.randint(1, 9999)} {random.choice(utils.STREETS)}",
        'city': random.choice(utils.CITIES),
        'zip': f"{random.randint(10000, 99999)}",
        'country_id': env.ref('base.us').id,
        'is_company': is_company,
        'tz': 'UTC',  # Use UTC to avoid timezone issues
        'comment': f'Customer segment: {segment}' if segment else '',
    }
    
    # Don't set company_id on partners - keep them shared across all companies
    # This allows any company to create leads/orders with these partners
    # If company_id is set, Odoo enforces that leads/orders must be from same company
    
    if is_customer:
        data['customer_rank'] = 1
    if is_supplier:
        data['supplier_rank'] = 1
        
    return data


def _assign_segment():
    """Assign a customer segment based on weighted distribution"""
    rand = random.random()
    cumulative = 0
    for segment, config in utils.CUSTOMER_SEGMENTS.items():
        cumulative += config['weight']
        if rand <= cumulative:
            return segment
    return 'small'
