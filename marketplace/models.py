"""Persistent marketplace, order, review, and reset-token records."""

from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db import models


class Profile(models.Model):
    """Stores whether a user shops as a buyer or sells as a vendor."""

    BUYER = "buyer"
    VENDOR = "vendor"
    ROLE_CHOICES = [(BUYER, "Buyer"), (VENDOR, "Vendor")]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=BUYER)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


class ResetToken(models.Model):
    """Tracks a hashed, expiring, single-use password reset token."""

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.CharField(max_length=40, unique=True)
    expiry_date = models.DateTimeField()
    used = models.BooleanField(default=False)


class Store(models.Model):
    """A storefront owned by one vendor."""

    vendor = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="stores"
    )
    name = models.CharField(max_length=120)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    """A reel or fishing line offered by a store."""

    CATEGORY_CHOICES = [
        ("reels", "Reels"),
        ("line", "Line"),
    ]

    store = models.ForeignKey(
        Store, on_delete=models.CASCADE, related_name="products"
    )
    name = models.CharField(max_length=140)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)]
    )
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    image = models.CharField(max_length=220, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Order(models.Model):
    """A completed purchase with a snapshot of the buyer's email and total."""

    buyer = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="orders"
    )
    email = models.EmailField()
    total = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.pk} - {self.buyer.username}"


class OrderItem(models.Model):
    """A purchased product with its price and name at checkout time."""

    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="items"
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    product_name = models.CharField(max_length=140)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)


class Review(models.Model):
    """A buyer's product review, verified against completed orders."""

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="reviews"
    )
    buyer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="reviews"
    )
    rating = models.PositiveSmallIntegerField(
        choices=[(value, str(value)) for value in range(1, 6)]
    )
    comment = models.TextField()
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["product", "buyer"],
                name="one_review_per_buyer_product",
            )
        ]

    def __str__(self):
        return f"{self.product} - {self.rating}/5"
