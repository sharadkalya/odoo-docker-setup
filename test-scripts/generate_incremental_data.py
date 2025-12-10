#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Incremental Data Generator for Odoo 17
Updates existing records and adds new ones to simulate business progression
"""

import csv
import random
import os
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()

# Configuration
OUTPUT_DIR = "/tmp/odoo_csv_data"
INCREMENTAL_OUTPUT_DIR = "/tmp/odoo_csv_data_incremental"
os.makedirs(INCREMENTAL_OUTPUT_DIR, exist_ok=True)

# Fixed reasonable numbers for updates and inserts
UPDATES = {
    'invoices': 50,
    'crm_leads': 30,
    'payments': 20,
    'contacts': 15,
}

INSERTS = {
    'contacts': 10,
    'crm_leads': 20,
    'sales_orders': 10,
    'invoices': 15,
}


def read_existing_csv(filename):
    """Read existing CSV file and return headers and data"""
    filepath = os.path.join(OUTPUT_DIR, filename)
    if not os.path.exists(filepath):
        print(f"⚠️  File not found: {filepath}")
        return None, []
    
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        headers = next(reader)
        data = list(reader)
    
    return headers, data


def get_max_id(data, id_prefix):
    """Extract maximum ID number from existing data"""
    max_id = 0
    for row in data:
        if row and row[0].startswith(id_prefix):
            try:
                num = int(row[0].split('_')[-1])
                max_id = max(max_id, num)
            except ValueError:
                continue
    return max_id


def generate_incremental_contacts():
    """Update existing contacts and add new ones"""
    headers, data = read_existing_csv('06_contacts_enhanced.csv')
    if not data:
        print("⚠️  No existing contacts found, skipping incremental generation")
        return
    
    output_file = os.path.join(INCREMENTAL_OUTPUT_DIR, '06_contacts_incremental.csv')
    max_contact_id = get_max_id(data, 'contact_')
    
    # Determine company column
    company_col = headers.index('company_id/id') if 'company_id/id' in headers else -1
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        
        # Update some existing contacts (change email, phone, city)
        num_updates = min(UPDATES['contacts'], len(data))
        updated_indices = random.sample(range(len(data)), num_updates)
        
        for idx in updated_indices:
            row = data[idx][:]  # Copy row
            # Update with realistic Faker data
            if len(row) > 3:
                # Keep original company name (row[1])
                company_name = row[1]
                email_domain = company_name.lower().replace(' ', '').replace(',', '').replace('.', '')[:20]
                # Update email and phone with Faker
                row[2] = f"contact@{email_domain}.com"
                row[3] = fake.phone_number()
                
                # Update city if present
                if 'city' in headers:
                    city_col = headers.index('city')
                    row[city_col] = fake.city()
                
                # Update country if present
                if 'country_id/id' in headers:
                    country_col = headers.index('country_id/id')
                    # Keep it as base.us or change occasionally
                    if random.random() < 0.2:  # 20% change country
                        row[country_col] = random.choice(['base.ca', 'base.mx', 'base.us'])
            
            writer.writerow(row)
        
        # Insert new contacts
        new_contact_id = max_contact_id + 1
        for i in range(INSERTS['contacts']):
            company_name = fake.company()
            email_domain = company_name.lower().replace(' ', '').replace(',', '').replace('.', '')[:20]
            
            # Randomly assign to existing company
            company_id = random.randint(1, 2)  # Assuming 2 companies
            
            row = [
                f"contact_{new_contact_id}",
                company_name,
                f"contact@{email_domain}.com",
                fake.phone_number(),
                1,  # customer_rank
                0,  # supplier_rank
                f"company_{company_id}"
            ]
            
            # Add optional fields if they exist in headers
            if 'city' in headers:
                row.append(fake.city())
            if 'customer_type' in headers:
                row.append(random.choice(['small', 'medium', 'large']))
            
            writer.writerow(row)
            new_contact_id += 1
    
    print(f"✓ Generated incremental contacts: {output_file}")
    print(f"  Updated: {num_updates}, Inserted: {INSERTS['contacts']}")


def generate_incremental_crm_leads():
    """Update CRM lead stages and add new leads"""
    headers, data = read_existing_csv('06_crm_leads_enhanced.csv')
    if not data:
        return
    
    output_file = os.path.join(INCREMENTAL_OUTPUT_DIR, '06_crm_leads_incremental.csv')
    max_lead_id = get_max_id(data, 'lead_')
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        
        # Update existing leads - progress stages
        num_updates = min(UPDATES['crm_leads'], len(data))
        updated_indices = random.sample(range(len(data)), num_updates)
        
        prob_col = headers.index('probability') if 'probability' in headers else -1
        name_col = headers.index('name') if 'name' in headers else -1
        
        for idx in updated_indices:
            row = data[idx][:]
            
            # Progress probability (25% -> 50%, 50% -> 75%, etc.) or mark as won/lost
            if prob_col >= 0 and len(row) > prob_col:
                current_prob = float(row[prob_col]) if row[prob_col] else 10
                
                # 80% progress, 10% win, 10% lose
                rand = random.random()
                if rand < 0.80:
                    # Progress by 25%
                    new_prob = min(current_prob + 25, 90)
                    row[prob_col] = new_prob
                elif rand < 0.90:
                    # Mark as won
                    row[prob_col] = 100
                    if 'date_closed' in headers:
                        date_col = headers.index('date_closed')
                        row[date_col] = datetime.now().strftime('%Y-%m-%d')
                else:
                    # Mark as lost
                    row[prob_col] = 0
                    if 'description' in headers:
                        desc_col = headers.index('description')
                        lost_reasons = ['No budget', 'Went with competitor', 'Project cancelled', 
                                       'Timeline too long', 'Price too high']
                        row[desc_col] = f"Lost reason: {random.choice(lost_reasons)}"
            
            # Update name occasionally with Faker
            if name_col >= 0 and random.random() < 0.3:  # 30% of updates get new name
                opportunity_types = [
                    'Software License Renewal', 'Hardware Upgrade', 'Consulting Project',
                    'Training Services', 'Support Contract', 'Cloud Migration'
                ]
                row[name_col] = random.choice(opportunity_types)
            
            writer.writerow(row)
        
        # Insert new leads
        new_lead_id = max_lead_id + 1
        
        # Get max IDs from existing data
        _, contact_data = read_existing_csv('06_contacts_enhanced.csv')
        _, employee_data = read_existing_csv('05_employees.csv')
        max_contact_id = max(get_max_id(contact_data, 'contact_'), 1)
        max_employee_id = max(get_max_id(employee_data, 'employee_'), 1)
        
        for i in range(INSERTS['crm_leads']):
            opportunity_types = [
                'Software License Renewal', 'Hardware Upgrade', 'Consulting Project',
                'Training Services', 'Support Contract', 'New Product Sales'
            ]
            
            row = [
                f"lead_{new_lead_id}",
                random.choice(opportunity_types),
                'opportunity',
                f"contact_{random.randint(1, max_contact_id)}",
                f"employee_{random.randint(1, max_employee_id)}",
                f"company_{random.randint(1, 2)}",
                round(random.uniform(1000, 50000), 2),
                random.choice([10, 25, 50]),
                (datetime.now() - timedelta(days=random.randint(1, 30))).strftime('%Y-%m-%d')
            ]
            
            writer.writerow(row)
            new_lead_id += 1
    
    print(f"✓ Generated incremental CRM leads: {output_file}")
    print(f"  Updated: {num_updates}, Inserted: {INSERTS['crm_leads']}")


def generate_incremental_invoices():
    """Update invoice statuses and add new invoices"""
    headers, data = read_existing_csv('09_invoices_enhanced.csv')
    if not data:
        return
    
    output_file = os.path.join(INCREMENTAL_OUTPUT_DIR, '09_invoices_incremental.csv')
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        
        # Update existing invoices - change draft to posted
        num_updates = min(UPDATES['invoices'], len(data))
        updated_indices = random.sample(range(len(data)), num_updates)
        
        state_col = headers.index('state') if 'state' in headers else -1
        
        for idx in updated_indices:
            row = data[idx][:]
            
            # Change draft to posted
            if state_col >= 0 and len(row) > state_col:
                if row[state_col] == 'draft':
                    row[state_col] = 'posted'
            
            writer.writerow(row)
        
        # Note: New invoice inserts would require order references
        # Skipping for now to keep it simple
    
    print(f"✓ Generated incremental invoices: {output_file}")
    print(f"  Updated: {num_updates} (status changes)")


def main():
    """Generate all incremental data"""
    print("\n" + "="*70)
    print("INCREMENTAL DATA GENERATOR")
    print("="*70 + "\n")
    
    print(f"Reading existing data from: {OUTPUT_DIR}")
    print(f"Output directory: {INCREMENTAL_OUTPUT_DIR}\n")
    
    generate_incremental_contacts()
    generate_incremental_crm_leads()
    generate_incremental_invoices()
    
    print("\n" + "="*70)
    print("INCREMENTAL GENERATION COMPLETE")
    print("="*70)
    print(f"\nGenerated files in: {INCREMENTAL_OUTPUT_DIR}")
    print("\nImport these files to update and add records to your Odoo database.")


if __name__ == "__main__":
    main()
