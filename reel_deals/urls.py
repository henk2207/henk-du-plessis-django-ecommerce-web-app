"""Project routes for authentication and marketplace pages."""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from django.views.generic import TemplateView

from marketplace import views as marketplace_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/login/", auth_views.LoginView.as_view(), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path(
        "accounts/password-reset/",
        marketplace_views.request_password_reset,
        name="password_reset",
    ),
    path(
        "accounts/password-reset/done/",
        TemplateView.as_view(template_name="marketplace/reset_sent.html"),
        name="password_reset_done",
    ),
    path(
        "accounts/reset/done/",
        TemplateView.as_view(template_name="marketplace/reset_complete.html"),
        name="password_reset_complete",
    ),
    path(
        "accounts/reset/<str:token>/",
        marketplace_views.confirm_password_reset,
        name="password_reset_confirm",
    ),
    path("", include("marketplace.urls")),
]
