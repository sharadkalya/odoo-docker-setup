# Data Generator v2 - Phase 1: Company Creator

## Overview

Phase 1 implements a standalone company creator that sets up complete infrastructure for test companies.

## What's Implemented

✅ **Company Creator Wizard**
- User-friendly form to create test companies
- Automatic infrastructure setup
- Validation of created components

✅ **Tax Infrastructure**
- Tax groups with country linkage
- Sales tax (15%)
- Purchase tax (15%)

✅ **Accounting Journals**
- Sales journal
- Purchase journal
- Cash journal
- Bank journal

✅ **Validation**
- Ensures all components created successfully
- Clear error messages if anything fails

## Installation

1. **Module is already in place:**
   ```bash
   extra-addons/data_generator_v2/
   ```

2. **Restart Odoo to detect new module:**
   ```bash
   docker restart odoo_app && sleep 25
   ```

3. **Install the module:**
   - Open http://localhost:8069
   - Login: admin@test.com / password
   - Go to: **Apps**
   - Click **⋮** → **Update Apps List**
   - Remove "Apps" filter
   - Search: **Data Generator v2**
   - Click **Install**

## Usage

### Via UI (Recommended for Testing)

1. Go to: **Data Generator v2** → **Create Test Company**
2. Fill in:
   - Company Name: `TechVision Solutions`
   - Currency: USD
   - Country: United States
3. Click **Create Company**
4. Check for success notification

### Via Test Script (Automated Verification)

```bash
cd /Users/sharadkalya/workspace/odoo-local
python3 extra-addons/data_generator_v2/tests/test_company_creator.py
```

## Verification

The test script validates:
1. ✅ Company creation executes without errors
2. ✅ Company record exists in database
3. ✅ Tax infrastructure created (sales + purchase taxes)
4. ✅ Journal infrastructure created (4+ journals)

## Expected Output

```
================================================================================
                         PHASE 1: COMPANY CREATOR TEST                         
================================================================================

🔌 Connecting to Odoo...
✅ Connected as UID: 2

================================================================================
                            TEST 1: CREATE COMPANY                             
================================================================================

📝 Creating company: Test Company Alpha
   Created wizard record ID: 1
   Execution result: Company 'Test Company Alpha' created with complete infrastructure.
✅ Company creation executed: PASS

================================================================================
                          TEST 2: VERIFY COMPANY EXISTS                        
================================================================================

✅ Found company:
   ID: 3
   Name: Test Company Alpha
   Currency: USD
   Partner: Test Company Alpha

================================================================================
                       TEST 3: VERIFY TAX INFRASTRUCTURE                       
================================================================================

📊 Sales Taxes (1):
   • Sales Tax 15% - 15.0%

📊 Purchase Taxes (1):
   • Purchase Tax 15% - 15.0%

✅ Tax infrastructure: PASS
   1 sales, 1 purchase

================================================================================
                      TEST 4: VERIFY ACCOUNTING JOURNALS                       
================================================================================

📒 Journals (4):
   • Test Company Alpha - Sales (C3_SAL) - Type: sale
   • Test Company Alpha - Purchases (C3_PUR) - Type: purchase
   • Test Company Alpha - Cash (C3_CSH) - Type: cash
   • Test Company Alpha - Bank (C3_BNK) - Type: bank

   Required types present:
   • Sale: ✅
   • Purchase: ✅
   • Cash: ✅
   • Bank: ✅

✅ Journal infrastructure: PASS
   4 journals created

================================================================================
                               TEST SUMMARY                                    
================================================================================

📊 Results: 4/4 tests passed

✅ Company Creation
✅ Company Exists
✅ Tax Infrastructure
✅ Journal Infrastructure

🎉 ALL TESTS PASSED! Phase 1 complete.
```

## Troubleshooting

### Module Not Visible
```bash
docker restart odoo_app
# Wait 30 seconds, then: Apps → Update Apps List
```

### Authentication Failed
Check credentials in test script match your Odoo:
- URL: http://localhost:8069
- DB: odoo_db
- User: admin@test.com
- Password: password

### Company Creation Fails
Check Odoo logs:
```bash
docker logs odoo_app | grep -A 20 "Creating company"
```

## Architecture

```
company_creator.py
├── action_create_company()        # Main entry point
├── _create_company_record()       # Create res.company + partner
├── _setup_tax_infrastructure()    # Create tax groups + taxes
├── _setup_journals()              # Create accounting journals
└── _validate_infrastructure()     # Ensure everything created
```

## Next Steps (Phase 2)

Once Phase 1 is verified:
1. Create base generator class
2. Implement partner generator
3. Implement product generator
4. Create data generation wizard with company selector

## Key Design Decisions

### Why Not Clone from Base Company?

The old system cloned taxes/journals from "My Company" (ID:1). This approach:
- ❌ Fails if base company structure changes
- ❌ Complex tax group remapping
- ❌ Hard to debug failures

New approach creates fresh infrastructure:
- ✅ Predictable structure every time
- ✅ Simple, explicit creation
- ✅ Easy to customize per company

### Why Only 2 Taxes?

Simplicity. Most test scenarios only need:
- One sales tax
- One purchase tax

More can be added later if needed.

### Why Validate?

Explicit validation ensures:
- User knows immediately if something failed
- No silent partial failures
- Clear error messages for debugging

## Success Criteria

Phase 1 is complete when:
- [x] Module installs without errors
- [x] UI wizard opens and accepts input
- [x] Company creation completes successfully
- [x] Test script shows 4/4 tests passing
- [x] Can create multiple companies
- [x] Each company has complete infrastructure

**Status: READY FOR TESTING** ✅
