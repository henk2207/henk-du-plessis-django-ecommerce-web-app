# Failure and recovery plan

| Failure | Response |
| --- | --- |
| Invalid registration data | Redisplay the form with validation errors |
| Invalid login | Show Django's generic login error |
| Unauthorised role | Redirect to shop with a message |
| Access to another vendor's object | Return HTTP 404 |
| Missing or inactive product | Return HTTP 404 |
| Invalid cart quantity | Fall back to one item and cap at stock |
| Product removed after adding to cart | Remove stale item while rebuilding cart |
| Insufficient stock at checkout | Abort checkout and return to cart |
| Failure during checkout | Database transaction rolls back the order and stock changes |
| Unknown password-reset email | Show the same confirmation response |
| Expired/used reset URL | Display the invalid-link state |
