"""Forms for registration, stores, products, and reviews."""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group, User

from .models import Product, Profile, Review, Store


class RegistrationForm(UserCreationForm):
    """Register a buyer or vendor with a unique contact email."""

    email = forms.EmailField()
    role = forms.ChoiceField(choices=Profile.ROLE_CHOICES)

    class Meta:
        model = User
        fields = ["username", "email", "role", "password1", "password2"]

    def clean_email(self):
        """Reject an email already used by another account, ignoring case."""
        email = self.cleaned_data["email"].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account already uses this email address."
            )
        return email

    def save(self, commit=True):
        """Save the account, role, and permission group."""
        user = super().save(commit)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            user.profile.role = self.cleaned_data["role"]
            user.profile.save()
            group_name = (
                "Vendors" if user.profile.role == Profile.VENDOR else "Buyers"
            )
            user.groups.add(Group.objects.get(name=group_name))
        return user


class PasswordResetRequestForm(forms.Form):
    """Collect the email address for a password reset request."""

    email = forms.EmailField()


class StoreForm(forms.ModelForm):
    """Edit a vendor store's public details."""

    class Meta:
        model = Store
        fields = ["name", "description"]


class ProductForm(forms.ModelForm):
    """Edit a product while limiting store choices to the current vendor."""

    class Meta:
        model = Product
        fields = [
            "store",
            "name",
            "description",
            "category",
            "price",
            "stock",
            "is_active",
        ]

    def __init__(self, *args, vendor=None, **kwargs):
        """Limit store choices to stores owned by the active vendor."""
        super().__init__(*args, **kwargs)
        if vendor:
            self.fields["store"].queryset = Store.objects.filter(vendor=vendor)


class ReviewForm(forms.ModelForm):
    """Collect a buyer's rating and comment."""

    class Meta:
        model = Review
        fields = ["rating", "comment"]
