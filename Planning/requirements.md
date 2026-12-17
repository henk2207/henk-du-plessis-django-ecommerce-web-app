# Reel Deals - System Requirements

## Purpose

Reel Deals is a fishing-equipment marketplace connecting independent vendors with buyers.

## User roles and use cases

### Visitor

- Browse and search active, in-stock products.
- View product details, stores, and reviews.
- Register as a buyer or vendor.
- Log in or request a password reset.

### Vendor

- Create, view, edit, and delete only their own stores.
- Add, view, edit, activate, and remove products belonging to their stores.
- View stock from the vendor dashboard.
- Vendors cannot access buyer cart, checkout, or review actions.

### Buyer

- Browse products from all vendors.
- Add available products to a session cart.
- Remove cart items and view totals.
- Check out using the email stored on the account.
- Receive an invoice through the configured email backend.
- Leave one review per product and update it later.
- Reviews are verified automatically when an order contains that product.

## Functional rules

- Product quantities cannot exceed available stock.
- Checkout reduces stock and clears the session cart.
- Orders preserve product name and price snapshots.
- Store and product changes require ownership.
- Password-reset links use stored, hashed, single-use tokens that expire after five minutes.
