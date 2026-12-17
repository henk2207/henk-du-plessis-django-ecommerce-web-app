# Testing Report

## Automated result

Command:

```powershell
$env:REEL_DEALS_USE_SQLITE='1'
python manage.py test
```

Result on 17 December 2026 after addressing review feedback:

```text
Found 21 test(s).
System check identified no issues (0 silenced).
.....................
Ran 21 tests in 13.593s

OK
```

PEP 8 and formatting checks on 17 December 2026:

```text
ruff check manage.py marketplace reel_deals
All checks passed!
ruff format --check manage.py marketplace reel_deals
21 files already formatted
djhtml -c -t 2 marketplace/templates
19 templates were already perfect!
python manage.py makemigrations --check --dry-run
No changes detected
```

## Covered behaviour

- Public product catalogue
- Buyer and vendor registration
- Selected role persistence and automatic login
- Vendor store creation
- Buyer/vendor role separation
- Vendor ownership protection
- Session-cart creation
- Cart quantity capped by stock
- Transactional checkout
- Order and order-item creation
- Stock reduction and cart clearing
- Invoice email generation
- Password reset email, one-time use and expiration
- Reels and Line category choices
- Verified and unverified reviews
- Safe deletion confirmation and POST deletion
- Unique registration email and Django group permissions
- Visible password reset completion page
- Text search input and invalid review feedback
- Order persistence when invoice email fails

## MariaDB verification — 17 December 2026

I started a temporary local MariaDB 11.4 container, configured the app through environment variables, and used the default MariaDB backend (without `REEL_DEALS_USE_SQLITE`). All Django migrations, including `marketplace.0001` through `0004`, applied successfully to a fresh database.

The full test suite then created a MariaDB test database and passed all 21 tests. I also ran `python manage.py seed_demo` against the migrated database: it created one store and 16 products, and the demo vendor had the `marketplace.add_product` permission. The temporary test database was removed by Django after the tests. No personal database or email credentials were used.

## Manual browser walkthrough — 15 December 2026 (prior version)

- Registered a temporary vendor and buyer; both roles reached their correct navigation and pages.
- Vendor created and edited a store and a Line product. The product appeared in the public Line catalogue. Its detail page did not offer buyer actions to the vendor.
- Buyer logged in, added two units to the session cart, saw the R20.00 total, removed them, and added them again.
- Checkout confirmed an order, cleared the cart, reduced stock from four to two, and printed the R20.00 invoice in the local email console.
- A review was labelled unverified before purchase and verified after the buyer updated it following checkout.
- A buyer opening the vendor dashboard was redirected with an access message.
- The password reset request produced a console email and its five-minute link opened the password form. Password change, single-use and expiry were checked by automated tests.
- All temporary users, store, product, order, review and token records were removed. The original 16 catalogue products remain.

Real inbox delivery remains untested because no SMTP credentials are configured. The console email backend is used for this local demonstration.
