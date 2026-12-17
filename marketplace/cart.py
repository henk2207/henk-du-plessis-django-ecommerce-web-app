"""Session cart helpers shared by the cart and checkout views."""

from decimal import Decimal

from .models import Product


def get_cart(request):
    """Return the cart stored in the current browser session."""
    return request.session.setdefault("cart", {})


def cart_details(request):
    """Resolve cart products in one query and remove unavailable entries."""
    cart = get_cart(request)
    items = []
    total = Decimal("0.00")
    changed = False
    products = {
        str(product.pk): product
        for product in Product.objects.filter(
            pk__in=cart.keys(), is_active=True
        ).select_related("store")
    }
    for product_id, quantity in list(cart.items()):
        product = products.get(product_id)
        if product is None:
            del cart[product_id]
            changed = True
            continue
        quantity = min(int(quantity), product.stock)
        if quantity < 1:
            del cart[product_id]
            changed = True
            continue
        subtotal = product.price * quantity
        items.append(
            {"product": product, "quantity": quantity, "subtotal": subtotal}
        )
        total += subtotal
    if changed:
        request.session.modified = True
    return items, total
