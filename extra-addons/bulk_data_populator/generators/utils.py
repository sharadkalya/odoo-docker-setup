# -*- coding: utf-8 -*-
"""
Utility functions and constants for bulk data generation
"""

import random
import logging
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)

# Batch size constants
PARTNER_BATCH_SIZE = 1000
LEAD_BATCH_SIZE = 800
SALE_ORDER_BATCH_SIZE = 500
PURCHASE_ORDER_BATCH_SIZE = 500
INVOICE_BATCH_SIZE = 600
PRODUCT_BATCH_SIZE = 100
PRODUCT_CATEGORY_BATCH_SIZE = 50

# UI Performance limits
MAX_ACTIVE_LEADS = 500
MAX_ACTIVE_PARTNERS = 10000
MAX_ACTIVE_ORDERS = 2000
MAX_ACTIVE_INVOICES = 1000

# Sample data pools
FIRST_NAMES = [
    'James', 'Mary', 'John', 'Patricia', 'Robert', 'Jennifer', 'Michael', 'Linda',
    'William', 'Barbara', 'David', 'Elizabeth', 'Richard', 'Susan', 'Joseph', 'Jessica',
    'Thomas', 'Sarah', 'Charles', 'Karen', 'Christopher', 'Nancy', 'Daniel', 'Lisa',
    'Matthew', 'Betty', 'Anthony', 'Margaret', 'Mark', 'Sandra', 'Donald', 'Ashley',
    'Steven', 'Kimberly', 'Paul', 'Emily', 'Andrew', 'Donna', 'Joshua', 'Michelle',
    'Kenneth', 'Dorothy', 'Kevin', 'Carol', 'Brian', 'Amanda', 'George', 'Melissa',
    'Edward', 'Deborah', 'Ronald', 'Stephanie', 'Timothy', 'Rebecca', 'Jason', 'Sharon',
    'Jeffrey', 'Laura', 'Ryan', 'Cynthia', 'Jacob', 'Kathleen', 'Gary', 'Amy',
]

LAST_NAMES = [
    'Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis',
    'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas',
    'Taylor', 'Moore', 'Jackson', 'Martin', 'Lee', 'Perez', 'Thompson', 'White',
    'Harris', 'Sanchez', 'Clark', 'Ramirez', 'Lewis', 'Robinson', 'Walker', 'Young',
]

COMPANIES = [
    ('Tech Solutions Inc', 'Technology'), ('Global Industries LLC', 'Manufacturing'),
    ('Innovative Systems Corp', 'Technology'), ('Prime Enterprises Ltd', 'Retail'),
    ('Advanced Technologies Group', 'Technology'), ('Dynamic Corporation', 'Services'),
]

CITIES = [
    'New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia',
    'San Antonio', 'San Diego', 'Dallas', 'San Jose', 'Austin', 'Jacksonville',
]

STREETS = [
    'Main Street', 'Oak Avenue', 'Park Road', 'Maple Drive', 'Cedar Lane',
    'Washington Boulevard', 'Lake Street', 'Hill Road', 'Elm Street', 'Forest Avenue',
]

# Customer segmentation
CUSTOMER_SEGMENTS = {
    'small': {'weight': 0.6, 'order_frequency': 0.1, 'avg_order_value': (100, 500)},
    'medium': {'weight': 0.3, 'order_frequency': 0.3, 'avg_order_value': (500, 2000)},
    'large': {'weight': 0.1, 'order_frequency': 0.6, 'avg_order_value': (2000, 10000)},
}


def get_progress_string(current, total, start_time):
    """Generate progress string with ETA"""
    elapsed = (datetime.now() - start_time).total_seconds()
    if current > 0:
        rate = current / elapsed
        remaining = (total - current) / rate if rate > 0 else 0
        eta_str = f", ETA: {int(remaining//60)}m {int(remaining%60)}s"
    else:
        eta_str = ""
    return f"[{current}/{total}] {current*100//total if total > 0 else 0}%{eta_str}"


def random_date_within(days_back=365):
    """Generate a random date within the past N days"""
    random_days = random.randint(0, days_back)
    random_hours = random.randint(0, 23)
    random_minutes = random.randint(0, 59)
    base_date = datetime.now() - timedelta(days=random_days, hours=random_hours, minutes=random_minutes)
    return base_date


def generate_email(first_name, last_name, company_name=None):
    """Generate a realistic email address"""
    domains = ['example.com', 'test.com', 'demo.com', 'sample.com', 'mail.com']
    separators = ['.', '_', '']
    separator = random.choice(separators)
    
    if company_name and random.random() < 0.3:
        domain = company_name.lower().replace(' ', '').replace(',', '')[:15] + '.com'
    else:
        domain = random.choice(domains)
    
    return f"{first_name.lower()}{separator}{last_name.lower()}@{domain}"


def generate_phone():
    """Generate a realistic phone number"""
    country_codes = ['+1', '+44', '+91']
    country_code = random.choice(country_codes)
    
    if country_code == '+1':
        area_code = random.randint(200, 999)
        exchange = random.randint(200, 999)
        number = random.randint(1000, 9999)
        return f"{country_code}-{area_code}-{exchange}-{number}"
    else:
        number = ''.join([str(random.randint(0, 9)) for _ in range(9)])
        return f"{country_code}-{number}"


def update_timestamps_sql(env, model_name, record_ids, days_back=365):
    """Update create_date and write_date using SQL to spread dates realistically"""
    if not record_ids:
        return
    
    _logger.info(f"Updating timestamps for {len(record_ids)} {model_name} records...")
    
    table_name = env[model_name]._table
    
    # Force UTC to avoid timezone issues
    env.cr.execute("SET TIME ZONE 'UTC'")
    
    # Update in chunks
    chunk_size = 10000
    for i in range(0, len(record_ids), chunk_size):
        chunk_ids = record_ids[i:i+chunk_size]
        
        for record_id in chunk_ids:
            random_date = random_date_within(days_back)
            write_date = random_date + timedelta(hours=random.randint(0, 72))
            
            env.cr.execute(f"""
                UPDATE {table_name}
                SET create_date = %s, write_date = %s
                WHERE id = %s
            """, (random_date, write_date, record_id))
        
        env.cr.commit()
    
    _logger.info(f"✓ Timestamps updated for {model_name}")


def update_sale_order_line_timestamps_sql(env, line_ids, days_back=180):
    """
    Update sale.order.line timestamps to match their parent order's dates
    This ensures relational integrity where lines are created with/after the order
    """
    if not line_ids:
        return
    
    _logger.info(f"Updating timestamps for {len(line_ids)} sale.order.line records...")
    
    # Force UTC to avoid timezone issues
    env.cr.execute("SET TIME ZONE 'UTC'")
    
    # Update line dates to be same as or slightly after order dates
    chunk_size = 10000
    for i in range(0, len(line_ids), chunk_size):
        chunk_ids = line_ids[i:i+chunk_size]
        
        for line_id in chunk_ids:
            # Get parent order's create_date
            env.cr.execute("""
                SELECT so.create_date 
                FROM sale_order so
                INNER JOIN sale_order_line sol ON sol.order_id = so.id
                WHERE sol.id = %s
            """, (line_id,))
            
            result = env.cr.fetchone()
            if result:
                order_date = result[0]
                # Line created same time or up to 1 hour after order
                line_create_minutes = random.randint(0, 60)
                line_create_date = order_date + timedelta(minutes=line_create_minutes)
                line_write_date = line_create_date + timedelta(hours=random.randint(0, 48))
                
                env.cr.execute("""
                    UPDATE sale_order_line
                    SET create_date = %s, write_date = %s
                    WHERE id = %s
                """, (line_create_date, line_write_date, line_id))
        
        env.cr.commit()
    
    _logger.info(f"✓ Timestamps updated for sale.order.line")


def archive_old_records(env, model_name, max_active, order_field='create_date'):
    """Archive old records to keep active count within UI performance limits"""
    Model = env[model_name]
    
    active_count = Model.search_count([])
    
    if active_count > max_active:
        excess = active_count - max_active
        _logger.info(f"Auto-archiving {excess} old {model_name} records (keeping {max_active} active)...")
        
        records_to_archive = Model.search(
            [],
            order=f'{order_field} asc',
            limit=excess
        )
        
        batch_size = 500
        for i in range(0, len(records_to_archive), batch_size):
            batch = records_to_archive[i:i+batch_size]
            batch.write({'active': False})
            env.cr.commit()
        
        _logger.info(f"✓ Archived {len(records_to_archive)} {model_name} records")


def disable_cron_jobs(env, cron_names):
    """Disable specified cron jobs and return their original state"""
    _logger.info(f"Disabling {len(cron_names)} interfering cron jobs...")
    Cron = env['ir.cron']
    original_states = {}
    
    for name_pattern in cron_names:
        crons = Cron.search([('name', 'ilike', name_pattern)])
        for cron in crons:
            original_states[cron.id] = cron.active
            if cron.active:
                cron.write({'active': False})
                _logger.info(f"  Disabled: {cron.name}")
    
    env.cr.commit()
    return original_states


def restore_cron_jobs(env, original_states):
    """Restore cron jobs to their original state"""
    if not original_states:
        return
    
    _logger.info("Restoring cron jobs to original state...")
    Cron = env['ir.cron']
    
    for cron_id, was_active in original_states.items():
        cron = Cron.browse(cron_id)
        if cron.exists() and cron.active != was_active:
            cron.write({'active': was_active})
            _logger.info(f"  Restored: {cron.name}")
    
    env.cr.commit()
