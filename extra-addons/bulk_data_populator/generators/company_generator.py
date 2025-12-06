# -*- coding: utf-8 -*-
"""
Company (res.company) Generator
"""

import random
import logging
from datetime import datetime
from . import utils

_logger = logging.getLogger(__name__)


def _create_company_taxes(env, company):
    """
    Create tax infrastructure for a company by cloning taxes from base company
    This enables true multi-company sales orders with company-specific taxes
    """
    Tax = env['account.tax']
    TaxGroup = env['account.tax.group']
    
    # Get base company (My Company) - ID 1
    base_company_id = 1
    
    # Don't clone taxes for the base company itself
    if company.id == base_company_id:
        return True
    
    # Check if this company already has taxes
    existing_taxes = Tax.search([
        ('company_id', '=', company.id),
        ('type_tax_use', '=', 'sale')
    ])
    
    if existing_taxes:
        _logger.info(f"    Company {company.name} already has {len(existing_taxes)} taxes, skipping creation")
        return True
    
    # STEP 1: Clone tax groups first
    _logger.info(f"    Cloning tax groups from base company to {company.name}...")
    base_tax_groups = TaxGroup.search([
        ('company_id', '=', base_company_id)
    ])
    
    tax_group_map = {}  # Maps base tax group ID -> new tax group ID
    
    for base_group in base_tax_groups:
        try:
            new_group = TaxGroup.create({
                'name': base_group.name,
                'company_id': company.id,
                'country_id': base_group.country_id.id if base_group.country_id else False,
                'sequence': base_group.sequence,
            })
            tax_group_map[base_group.id] = new_group.id
        except Exception as e:
            _logger.warning(f"    Failed to clone tax group '{base_group.name}': {e}")
            continue
    
    _logger.info(f"    ✓ Cloned {len(tax_group_map)} tax groups")
    
    # STEP 2: Clone taxes with proper tax group references
    base_taxes = Tax.search([
        ('company_id', '=', base_company_id),
        ('type_tax_use', 'in', ['sale', 'purchase'])
    ])
    
    if not base_taxes:
        _logger.warning(f"    No taxes found in base company to clone")
        return False
    
    _logger.info(f"    Cloning {len(base_taxes)} taxes from base company to {company.name}...")
    
    cloned_count = 0
    failed_count = 0
    
    for base_tax in base_taxes:
        try:
            # Get the corresponding tax group for this company
            tax_group_id = False
            if base_tax.tax_group_id and base_tax.tax_group_id.id in tax_group_map:
                tax_group_id = tax_group_map[base_tax.tax_group_id.id]
            
            if not tax_group_id:
                _logger.warning(f"    Skipping tax '{base_tax.name}' - no tax group mapping")
                failed_count += 1
                continue
            
            # Create a copy of the tax for the new company
            tax_vals = {
                'name': base_tax.name,
                'amount': base_tax.amount,
                'amount_type': base_tax.amount_type,
                'type_tax_use': base_tax.type_tax_use,
                'company_id': company.id,
                'tax_group_id': tax_group_id,
                'description': base_tax.description or base_tax.name,
                'price_include': base_tax.price_include,
                'include_base_amount': base_tax.include_base_amount,
            }
            
            Tax.create(tax_vals)
            cloned_count += 1
            
        except Exception as e:
            _logger.warning(f"    Failed to clone tax '{base_tax.name}': {e}")
            failed_count += 1
            continue
    
    _logger.info(f"    ✓ Created {cloned_count} taxes for {company.name} ({failed_count} failed)")
    return cloned_count > 0


def _create_company_journals(env, company):
    """
    Create basic accounting journals for a company
    Required for invoice generation
    """
    Journal = env['account.journal']
    
    # Get base company (My Company) - ID 1
    base_company_id = 1
    
    # Don't create journals for the base company itself
    if company.id == base_company_id:
        return True
    
    # Check if this company already has journals
    existing_journals = Journal.search([
        ('company_id', '=', company.id),
        ('type', 'in', ['sale', 'purchase'])
    ])
    
    if existing_journals:
        _logger.info(f"    Company {company.name} already has {len(existing_journals)} journals, skipping creation")
        return True
    
    _logger.info(f"    Creating basic journals for {company.name}...")
    
    # Get journals from base company to clone
    base_journals = Journal.search([
        ('company_id', '=', base_company_id),
        ('type', 'in', ['sale', 'purchase', 'general', 'cash', 'bank'])
    ])
    
    if not base_journals:
        _logger.warning(f"    No journals found in base company to clone")
        return False
    
    created_count = 0
    failed_count = 0
    
    for base_journal in base_journals:
        try:
            # Create company-specific journal code to avoid duplicates
            # Journal codes must be unique globally (not just per company)
            company_prefix = f"C{company.id}"
            unique_code = f"{company_prefix}_{base_journal.code}"
            
            # Create journal for new company
            journal_vals = {
                'name': base_journal.name,
                'code': unique_code,
                'type': base_journal.type,
                'company_id': company.id,
                'currency_id': base_journal.currency_id.id if base_journal.currency_id else company.currency_id.id,
            }
            
            Journal.create(journal_vals)
            created_count += 1
            
        except Exception as e:
            _logger.warning(f"    Failed to clone journal '{base_journal.name}': {e}")
            failed_count += 1
            continue
    
    _logger.info(f"    ✓ Created {created_count} journals for {company.name} ({failed_count} failed)")
    return created_count > 0


def generate_companies(env, count=3):
    """
    Generate realistic companies with proper data
    
    Returns: (list of company IDs, error message if any)
    """
    # Cap companies at 5 maximum (realistic for multi-company scenarios)
    if count > 5:
        _logger.info(f"Capping company count from {count} to 5 (realistic limit)")
        count = 5
    
    if count <= 0:
        _logger.info("Skipping company generation (count=0)")
        return [], None
    
    Company = env['res.company']
    
    # Check how many companies already exist (excluding the default "My Company")
    existing_companies = Company.search([('id', '!=', 1)])  # Exclude default company
    existing_count = len(existing_companies)
    
    if existing_count >= count:
        _logger.info(f"Already have {existing_count} companies (target: {count}). Using existing companies.")
        return existing_companies.ids[:count], None
    
    # Calculate how many more we need to create
    needed = count - existing_count
    _logger.info(f"Found {existing_count} existing companies, need to create {needed} more (target: {count})")
    
    start_time = datetime.now()
    Partner = env['res.partner']
    Currency = env['res.currency']
    Country = env['res.country']
    
    # Get base currency and country
    base_currency = env.ref('base.USD', raise_if_not_found=False)
    if not base_currency:
        base_currency = Currency.search([('active', '=', True)], limit=1)
    
    us_country = env.ref('base.us', raise_if_not_found=False)
    if not us_country:
        us_country = Country.search([], limit=1)
    
    all_company_ids = []
    failed_count = 0
    
    # Company name templates
    company_names = [
        'TechVision Solutions', 'Global Trade Partners', 'Innovative Industries',
        'Pacific Enterprises', 'Summit Manufacturing', 'Nexus Technologies',
        'Apex Solutions Group', 'Horizon Business Systems', 'Prime Logistics',
        'Dynamic Commerce Corp', 'Enterprise Solutions Inc', 'Vertex Systems',
        'Quantum Industries', 'Pinnacle Trading Co', 'Fusion Technologies',
        'Elite Manufacturing', 'Strategic Partners LLC', 'United Enterprises',
        'Advance Solutions Group', 'Momentum Corporation', 'Vision Industries',
        'Premier Trading Company', 'Synergy Business Systems', 'Optimal Solutions',
        'Genesis Technologies', 'Titan Enterprises', 'Zenith Industries',
        'Phoenix Solutions', 'Sterling Corporation', 'Nova Technologies',
        'Atlas Business Group', 'Sigma Industries', 'Omega Solutions',
        'Delta Technologies', 'Alpha Enterprises', 'Beta Manufacturing',
        'Gamma Trading Co', 'Epsilon Systems', 'Theta Solutions',
        'Lambda Industries', 'Kappa Technologies', 'Rho Enterprises',
        'Tau Manufacturing', 'Upsilon Trading', 'Omega Business Systems',
        'Zeta Solutions Group', 'Eta Technologies', 'Iota Industries',
        'Nu Corporation', 'Xi Enterprises', 'Omicron Solutions'
    ]
    
    # Company suffixes for variation
    suffixes = ['Inc', 'LLC', 'Corp', 'Ltd', 'Co', 'Group', 'Systems', 'Solutions']
    
    # Industry types for realistic company profiles
    industries = [
        'Technology', 'Manufacturing', 'Retail', 'Wholesale', 'Consulting',
        'Healthcare', 'Finance', 'Real Estate', 'Construction', 'Transportation',
        'Food & Beverage', 'Education', 'Entertainment', 'Energy', 'Telecommunications'
    ]
    
    for i in range(needed):  # Only create the needed count
        progress = utils.get_progress_string(i, needed, start_time)
        _logger.info(f"{progress} Creating company {existing_count + i + 1}/{count}...")
        
        try:
            # Generate company data
            base_name = random.choice(company_names) if i < len(company_names) else f"Company {i+1}"
            suffix = random.choice(suffixes) if random.random() < 0.7 else ''
            company_name = f"{base_name} {suffix}".strip() if suffix else base_name
            
            # Generate realistic company info
            industry = random.choice(industries)
            email_domain = company_name.lower().replace(' ', '').replace(',', '')[:20]
            
            # Create partner first (required for company)
            partner_vals = {
                'name': company_name,
                'is_company': True,
                'email': f'info@{email_domain}.com',
                'phone': utils.generate_phone(),
                'website': f'https://www.{email_domain}.com',
                'street': f"{random.randint(100, 9999)} {random.choice(utils.STREETS)}",
                'street2': f'Suite {random.randint(100, 999)}' if random.random() < 0.3 else False,
                'city': random.choice(utils.CITIES),
                'zip': f"{random.randint(10000, 99999)}",
                'country_id': us_country.id,
                'comment': f'Industry: {industry}',
                'tz': 'America/New_York',
            }
            
            partner = Partner.create(partner_vals)
            
            # Create company
            company_vals = {
                'name': company_name,
                'partner_id': partner.id,
                'currency_id': base_currency.id,
                'email': partner.email,
                'phone': partner.phone,
                'website': partner.website,
                'vat': f'US{random.randint(100000000, 999999999)}' if random.random() < 0.8 else False,
                'company_registry': f'REG-{random.randint(100000, 999999)}' if random.random() < 0.6 else False,
            }
            
            company = Company.create(company_vals)
            all_company_ids.append(company.id)
            
            # Create basic taxes for this company
            _create_company_taxes(env, company)
            
            # Create basic accounting journals for this company
            _create_company_journals(env, company)
            
            env.cr.commit()
            _logger.info(f"✓ Created company: {company_name}")
            
        except Exception as e:
            _logger.error(f"Failed to create company {existing_count + i + 1}: {e}. Continuing...")
            failed_count += 1
            try:
                env.cr.rollback()
            except:
                pass
    
    # Combine existing and newly created companies
    all_company_ids = existing_companies.ids + all_company_ids
    
    # Update timestamps only for newly created records
    if len(all_company_ids) > existing_count:
        new_company_ids = all_company_ids[existing_count:]
        utils.update_timestamps_sql(env, 'res.company', new_company_ids, days_back=730)  # 2 years back
    
    error_msg = f"{failed_count} companies failed" if failed_count > 0 else None
    total_created = len(all_company_ids) - existing_count
    _logger.info(f"✓ Total companies: {len(all_company_ids)} (created {total_created}, {failed_count} failed)")
    return all_company_ids[:count], error_msg  # Return only the requested count
