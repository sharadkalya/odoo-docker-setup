# -*- coding: utf-8 -*-
"""
Product Category Generator
"""

import random
import logging
from datetime import datetime
from . import utils

_logger = logging.getLogger(__name__)


def generate_product_categories(env, count=50):
    """
    Generate product categories with hierarchical structure
    
    Returns: (list of category IDs, error message if any)
    """
    if count <= 0:
        _logger.info("Skipping product category generation (count=0)")
        return [], None
    
    _logger.info(f"Starting generation of {count:,} product categories...")
    
    start_time = datetime.now()
    Category = env['product.category']
    all_category_ids = []
    failed_batches = 0
    
    # Define realistic category hierarchy
    parent_categories = [
        'Electronics', 'Office Supplies', 'Furniture', 'Services', 
        'Software', 'Hardware', 'Clothing', 'Food & Beverages',
        'Books & Media', 'Sports & Outdoors', 'Home & Garden', 'Automotive'
    ]
    
    subcategories = {
        'Electronics': ['Computers', 'Mobile Devices', 'Audio Equipment', 'Cameras', 'Accessories'],
        'Office Supplies': ['Stationery', 'Paper Products', 'Writing Instruments', 'Filing & Storage', 'Desk Accessories'],
        'Furniture': ['Office Chairs', 'Desks', 'Storage Units', 'Tables', 'Seating'],
        'Services': ['Consulting', 'Training', 'Support', 'Maintenance', 'Installation'],
        'Software': ['Productivity', 'Security', 'Development Tools', 'Design Software', 'Enterprise'],
        'Hardware': ['Networking', 'Storage', 'Components', 'Peripherals', 'Tools'],
        'Clothing': ['Business Attire', 'Casual Wear', 'Safety Gear', 'Uniforms', 'Accessories'],
        'Food & Beverages': ['Snacks', 'Beverages', 'Catering', 'Supplies', 'Equipment'],
        'Books & Media': ['Business Books', 'Training Materials', 'Magazines', 'Digital Media', 'Reference'],
        'Sports & Outdoors': ['Fitness Equipment', 'Outdoor Gear', 'Team Sports', 'Recreation', 'Wellness'],
        'Home & Garden': ['Decor', 'Plants', 'Tools', 'Cleaning', 'Maintenance'],
        'Automotive': ['Parts', 'Accessories', 'Maintenance', 'Tools', 'Electronics']
    }
    
    batch_size = min(utils.PRODUCT_BATCH_SIZE, count)
    
    try:
        # First, create parent categories
        _logger.info(f"Creating {len(parent_categories)} parent categories...")
        parent_category_data = []
        for name in parent_categories:
            parent_category_data.append({
                'name': name,
                'parent_id': False,
            })
        
        parents = Category.create(parent_category_data)
        all_category_ids.extend(parents.ids)
        env.cr.commit()
        _logger.info(f"✓ Created {len(parents)} parent categories")
        
        # Then create subcategories
        remaining_count = count - len(parents)
        if remaining_count > 0:
            _logger.info(f"Creating {remaining_count} subcategories...")
            
            subcategory_data = []
            for parent_cat in parents:
                if parent_cat.name in subcategories:
                    subs = subcategories[parent_cat.name]
                    for sub_name in subs:
                        if len(subcategory_data) >= remaining_count:
                            break
                        subcategory_data.append({
                            'name': sub_name,
                            'parent_id': parent_cat.id,
                        })
                
                if len(subcategory_data) >= remaining_count:
                    break
            
            # Create subcategories in batches
            for i in range(0, len(subcategory_data), batch_size):
                batch = subcategory_data[i:i+batch_size]
                progress = utils.get_progress_string(i, len(subcategory_data), start_time)
                _logger.info(f"{progress} Creating subcategories...")
                
                try:
                    subs = Category.create(batch)
                    all_category_ids.extend(subs.ids)
                    env.cr.commit()
                except Exception as e:
                    _logger.error(f"Batch {i//batch_size + 1} failed: {e}. Continuing with next batch...")
                    failed_batches += 1
                    try:
                        env.cr.rollback()
                    except:
                        pass
            
            _logger.info(f"✓ Created {len(subcategory_data)} subcategories")
        
    except Exception as e:
        _logger.error(f"Category generation failed: {e}")
        return all_category_ids, str(e)
    
    # Update timestamps for successfully created records
    if all_category_ids:
        utils.update_timestamps_sql(env, 'product.category', all_category_ids, days_back=365)
    
    error_msg = f"{failed_batches} batches failed" if failed_batches > 0 else None
    _logger.info(f"✓ Generated {len(all_category_ids):,} product categories ({failed_batches} batches failed)")
    return all_category_ids, error_msg
