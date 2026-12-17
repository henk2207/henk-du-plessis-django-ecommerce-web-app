# Henk du Plessis – Django eCommerce Web App

This repository contains Reel Deals, a Django fishing-equipment marketplace that demonstrates an eCommerce web app for buyers and vendors. It is a course project and a starting point for future client-specific work.

## Features

- Buyer and vendor registration
- Secure login, logout, and expiring password-reset links
- Vendor-owned store and product CRUD
- Searchable fishing-equipment catalogue
- Session cart and transactional checkout
- Invoice email and five-minute, single-use password-reset links
- Verified and unverified buyer reviews
- Planning documentation and automated tests

## Run locally

Clone this repository, then enter the project folder:

```powershell
git clone https://github.com/henk2207/henk-du-plessis-django-ecommerce-web-app.git
cd henk-du-plessis-django-ecommerce-web-app
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Create a MariaDB database named `reel_deals` with `CREATE DATABASE reel_deals;`. Edit `.env` with your local database username and password. MariaDB is the default database. Then run:

```powershell
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 8010
```

Open http://127.0.0.1:8010/. The seed command creates a sample vendor and a Reels and Line catalogue. You can also register your own buyer and vendor accounts.

The `.env` file and virtual environment are excluded from GitHub. For a quick local check without MariaDB, set `$env:REEL_DEALS_USE_SQLITE='1'` before `migrate` or `test`; this selects SQLite. To return to MariaDB, run `Remove-Item Env:REEL_DEALS_USE_SQLITE`.

## Email and tests

Email prints in the server console by default, so password reset and invoices can be checked without personal SMTP credentials. To send real email, set `REEL_DEALS_SMTP_HOST=smtp.gmail.com`, `REEL_DEALS_SMTP_PORT=587`, and your sender address and app password in `.env`. Never commit `.env`.

```powershell
$env:REEL_DEALS_USE_SQLITE='1'
python manage.py test
```

See [TESTING.md](TESTING.md) for the manual walkthrough and automated test coverage.
See [CODE_NOTES.md](CODE_NOTES.md) for the code structure, key decisions, and PEP 8 checks.
See [CUSTOMIZATION.md](CUSTOMIZATION.md) before adapting this course project for a client.
