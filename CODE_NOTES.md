# Code Notes

## Structure

- `marketplace/models.py` holds profiles, stores, products, orders, reviews, and reset tokens.
- `marketplace/forms.py` validates user input, including unique registration email addresses.
- `marketplace/decorators.py` checks both a user's role and the model permission needed by a view.
- `marketplace/cart.py` resolves session cart items in one product query and removes unavailable items.
- `marketplace/views.py` implements the pages and business actions. Checkout locks products once, saves the order in a transaction, and attempts email after the transaction finishes.

## Decisions worth explaining

- Reset tokens are stored as hashes. A token is valid for five minutes and one password change. The session token check ties a reset form submission to the browser that opened the link.
- An invoice email failure does not erase a completed order. The confirmation page tells the buyer that the email failed.
- MariaDB is the normal database. SQLite is selected only when `REEL_DEALS_USE_SQLITE=1`, mainly for isolated local tests.
- Demo product images use the bundled static files. The generated database and personal `.env` file are excluded from GitHub.

## Formatting and verification

Handwritten Python follows the 79-character PEP 8 line limit. Generated Django migrations are left in their generated form. Comments explain decisions that are not obvious from the code, and public helpers and views have docstrings.

```powershell
python -m pip install -r requirements-dev.txt
ruff check manage.py marketplace reel_deals
ruff format --check manage.py marketplace reel_deals
$env:PYTHONUTF8='1'
djhtml -c -t 2 marketplace/templates
$env:REEL_DEALS_USE_SQLITE='1'
python manage.py test
```

The test results and manual walkthrough are recorded in [TESTING.md](TESTING.md).
