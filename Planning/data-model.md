# Data-model plan

- User 1--1 Profile: buyer or vendor role.
- User 1--many Store: vendor ownership.
- Store 1--many Product.
- User 1--many Order: buyer purchase history.
- Order 1--many OrderItem.
- Product 1--many OrderItem.
- User and Product connect through Review, limited to one review per pair.
- User 1--many ResetToken: hashed, expiring, single-use password reset links.
- The cart is temporary session data keyed by product ID.
