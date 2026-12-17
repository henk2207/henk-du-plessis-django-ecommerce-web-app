"""Behavior tests for the public shop and buyer and vendor workflows."""

from datetime import timedelta
from unittest.mock import patch
from urllib.parse import urlparse

from django.contrib.auth.models import Group, User
from django.core import mail
from django.core.mail import EmailMessage
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import (
    Order,
    OrderItem,
    Product,
    Profile,
    ResetToken,
    Review,
    Store,
)


class MarketplaceTests(TestCase):
    """Exercise the main user journeys and reviewer-reported edge cases."""

    def setUp(self):
        self.vendor = User.objects.create_user(
            "vendor", "vendor@example.com", "StrongPass123!"
        )
        self.vendor.profile.role = Profile.VENDOR
        self.vendor.profile.save()
        self.vendor.groups.add(Group.objects.get(name="Vendors"))
        self.buyer = User.objects.create_user(
            "buyer", "buyer@example.com", "StrongPass123!"
        )
        self.buyer.groups.add(Group.objects.get(name="Buyers"))
        self.store = Store.objects.create(
            vendor=self.vendor,
            name="Cape Tackle",
            description="Coastal fishing gear",
        )
        self.product = Product.objects.create(
            store=self.store,
            name="Coastal Spinning Reel",
            description="A dependable reel for coastal fishing.",
            category="reels",
            price="1499.00",
            stock=5,
        )

    def test_product_catalogue_is_public(self):
        response = self.client.get(reverse("product_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Coastal Spinning Reel")

    def test_catalogue_only_offers_reels_and_line(self):
        response = self.client.get(reverse("product_list") + "?category=line")
        self.assertContains(
            response, '<option value="reels">Reels</option>', html=True
        )
        self.assertContains(
            response, '<option value="line" selected>Line</option>', html=True
        )
        self.assertNotContains(response, '<option value="rods">')

    def test_text_search_is_available_and_filters_products(self):
        response = self.client.get(reverse("product_list") + "?q=Coastal")
        self.assertContains(response, 'name="q"')
        self.assertContains(response, "Coastal Spinning Reel")
        self.assertNotContains(response, "No fishing gear matched your search")

    def test_vendor_view_requires_model_permission(self):
        self.client.force_login(self.vendor)
        self.vendor.groups.clear()
        response = self.client.get(reverse("vendor_dashboard"))
        self.assertRedirects(response, reverse("product_list"))

    def test_registration_creates_selected_role_and_logs_user_in(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newvendor",
                "email": "new@example.com",
                "role": Profile.VENDOR,
                "password1": "ComplexPass987!",
                "password2": "ComplexPass987!",
            },
        )
        user = User.objects.get(username="newvendor")
        self.assertRedirects(response, reverse("product_list"))
        self.assertEqual(user.profile.role, Profile.VENDOR)
        self.assertTrue(user.groups.filter(name="Vendors").exists())
        self.assertTrue(user.has_perm("marketplace.add_store"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_registration_rejects_duplicate_email(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "anotherbuyer",
                "email": "BUYER@example.com",
                "role": Profile.BUYER,
                "password1": "ComplexPass987!",
                "password2": "ComplexPass987!",
            },
        )
        self.assertContains(
            response, "An account already uses this email address."
        )
        self.assertFalse(User.objects.filter(username="anotherbuyer").exists())

    def test_vendor_can_create_store(self):
        self.client.force_login(self.vendor)
        response = self.client.post(
            reverse("store_create"),
            {"name": "River Rig", "description": "Freshwater equipment"},
        )
        self.assertRedirects(response, reverse("vendor_dashboard"))
        self.assertTrue(
            Store.objects.filter(name="River Rig", vendor=self.vendor).exists()
        )

    def test_buyer_cannot_access_vendor_dashboard(self):
        self.client.force_login(self.buyer)
        response = self.client.get(reverse("vendor_dashboard"))
        self.assertRedirects(response, reverse("product_list"))

    def test_vendor_cannot_edit_another_vendors_product(self):
        other = User.objects.create_user("other", password="StrongPass123!")
        other.profile.role = Profile.VENDOR
        other.profile.save()
        other.groups.add(Group.objects.get(name="Vendors"))
        self.client.force_login(other)
        response = self.client.get(
            reverse("product_update", args=[self.product.pk])
        )
        self.assertEqual(response.status_code, 404)

    def test_buyer_adds_product_to_session_cart(self):
        self.client.force_login(self.buyer)
        response = self.client.post(
            reverse("add_to_cart", args=[self.product.pk]), {"quantity": 2}
        )
        self.assertRedirects(response, reverse("cart"))
        self.assertEqual(self.client.session["cart"][str(self.product.pk)], 2)

    def test_cart_quantity_is_capped_at_stock(self):
        self.client.force_login(self.buyer)
        self.client.post(
            reverse("add_to_cart", args=[self.product.pk]), {"quantity": 99}
        )
        self.assertEqual(self.client.session["cart"][str(self.product.pk)], 5)

    def test_checkout_creates_order_updates_stock_and_emails_invoice(
        self,
    ):
        self.client.force_login(self.buyer)
        self.client.post(
            reverse("add_to_cart", args=[self.product.pk]), {"quantity": 2}
        )
        response = self.client.post(reverse("checkout"))
        self.assertEqual(response.status_code, 200)
        order = Order.objects.get(buyer=self.buyer)
        self.assertEqual(OrderItem.objects.get(order=order).quantity, 2)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)
        self.assertEqual(self.client.session["cart"], {})
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Reel Deals invoice", mail.outbox[0].subject)
        self.assertEqual(mail.outbox[0].to, [self.buyer.email])

    @patch.object(
        EmailMessage, "send", side_effect=RuntimeError("SMTP unavailable")
    )
    def test_checkout_keeps_order_if_invoice_email_fails(self, _send):
        self.client.force_login(self.buyer)
        self.client.post(
            reverse("add_to_cart", args=[self.product.pk]), {"quantity": 1}
        )
        response = self.client.post(reverse("checkout"))
        self.assertContains(response, "invoice email could not be sent")
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(self.client.session["cart"], {})

    def test_password_reset_sends_expiring_link(self):
        response = self.client.post(
            reverse("password_reset"), {"email": self.buyer.email}
        )
        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [self.buyer.email])
        self.assertIn("/accounts/reset/", mail.outbox[0].body)

    def test_password_reset_link_changes_password_once(self):
        self.client.post(
            reverse("password_reset"), {"email": self.buyer.email}
        )
        link = urlparse(mail.outbox[0].body.split()[-1]).path
        self.assertEqual(self.client.get(link).status_code, 200)
        response = self.client.post(
            link,
            {
                "new_password1": "NewStrongPass987!",
                "new_password2": "NewStrongPass987!",
            },
        )
        self.assertRedirects(response, reverse("password_reset_complete"))
        self.assertContains(
            self.client.get(reverse("password_reset_complete")),
            "Password changed",
        )
        self.buyer.refresh_from_db()
        self.assertTrue(self.buyer.check_password("NewStrongPass987!"))
        self.assertContains(self.client.get(link), "invalid or expired")

    def test_expired_password_reset_link_is_rejected(self):
        self.client.post(
            reverse("password_reset"), {"email": self.buyer.email}
        )
        link = urlparse(mail.outbox[0].body.split()[-1]).path
        ResetToken.objects.update(
            expiry_date=timezone.now() - timedelta(seconds=1)
        )
        self.assertContains(self.client.get(link), "invalid or expired")

    def test_review_is_verified_after_purchase(self):
        order = Order.objects.create(
            buyer=self.buyer, email=self.buyer.email, total=self.product.price
        )
        OrderItem.objects.create(
            order=order,
            product=self.product,
            product_name=self.product.name,
            unit_price=self.product.price,
            quantity=1,
            subtotal=self.product.price,
        )
        self.client.force_login(self.buyer)
        self.client.post(
            reverse("review_create", args=[self.product.pk]),
            {"rating": 5, "comment": "Excellent rod."},
        )
        self.assertTrue(Review.objects.get(buyer=self.buyer).is_verified)

    def test_review_is_unverified_without_purchase(self):
        self.client.force_login(self.buyer)
        self.client.post(
            reverse("review_create", args=[self.product.pk]),
            {"rating": 4, "comment": "Looks promising."},
        )
        self.assertFalse(Review.objects.get(buyer=self.buyer).is_verified)

    def test_invalid_review_shows_form_errors(self):
        self.client.force_login(self.buyer)
        response = self.client.post(
            reverse("review_create", args=[self.product.pk]),
            {
                "rating": "",
                "comment": "",
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertContains(
            response, "This field is required", status_code=400
        )

    def test_delete_confirmation_get_does_not_delete_product(self):
        self.client.force_login(self.vendor)
        response = self.client.get(
            reverse("product_delete", args=[self.product.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Product.objects.filter(pk=self.product.pk).exists())

    def test_vendor_can_delete_own_product_with_post(self):
        self.client.force_login(self.vendor)
        response = self.client.post(
            reverse("product_delete", args=[self.product.pk])
        )
        self.assertRedirects(response, reverse("vendor_dashboard"))
        self.assertFalse(Product.objects.filter(pk=self.product.pk).exists())
