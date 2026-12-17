"""Create profiles and keep Django permission groups aligned with roles."""

from django.contrib.auth.models import Group, Permission, User
from django.db.models.signals import post_migrate, post_save
from django.dispatch import receiver

from .models import Profile


@receiver(post_save, sender=User)
def ensure_profile(sender, instance, created, **kwargs):
    """Give each new account a profile for its buyer or vendor role."""
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=Profile)
def sync_role_group(sender, instance, **kwargs):
    """Keep a user's Django group aligned with the chosen profile role."""
    groups = Group.objects.filter(name__in=["Buyers", "Vendors"])
    instance.user.groups.remove(*groups)
    name = "Vendors" if instance.role == Profile.VENDOR else "Buyers"
    group = Group.objects.filter(name=name).first()
    if group:
        instance.user.groups.add(group)


@receiver(post_migrate)
def configure_role_groups(sender, **kwargs):
    """Grant model permissions to role groups after auth permissions exist."""
    if sender.name != "marketplace":
        return
    permissions = {
        "Vendors": [
            "add_store",
            "change_store",
            "delete_store",
            "view_store",
            "add_product",
            "change_product",
            "delete_product",
            "view_product",
        ],
        "Buyers": [
            "view_product",
            "add_order",
            "view_order",
            "add_review",
            "change_review",
        ],
    }
    for name, codenames in permissions.items():
        group, _ = Group.objects.get_or_create(name=name)
        group.permissions.set(
            Permission.objects.filter(
                content_type__app_label="marketplace", codename__in=codenames
            )
        )
    for profile in Profile.objects.select_related("user"):
        name = "Vendors" if profile.role == Profile.VENDOR else "Buyers"
        profile.user.groups.add(Group.objects.get(name=name))
