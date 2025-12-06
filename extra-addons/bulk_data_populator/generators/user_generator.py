"""Generate additional Odoo users for testing"""
import logging
from . import utils

_logger = logging.getLogger(__name__)


def generate_users(env, count=10, company_ids=None):
    """
    Generate additional sales users (SIMPLE VERSION - for test data only)
    
    Args:
        env: Odoo environment
        count: Number of users to create
        company_ids: Optional list of company IDs to distribute users across
        
    Returns:
        tuple: (list of user IDs, error message or None)
    """
    if not company_ids:
        company_ids = [env.company.id]

    _logger.info(f"Creating {count} sales users across {len(company_ids)} companies...")
    
    User = env['res.users']
    user_ids = []
    failed_count = 0
    
    # Pre-fetch group IDs once (not on every iteration)
    try:
        group_user = env.ref('base.group_user')
        group_salesman = env.ref('sales_team.group_sale_salesman')
        groups = [group_user.id, group_salesman.id]
    except:
        groups = []
    
    first_names = ['John', 'Jane', 'Michael', 'Sarah', 'David', 'Emily', 'Robert', 'Lisa', 'James', 'Maria']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez']
    
    for i in range(count):
        try:
            first_name = first_names[i % len(first_names)]
            last_name = last_names[i % len(last_names)]
            name = f"{first_name} {last_name}"
            login = f"{first_name.lower()}.{last_name.lower()}.{i}@company.com"  # Unique login with index
            
            # Simple round-robin company assignment
            assigned_company_id = company_ids[i % len(company_ids)]
            
            user_data = {
                'name': name,
                'login': login,
                'password': 'password123',
                'company_id': assigned_company_id,
                'company_ids': [(6, 0, [assigned_company_id])],  # Single company
                'groups_id': [(6, 0, groups)],
            }
            
            user = User.create(user_data)
            user_ids.append(user.id)
            
        except Exception as e:
            failed_count += 1
            _logger.warning(f"Failed to create user {i+1}: {e}")
            # Rollback the failed transaction
            try:
                env.cr.rollback()
            except:
                pass
            continue
    
    # Only commit if we have successful users
    if user_ids:
        try:
            env.cr.commit()
        except Exception as e:
            _logger.error(f"Failed to commit users: {e}")
            try:
                env.cr.rollback()
            except:
                pass
    
    _logger.info(f"✓ Created {len(user_ids)} sales users (round-robin across companies)")
    
    error_msg = f"{failed_count} users failed" if failed_count > 0 else None
    return user_ids, error_msg
