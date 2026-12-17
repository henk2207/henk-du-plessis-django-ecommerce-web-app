"""Marketplace application configuration and signal registration."""

from django.apps import AppConfig


class MarketplaceConfig(AppConfig):
    """Load role and profile signals when Django starts."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "marketplace"

    def ready(self):
        """Connect handlers for profile creation and role groups."""
        import marketplace.signals  # noqa: F401
