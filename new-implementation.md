# New Data Generator Implementation Plan

## Philosophy

**User-Centric, Explicit Control**
- Users explicitly create companies with infrastructure
- Users explicitly choose which company to generate data for
- No magic distribution - clear, predictable behavior
- Each component testable in isolation

---

## Architecture Overview

```
extra-addons/data_generator_v2/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── company_creator.py          # Phase 1: Create companies
│   ├── data_generator_wizard.py    # Phase 2: Main data generation wizard
│   └── generator_log.py            # Phase 4: Track generation history
├── generators/
│   ├── __init__.py
│   ├── base_generator.py           # Phase 2: Base class for all generators
│   ├── partner_generator.py        # Phase 2: Customers & suppliers
│   ├── product_generator.py        # Phase 2: Products with proper taxes
│   ├── lead_generator.py           # Phase 3: CRM leads
│   ├── sales_order_generator.py    # Phase 3: Sales orders
│   ├── purchase_order_generator.py # Phase 3: Purchase orders
│   ├── invoice_generator.py        # Phase 3: Invoices
│   └── payment_generator.py        # Phase 3: Payments
├── views/
│   ├── company_creator_views.xml   # Phase 1: Company creation UI
│   ├── data_generator_views.xml    # Phase 2: Main generator UI
│   └── menu.xml                    # Phase 1: Menu structure
├── security/
│   └── ir.model.access.csv
├── data/
│   └── data_pools.py               # Shared data: names, cities, products
└── tests/
    ├── __init__.py
    ├── test_company_creator.py     # Phase 1: Unit tests
    ├── test_partner_generator.py   # Phase 2: Unit tests
    └── test_full_flow.py           # Phase 4: Integration tests
```

---

## Phase 1: Company Creator (FIRST IMPLEMENTATION)

### Goal
Create a standalone company creation wizard that:
1. Creates company record
2. Sets up complete tax infrastructure
3. Creates accounting journals
4. Validates setup before returning

### Components

#### 1.1 Model: `company_creator.py`

```python
class CompanyCreator(models.TransientModel):
    _name = 'datagen.company.creator'
    _description = 'Create Company with Tax Infrastructure'
    
    # User inputs
    name = fields.Char(required=True)
    currency_id = fields.Many2one('res.currency', default=USD)
    country_id = fields.Many2one('res.country', default=US)
    
    # Methods
    def action_create_company(self):
        """Main entry point"""
        company = self._create_company_record()
        self._setup_tax_infrastructure(company)
        self._setup_journals(company)
        self._validate_infrastructure(company)
        return success_notification
    
    def _create_company_record(self):
        """Create res.company and res.partner"""
        
    def _setup_tax_infrastructure(self, company):
        """Create tax groups and taxes"""
        # Create tax group
        # Create sales tax (15%)
        # Create purchase tax (15%)
        
    def _setup_journals(self, company):
        """Create accounting journals"""
        # Sale journal
        # Purchase journal
        # Cash journal
        # Bank journal
        
    def _validate_infrastructure(self, company):
        """Ensure everything was created correctly"""
        # Check taxes exist
        # Check journals exist
        # Raise UserError if missing
```

#### 1.2 View: `company_creator_views.xml`

```xml
<record id="view_company_creator_form" model="ir.ui.view">
    <field name="name">datagen.company.creator.form</field>
    <field name="model">datagen.company.creator</field>
    <field name="arch" type="xml">
        <form string="Create Company">
            <group>
                <field name="name" placeholder="e.g., TechVision Solutions"/>
                <field name="currency_id"/>
                <field name="country_id"/>
            </group>
            <footer>
                <button string="Create Company" 
                        name="action_create_company" 
                        type="object" 
                        class="btn-primary"/>
                <button string="Cancel" special="cancel"/>
            </footer>
        </form>
    </field>
</record>

<record id="action_company_creator" model="ir.actions.act_window">
    <field name="name">Create Test Company</field>
    <field name="res_model">datagen.company.creator</field>
    <field name="view_mode">form</field>
    <field name="target">new</field>
</record>
```

#### 1.3 Menu: `menu.xml`

```xml
<menuitem id="menu_data_generator_root"
          name="Data Generator v2"
          sequence="100"/>

<menuitem id="menu_company_creator"
          name="Create Company"
          parent="menu_data_generator_root"
          action="action_company_creator"
          sequence="10"/>
```

#### 1.4 Test Script: `test_company_creator.py`

```python
#!/usr/bin/env python3
"""Test company creator independently"""

def test_company_creation():
    # Create company via XML-RPC
    # Verify company exists
    # Verify taxes exist
    # Verify journals exist
    # Print detailed results
```

### Phase 1 Success Criteria

✅ Can create company via UI
✅ Company has 2+ taxes (sale, purchase)
✅ Company has 4+ journals (sale, purchase, cash, bank)
✅ Test script validates all infrastructure
✅ No errors in logs
✅ Can repeat process to create multiple companies

---

## Phase 2: Core Data Generation

### Goal
Generate partners and products for a selected company

### Components

#### 2.1 Base Generator: `base_generator.py`

```python
class BaseGenerator:
    """Base class for all generators"""
    
    def __init__(self, env, company_id, batch_size=500):
        self.env = env
        self.company_id = company_id
        self.batch_size = batch_size
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def generate(self, count):
        """Template method"""
        self.validate_prerequisites()
        records = []
        for batch in self._batches(count):
            batch_records = self._create_batch(batch)
            records.extend(batch_records)
        return records
    
    def validate_prerequisites(self):
        """Override to check requirements"""
        pass
    
    def _create_batch(self, batch_data):
        """Override to create records"""
        raise NotImplementedError
```

#### 2.2 Partner Generator: `partner_generator.py`

```python
class PartnerGenerator(BaseGenerator):
    """Generate customers and suppliers for a company"""
    
    def validate_prerequisites(self):
        # Company must exist
        pass
    
    def _create_batch(self, count):
        partners = []
        for i in range(count):
            data = self._generate_partner_data()
            data['company_id'] = self.company_id
            partners.append(data)
        
        created = self.env['res.partner'].create(partners)
        self.env.cr.commit()
        return created.ids
    
    def _generate_partner_data(self):
        """Generate realistic partner data"""
        # Name, email, phone, address
        # customer_rank or supplier_rank
```

#### 2.3 Product Generator: `product_generator.py`

```python
class ProductGenerator(BaseGenerator):
    """Generate products with company-specific taxes"""
    
    def validate_prerequisites(self):
        # Company must have taxes
        taxes = self.env['account.tax'].search([
            ('company_id', '=', self.company_id),
            ('type_tax_use', '=', 'sale')
        ])
        if not taxes:
            raise ValidationError(
                f"Company has no sales taxes. "
                "Create company using Company Creator."
            )
    
    def _create_batch(self, count):
        # Get company's taxes
        company_taxes = self._get_company_taxes()
        
        products = []
        for i in range(count):
            data = self._generate_product_data()
            data['taxes_id'] = [(6, 0, company_taxes.ids)]
            products.append(data)
        
        created = self.env['product.template'].create(products)
        self.env.cr.commit()
        return created.ids
```

#### 2.4 Main Wizard: `data_generator_wizard.py`

```python
class DataGeneratorWizard(models.TransientModel):
    _name = 'datagen.wizard'
    _description = 'Generate Data for Company'
    
    # Company selection
    company_id = fields.Many2one(
        'res.company',
        required=True,
        default=lambda self: self.env.company
    )
    
    # Data profile
    profile = fields.Selection([
        ('small', 'Small (100 each)'),
        ('medium', 'Medium (1000 each)'),
        ('large', 'Large (10000 each)'),
        ('custom', 'Custom')
    ], default='small')
    
    # Custom counts
    partner_count = fields.Integer('Partners', default=100)
    product_count = fields.Integer('Products', default=50)
    
    @api.onchange('profile')
    def _onchange_profile(self):
        """Set counts based on profile"""
        if self.profile == 'small':
            self.partner_count = 100
            self.product_count = 50
        # etc.
    
    def action_generate(self):
        """Generate data for selected company"""
        # Validate company has infrastructure
        self._validate_company()
        
        # Generate partners
        partner_gen = PartnerGenerator(
            self.env, 
            self.company_id.id
        )
        partners = partner_gen.generate(self.partner_count)
        
        # Generate products
        product_gen = ProductGenerator(
            self.env,
            self.company_id.id
        )
        products = product_gen.generate(self.product_count)
        
        return self._show_success(partners, products)
```

#### 2.5 View: `data_generator_views.xml`

```xml
<record id="view_data_generator_wizard_form" model="ir.ui.view">
    <field name="name">datagen.wizard.form</field>
    <field name="model">datagen.wizard</field>
    <field name="arch" type="xml">
        <form string="Generate Data">
            <group>
                <field name="company_id" 
                       options="{'no_create': True}"/>
                <field name="profile" widget="radio"/>
            </group>
            <group invisible="profile != 'custom'">
                <field name="partner_count"/>
                <field name="product_count"/>
            </group>
            <footer>
                <button string="Generate Data" 
                        name="action_generate" 
                        type="object" 
                        class="btn-primary"/>
                <button string="Cancel" special="cancel"/>
            </footer>
        </form>
    </field>
</record>
```

### Phase 2 Success Criteria

✅ Can select company from dropdown
✅ Can generate 100 partners for selected company
✅ Can generate 50 products for selected company
✅ All partners have company_id set correctly
✅ All products have company's taxes
✅ Test script validates data isolation
✅ Can repeat for different companies

---

## Phase 3: Transactional Data

### Goal
Generate orders, invoices, payments for a company

### Components

- Lead Generator
- Sales Order Generator
- Purchase Order Generator
- Invoice Generator
- Payment Generator

### Key Principles

1. **All generators extend BaseGenerator**
2. **All use company-specific data only**
3. **No cross-company filtering needed**
4. **Clear prerequisites validation**

Example:
```python
class SalesOrderGenerator(BaseGenerator):
    def validate_prerequisites(self):
        # Must have partners in this company
        # Must have products with this company's taxes
        # Must have users in this company
```

---

## Phase 4: Polish & Testing

### Components

- Generation history/logs
- Progress indicators
- Bulk operations (generate for multiple companies)
- Data cleanup utilities
- Comprehensive test suite

---

## Key Differences from Old System

| Aspect | Old System | New System |
|--------|-----------|------------|
| **Company Selection** | Automatic distribution | User selects explicitly |
| **Tax Handling** | Clone & filter | Use company's own taxes |
| **Data Isolation** | Attempted via logic | True by design |
| **Testing** | Hard (interconnected) | Easy (modular) |
| **Code Reuse** | Copy-paste generators | Inherit BaseGenerator |
| **Error Messages** | Generic | Specific validation errors |
| **Prerequisites** | Implicit assumptions | Explicit validation |

---

## Implementation Order

### Week 1: Foundation
- ✅ Phase 1: Company Creator (Day 1-2)
- ✅ Test & validate company creation (Day 2)
- ✅ Phase 2: Base generator + Partners (Day 3-4)
- ✅ Phase 2: Products (Day 4-5)
- ✅ Test & validate Phase 2 (Day 5)

### Week 2: Transactions
- Phase 3: Leads & Sales Orders (Day 6-7)
- Phase 3: Purchase Orders & Invoices (Day 8-9)
- Phase 3: Payments (Day 9)
- Test & validate Phase 3 (Day 10)

### Week 3: Polish
- Phase 4: Logging & history
- Phase 4: Progress indicators
- Phase 4: Comprehensive tests
- Documentation & examples

---

## Testing Strategy

### Unit Tests (Per Generator)
```python
def test_partner_generator():
    company = create_test_company()
    gen = PartnerGenerator(env, company.id)
    partners = gen.generate(10)
    
    assert len(partners) == 10
    assert all(p.company_id == company for p in partners)
```

### Integration Tests
```python
def test_full_data_generation():
    company = create_test_company()
    wizard = create_wizard(company_id=company.id, profile='small')
    wizard.action_generate()
    
    # Verify all data exists and is linked correctly
```

### Test Scripts (XML-RPC)
```python
# test_company_creator.py
# test_partner_generation.py
# test_product_generation.py
# test_full_flow.py
```

---

## Migration from Old System

### Option 1: Side-by-side
- Keep old module as `bulk_data_populator`
- New module as `data_generator_v2`
- Users can choose which to use

### Option 2: Replace
- Uninstall old module
- Install new module
- Provide migration guide

**Recommendation:** Side-by-side initially, then deprecate old system once new is stable.

---

## Success Metrics

### Phase 1 Complete
- [ ] Company creator working
- [ ] Companies have taxes and journals
- [ ] Test script passes
- [ ] No errors in logs

### Phase 2 Complete
- [ ] Can generate partners for selected company
- [ ] Can generate products for selected company
- [ ] Data properly isolated per company
- [ ] Test scripts pass

### Phase 3 Complete
- [ ] Can generate full dataset (leads → payments)
- [ ] All relationships correct
- [ ] No cross-company contamination
- [ ] Performance acceptable

### Phase 4 Complete
- [ ] Production ready
- [ ] Documentation complete
- [ ] All tests passing
- [ ] User feedback positive

---

## Next Steps

1. **Create module structure**
2. **Implement Phase 1: Company Creator**
3. **Test thoroughly**
4. **Get feedback**
5. **Proceed to Phase 2**

Let's start with Phase 1! 🚀
