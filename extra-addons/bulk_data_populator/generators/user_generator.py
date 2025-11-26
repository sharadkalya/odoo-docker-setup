"""Generate additional Odoo users for testing"""
import logging
from . import utils

_logger = logging.getLogger(__name__)


def generate_users(env, count=10):
    """
    Generate additional sales users
    
    Args:
        env: Odoo environment
        count: Number of users to create
        
    Returns:
        tuple: (list of user IDs, error message or None)
    """
    User = env['res.users']
    
    # Check if we already have enough users
    existing_users = User.search([('share', '=', False), ('active', '=', True)])
    if len(existing_users) >= count:
        _logger.info(f"Already have {len(existing_users)} users, skipping user generation")
        return existing_users.ids, None
    
    _logger.info(f"Creating {count} sales users...")
    
    user_ids = []
    failed_count = 0
    
    first_names = ['John', 'Jane', 'Michael', 'Sarah', 'David', 'Emily', 'Robert', 'Lisa', 'James', 'Maria',
                   'William', 'Jennifer', 'Richard', 'Linda', 'Thomas', 'Patricia', 'Charles', 'Jessica']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 
                  'Martinez', 'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore']
    
    for i in range(count):
        try:
            first_name = first_names[i % len(first_names)]
            last_name = last_names[i % len(last_names)]
            name = f"{first_name} {last_name}"
            login = f"{first_name.lower()}.{last_name.lower()}@company.com"
            
            # Check if user already exists
            existing = User.search([('login', '=', login)], limit=1)
            if existing:
                user_ids.append(existing.id)
                continue
            
            user_data = {
                'name': name,
                'login': login,
                'password': 'password123',  # Simple password for testing
                'groups_id': [(6, 0, [
                    env.ref('base.group_user').id,
                    env.ref('sales_team.group_sale_salesman').id,
                ])],
            }
            
            user = User.create(user_data)
            user_ids.append(user.id)
            
        except Exception as e:
            failed_count += 1
            _logger.warning(f"Failed to create user {i+1}: {e}")
            continue
    
    env.cr.commit()
    
    _logger.info(f"✓ Created {len(user_ids)} sales users")
    
    error_msg = f"{failed_count} users failed" if failed_count > 0 else None
    return user_ids, error_msg
