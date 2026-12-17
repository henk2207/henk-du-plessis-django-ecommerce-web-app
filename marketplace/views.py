"""Buyer, vendor, checkout, review, and password reset views."""

import secrets
from datetime import timedelta
from hashlib import sha1

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.models import User
from django.core.mail import EmailMessage
from django.db import transaction
from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from .cart import cart_details, get_cart
from .decorators import role_required
from .forms import (
    PasswordResetRequestForm,
    ProductForm,
    RegistrationForm,
    ReviewForm,
    StoreForm,
)
from .models import (
    Order,
    OrderItem,
    Product,
    Profile,
    ResetToken,
    Review,
    Store,
)


def request_password_reset(request):
    """Email a five-minute, single-use password reset link."""
    form = PasswordResetRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = User.objects.filter(
            email__iexact=form.cleaned_data["email"], is_active=True
        ).first()
        if user and user.has_usable_password():
            token = secrets.token_urlsafe(16)
            # Hashing keeps a database read from revealing a usable reset URL.
            reset_token = ResetToken.objects.create(
                user=user,
                token=sha1(token.encode()).hexdigest(),
                expiry_date=timezone.now() + timedelta(minutes=5),
            )
            reset_url = request.build_absolute_uri(
                reverse("password_reset_confirm", args=[token])
            )
            email = EmailMessage(
                "Reel Deals password reset",
                (
                    f"Hi {user.username},\n\nReset your password within "
                    f"5 minutes: {reset_url}"
                ),
                None,
                [user.email],
            )
            try:
                email.send()
            except Exception:
                reset_token.delete()
                form.add_error(
                    None,
                    "The reset email could not be sent. Please try again.",
                )
                return render(
                    request, "marketplace/reset_request.html", {"form": form}
                )
        return redirect("password_reset_done")
    return render(request, "marketplace/reset_request.html", {"form": form})


def confirm_password_reset(request, token):
    """Validate a reset token before accepting a new password."""
    reset_token = (
        ResetToken.objects.select_related("user")
        .filter(
            token=sha1(token.encode()).hexdigest(),
            used=False,
            expiry_date__gt=timezone.now(),
        )
        .first()
    )
    if not reset_token:
        return render(
            request, "marketplace/reset_confirm.html", {"validlink": False}
        )
    # A POST must follow the GET that placed this token in the same session.
    if request.method == "GET":
        request.session["reset_token"] = token
    elif request.session.get("reset_token") != token:
        return render(
            request, "marketplace/reset_confirm.html", {"validlink": False}
        )
    form = SetPasswordForm(reset_token.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        reset_token.used = True
        reset_token.save(update_fields=["used"])
        request.session.pop("reset_token", None)
        return redirect("password_reset_complete")
    return render(
        request,
        "marketplace/reset_confirm.html",
        {"validlink": True, "form": form},
    )


def product_list(request):
    """List active products with optional category and text filters."""
    products = Product.objects.filter(
        is_active=True, stock__gt=0
    ).select_related("store")
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(store__name__icontains=query)
        )
    if category:
        products = products.filter(category=category)
    return render(
        request,
        "marketplace/product_list.html",
        {
            "products": products,
            "categories": Product.CATEGORY_CHOICES,
            "query": query,
            "selected_category": category,
        },
    )


def product_detail(request, pk):
    """Show a product and its reviews with reviewer details preloaded."""
    product = get_object_or_404(
        Product.objects.select_related(
            "store", "store__vendor"
        ).prefetch_related(
            Prefetch(
                "reviews", queryset=Review.objects.select_related("buyer")
            )
        ),
        pk=pk,
        is_active=True,
    )
    return render(
        request,
        "marketplace/product_detail.html",
        {"product": product, "review_form": ReviewForm()},
    )


def register(request):
    """Create a buyer or vendor and start a login session."""
    if request.user.is_authenticated:
        return redirect("product_list")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to Reel Deals.")
        return redirect("product_list")
    return render(request, "registration/register.html", {"form": form})


@role_required(Profile.VENDOR, "marketplace.view_store")
def vendor_dashboard(request):
    """Show the current vendor's stores and products."""
    stores = Store.objects.filter(vendor=request.user).prefetch_related(
        "products"
    )
    return render(request, "marketplace/dashboard.html", {"stores": stores})


@role_required(Profile.VENDOR, "marketplace.add_store")
def store_create(request):
    """Create a store owned by the current vendor."""
    form = StoreForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        store = form.save(commit=False)
        store.vendor = request.user
        store.save()
        return redirect("vendor_dashboard")
    return render(
        request,
        "marketplace/form.html",
        {"form": form, "heading": "New store"},
    )


@role_required(Profile.VENDOR, "marketplace.change_store")
def store_update(request, pk):
    """Update a store only when owned by the current vendor."""
    store = get_object_or_404(Store, pk=pk, vendor=request.user)
    form = StoreForm(request.POST or None, instance=store)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("vendor_dashboard")
    return render(
        request,
        "marketplace/form.html",
        {"form": form, "heading": "Edit store"},
    )


@role_required(Profile.VENDOR, "marketplace.delete_store")
def store_delete(request, pk):
    """Delete an owned store after POST confirmation."""
    store = get_object_or_404(Store, pk=pk, vendor=request.user)
    if request.method == "POST":
        store.delete()
        return redirect("vendor_dashboard")
    return render(
        request, "marketplace/confirm_delete.html", {"object": store}
    )


@role_required(Profile.VENDOR, "marketplace.add_product")
def product_create(request):
    """Add a product to one of the vendor's stores."""
    form = ProductForm(request.POST or None, vendor=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("vendor_dashboard")
    return render(
        request,
        "marketplace/form.html",
        {"form": form, "heading": "Add product"},
    )


@role_required(Profile.VENDOR, "marketplace.change_product")
def product_update(request, pk):
    """Update a product in an owned store."""
    product = get_object_or_404(Product, pk=pk, store__vendor=request.user)
    form = ProductForm(
        request.POST or None, instance=product, vendor=request.user
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("vendor_dashboard")
    return render(
        request,
        "marketplace/form.html",
        {"form": form, "heading": "Edit product"},
    )


@role_required(Profile.VENDOR, "marketplace.delete_product")
def product_delete(request, pk):
    """Delete an owned product after POST confirmation."""
    product = get_object_or_404(Product, pk=pk, store__vendor=request.user)
    if request.method == "POST":
        product.delete()
        return redirect("vendor_dashboard")
    return render(
        request, "marketplace/confirm_delete.html", {"object": product}
    )


@role_required(Profile.BUYER, "marketplace.view_product")
def add_to_cart(request, pk):
    """Add a product to the buyer's session cart up to available stock."""
    product = get_object_or_404(Product, pk=pk, is_active=True, stock__gt=0)
    if request.method == "POST":
        try:
            quantity = max(1, int(request.POST.get("quantity", 1)))
        except ValueError:
            quantity = 1
        cart = get_cart(request)
        cart[str(product.pk)] = min(
            cart.get(str(product.pk), 0) + quantity, product.stock
        )
        request.session.modified = True
    return redirect("cart")


@role_required(Profile.BUYER, "marketplace.view_product")
def cart(request):
    """Show the buyer's current cart."""
    items, total = cart_details(request)
    return render(
        request, "marketplace/cart.html", {"items": items, "total": total}
    )


@role_required(Profile.BUYER, "marketplace.view_product")
def remove_from_cart(request, pk):
    """Remove a product from the buyer's session cart."""
    if request.method == "POST":
        get_cart(request).pop(str(pk), None)
        request.session.modified = True
    return redirect("cart")


@role_required(Profile.BUYER, "marketplace.add_order")
def checkout(request):
    """Place an order atomically, then attempt to email its invoice."""
    items, total = cart_details(request)
    if not items:
        messages.error(request, "Your cart is empty.")
        return redirect("cart")
    if request.method != "POST":
        return render(
            request,
            "marketplace/checkout.html",
            {"items": items, "total": total},
        )
    with transaction.atomic():
        ids = [item["product"].pk for item in items]
        locked = {
            product.pk: product
            for product in Product.objects.select_for_update().filter(
                pk__in=ids, is_active=True
            )
        }
        for item in items:
            product = locked.get(item["product"].pk)
            if product is None or product.stock < item["quantity"]:
                messages.error(
                    request,
                    "A product is no longer available in the requested "
                    "quantity.",
                )
                return redirect("cart")
        # Prices may change between viewing the cart and placing the order.
        total = sum(
            (
                locked[item["product"].pk].price * item["quantity"]
                for item in items
            ),
            start=0,
        )
        order = Order.objects.create(
            buyer=request.user, email=request.user.email, total=total
        )
        invoice_lines = [f"Reel Deals invoice #{order.pk}", ""]
        for item in items:
            product = locked[item["product"].pk]
            subtotal = product.price * item["quantity"]
            product.stock -= item["quantity"]
            product.save(update_fields=["stock"])
            OrderItem.objects.create(
                order=order,
                product=product,
                product_name=product.name,
                unit_price=product.price,
                quantity=item["quantity"],
                subtotal=subtotal,
            )
            invoice_lines.append(
                f"{product.name} x {item['quantity']} - R{subtotal:.2f}"
            )
    invoice_lines.append(f"Total: R{total:.2f}")
    request.session["cart"] = {}
    try:
        sent = EmailMessage(
            f"Reel Deals invoice #{order.pk}",
            "\n".join(invoice_lines),
            None,
            [request.user.email],
        ).send()
    except Exception:
        sent = 0
    if not sent:
        messages.warning(
            request,
            "Order placed, but the invoice email could not be sent. "
            "Contact the shop with your order number.",
        )
    return render(
        request,
        "marketplace/order_success.html",
        {"order": order, "email_sent": bool(sent)},
    )


@role_required(Profile.BUYER, "marketplace.add_review")
def review_create(request, pk):
    """Save a buyer review and mark purchases as verified."""
    product = get_object_or_404(Product, pk=pk, is_active=True)
    form = ReviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        Review.objects.update_or_create(
            product=product,
            buyer=request.user,
            defaults={
                "rating": form.cleaned_data["rating"],
                "comment": form.cleaned_data["comment"],
                "is_verified": OrderItem.objects.filter(
                    order__buyer=request.user, product=product
                ).exists(),
            },
        )
        messages.success(request, "Review saved.")
        return redirect("product_detail", pk=product.pk)
    if request.method == "POST":
        return render(
            request,
            "marketplace/product_detail.html",
            {"product": product, "review_form": form},
            status=400,
        )
    return redirect("product_detail", pk=product.pk)
