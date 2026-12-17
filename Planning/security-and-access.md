# Security and access-control plan

- Django hashes passwords; the application never stores plaintext passwords.
- CSRF tokens protect every state-changing HTML form.
- Authentication decorators protect private routes.
- Role decorators separate buyer and vendor features.
- Store and product queries include the logged-in vendor, preventing object-ID guessing.
- Checkout locks product rows in a database transaction before changing stock.
- Password resets use random URL tokens stored as hashes, checked for expiry, and marked used after a password change.
- Reset requests do not reveal whether an email address exists.
- SMTP credentials are loaded from an ignored `.env` file; console email remains available for local development.
- Production secrets must be supplied through environment variables before deployment.
