"""Expose the current cart count to the site navigation."""


def cart_count(request):
    """Count cart units without fetching product rows."""
    return {"cart_count": sum(request.session.get("cart", {}).values())}
