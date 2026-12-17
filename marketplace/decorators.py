"""Restrict views by profile role and Django model permission."""

from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def role_required(role, permission):
    """Require an authenticated role and its matching model permission."""

    def decorator(view):
        @login_required
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if request.user.profile.role != role or not request.user.has_perm(
                permission
            ):
                messages.error(
                    request, f"This page is only available to {role}s."
                )
                return redirect("product_list")
            return view(request, *args, **kwargs)

        return wrapped

    return decorator
