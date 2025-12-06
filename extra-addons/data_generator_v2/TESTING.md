# Quick Start - Phase 1 Testing

## 1. Restart Odoo (to detect new module)

```bash
docker restart odoo_app && sleep 25
```

## 2. Install Module

1. Open: http://localhost:8069
2. Login: admin@test.com / password
3. **Apps** → **⋮** → **Update Apps List**
4. Remove "Apps" filter
5. Search: **Data Generator v2**
6. Click **Install**

## 3. Test via UI

1. **Data Generator v2** → **Create Test Company**
2. Name: `TechVision Solutions`
3. Click **Create Company**
4. Should see: ✅ Success notification

## 4. Test via Script

```bash
python3 extra-addons/data_generator_v2/tests/test_company_creator.py
```

Expected: **4/4 tests passed** ✅

## 5. Verify in Odoo

**Check Company:**
- Settings → Companies → Companies
- Should see "TechVision Solutions"

**Check Taxes:**
- Accounting → Configuration → Taxes
- Filter by company: TechVision Solutions
- Should see: Sales Tax 15%, Purchase Tax 15%

**Check Journals:**
- Accounting → Configuration → Journals
- Filter by company: TechVision Solutions
- Should see: 4 journals (Sales, Purchase, Cash, Bank)

## 6. Try Creating Another Company

1. **Data Generator v2** → **Create Test Company**
2. Name: `Global Trade Partners`
3. Click **Create Company**
4. Should work independently!

---

## Troubleshooting

**Module not visible?**
```bash
docker logs odoo_app | tail -50
# Look for errors during module loading
```

**Test script fails?**
- Check Odoo is running: `docker ps`
- Check credentials in script match your setup
- Check database name is correct

**Company created but no taxes?**
```bash
docker logs odoo_app | grep -i "Creating company" -A 30
# Check for tax creation errors
```

---

## Success Indicators

✅ Module installs without errors  
✅ Menu appears: "Data Generator v2"  
✅ Can create company via UI  
✅ Success notification appears  
✅ Test script: 4/4 passed  
✅ Company visible in Companies list  
✅ Taxes visible in Taxes list  
✅ Journals visible in Journals list  
✅ Can create second company independently  

**If all ✅ → Phase 1 COMPLETE! Ready for Phase 2.**
