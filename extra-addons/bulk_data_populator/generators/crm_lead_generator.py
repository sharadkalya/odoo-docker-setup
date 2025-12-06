# -*- coding: utf-8 -*-
"""
CRM Lead Generator
"""

import random
import logging
from datetime import datetime
from . import utils

_logger = logging.getLogger(__name__)

LEAD_NAMES = [
    'Website Inquiry', 'Email Campaign Response', 'Trade Show Lead', 'Referral from Partner',
    'Cold Call Follow-up', 'Product Demo Request', 'Pricing Request', 'Technical Consultation',
    'Upgrade Interest', 'New Project Inquiry', 'Partnership Opportunity', 'Reseller Interest',
]


def generate_crm_leads(env, count=100, company_ids=None):
    """
    Generate CRM leads with realistic data
    
    Args:
        company_ids: Optional list of company IDs to distribute leads across
    
    Returns: (list of lead IDs, error message if any)
    """
    if count <= 0:
        _logger.info("Skipping CRM lead generation (count=0)")
        return [], None
    
    # Get available companies for distribution
    if company_ids:
        _logger.info(f"Distributing CRM leads across {len(company_ids)} companies")
    else:
        # Fall back to default company if none provided
        company_ids = [env.company.id]
    
    _logger.info(f"Starting generation of {count:,} CRM leads...")
    
    start_time = datetime.now()
    Lead = env['crm.lead']
    Partner = env['res.partner']
    
    # Get customers for linking
    customers = Partner.search([('customer_rank', '>', 0)], limit=1000)
    if not customers:
        return [], "No customers found - generate partners first"
    
    # Create sales teams
    sales_teams = _ensure_sales_teams(env)
    
    all_lead_ids = []
    failed_batches = 0
    batch_size = min(utils.LEAD_BATCH_SIZE, count)
    
    for i in range(0, count, batch_size):
        batch_count = min(batch_size, count - i)
        progress = utils.get_progress_string(i, count, start_time)
        _logger.info(f"{progress} Creating CRM leads...")
        
        try:
            batch_leads = []
            for j in range(batch_count):
                # Randomly assign company from available companies
                company_id = random.choice(company_ids)
                
                lead_data = _generate_lead_data(env, customers, sales_teams, company_id)
                batch_leads.append(lead_data)
            
            # Create batch
            leads = Lead.create(batch_leads)
            all_lead_ids.extend(leads.ids)
            env.cr.commit()
            
        except Exception as e:
            _logger.error(f"Batch {i//batch_size + 1} failed: {e}. Continuing with next batch...")
            failed_batches += 1
            try:
                env.cr.rollback()
            except:
                pass
    
    # Update timestamps for successfully created records (0-180 days)
    if all_lead_ids:
        utils.update_timestamps_sql(env, 'crm.lead', all_lead_ids, days_back=180)
        
        # Auto-archive old leads
        utils.archive_old_records(env, 'crm.lead', utils.MAX_ACTIVE_LEADS, 'create_date')
    
    error_msg = f"{failed_batches} batches failed" if failed_batches > 0 else None
    _logger.info(f"✓ Generated {len(all_lead_ids):,} CRM leads ({failed_batches} batches failed)")
    return all_lead_ids, error_msg


def _generate_lead_data(env, customers, sales_teams, company_id=None):
    """Generate realistic lead data"""
    partner = random.choice(customers)
    
    # 60% leads, 40% opportunities
    lead_type = 'lead' if random.random() < 0.6 else 'opportunity'
    
    data = {
        'name': random.choice(LEAD_NAMES),
        'partner_id': partner.id,
        'email_from': partner.email,
        'phone': partner.phone,
        'type': lead_type,
        'team_id': random.choice(sales_teams).id if sales_teams else False,
        'user_id': env.ref('base.user_admin').id,
        'expected_revenue': random.uniform(1000, 50000) if lead_type == 'opportunity' else 0,
        'probability': random.choice([10, 25, 50, 75, 90]) if lead_type == 'opportunity' else 10,
        'priority': random.choice(['0', '1', '2', '3']),
        'description': f'Generated lead for {partner.name}',
    }
    
    # Add company_id if provided
    if company_id:
        data['company_id'] = company_id
    
    return data


def _ensure_sales_teams(env):
    """Create or get sales teams"""
    Team = env['crm.team']
    teams = Team.search([])
    
    if not teams:
        _logger.info("Creating sales teams...")
        team_names = ['Direct Sales', 'Channel Sales', 'Enterprise Sales']
        teams = Team.create([{'name': name} for name in team_names])
        env.cr.commit()
    
    return teams
