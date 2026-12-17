"""Public shop, vendor, cart, checkout, and review routes."""

from django.urls import path

from . import views

urlpatterns = [
    path("", views.product_list, name="product_list"),
    path("products/<int:pk>/", views.product_detail, name="product_detail"),
    path("register/", views.register, name="register"),
    path("vendor/", views.vendor_dashboard, name="vendor_dashboard"),
    path("vendor/stores/new/", views.store_create, name="store_create"),
    path(
        "vendor/stores/<int:pk>/edit/", views.store_update, name="store_update"
    ),
    path(
        "vendor/stores/<int:pk>/delete/",
        views.store_delete,
        name="store_delete",
    ),
    path("vendor/products/new/", views.product_create, name="product_create"),
    path(
        "vendor/products/<int:pk>/edit/",
        views.product_update,
        name="product_update",
    ),
    path(
        "vendor/products/<int:pk>/delete/",
        views.product_delete,
        name="product_delete",
    ),
    path("cart/", views.cart, name="cart"),
    path("cart/add/<int:pk>/", views.add_to_cart, name="add_to_cart"),
    path(
        "cart/remove/<int:pk>/",
        views.remove_from_cart,
        name="remove_from_cart",
    ),
    path("checkout/", views.checkout, name="checkout"),
    path(
        "products/<int:pk>/review/", views.review_create, name="review_create"
    ),
]
