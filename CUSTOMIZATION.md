# Adapting the Demo for a Client

Reel Deals is the current fishing-shop example. The repository name is general so the app can serve as a starting point for future eCommerce work, but each client would need its own design, catalogue, business rules, and deployment setup.

Before adapting it:

1. Replace the Reel Deals name, logo, banner, text, and product photos with material the client owns or may use.
2. Change the Reels and Line category choices in the model, then create and apply a migration. Replace the demonstration seed products with the client's catalogue.
3. Set prices, currency display, taxes, shipping, and returns to match the client's requirements.
4. Configure the client's MariaDB database and email credentials through environment variables. Keep `.env` out of Git.
5. Set a private `SECRET_KEY`, disable `DEBUG`, configure `ALLOWED_HOSTS`, and review Django's deployment checklist before hosting the site.
6. Add a payment provider and its confirmation flow if the client needs online payments. This course app records checkout orders and sends invoices; it does not charge a card.
7. Re-run the test suite and manually check buyer and vendor journeys after each client-specific change.
