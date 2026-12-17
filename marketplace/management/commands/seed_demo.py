"""Create demonstration fishing products for a local review."""

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

from marketplace.models import Product, Profile, Store

PRODUCTS = [
    (
        "Daiwa Spinning Reel",
        "Reliable all-round spinning reel with a smooth drag for "
        "freshwater and estuary fishing.",
        "reels",
        "1299.00",
        12,
        "daiwa.jpg",
    ),
    (
        "KastKing Spartacus II Baitcaster",
        "Compact low-profile baitcaster with precise magnetic braking "
        "and comfortable handling.",
        "reels",
        "1599.00",
        9,
        "kastking-spartacus-ii.jpg",
    ),
    (
        "Okuma Aria Corrosion Resistant Reel",
        "Corrosion-resistant spinning reel suited to regular coastal use.",
        "reels",
        "899.00",
        15,
        "okuma-aria.jpg",
    ),
    (
        "Okuma Cortez Graphite Reel",
        "Lightweight graphite conventional reel designed for dependable "
        "offshore performance.",
        "reels",
        "2199.00",
        7,
        "okuma-cortez-graphite.jpg",
    ),
    (
        "Okuma Helios Lightweight Reel",
        "Premium lightweight reel with smooth gearing for long fishing "
        "sessions.",
        "reels",
        "2899.00",
        6,
        "okuma-helios.jpg",
    ),
    (
        "Okuma General Purpose Reel",
        "Versatile everyday reel for anglers building a dependable "
        "tackle setup.",
        "reels",
        "1099.00",
        14,
        "okuma.jpg",
    ),
    (
        "Pacifin Baitcaster",
        "Responsive baitcasting reel offering controlled casting and "
        "strong retrieve power.",
        "reels",
        "1399.00",
        10,
        "pacifin-baitcaster.jpg",
    ),
    (
        "Penn Saltwater Reel",
        "Rugged saltwater reel built for durability and consistent "
        "drag pressure.",
        "reels",
        "2499.00",
        8,
        "penn.jpg",
    ),
    (
        "Shimano Socorro 5000F",
        "Powerful 5000-size spinning reel for rock, surf and inshore "
        "applications.",
        "reels",
        "1899.00",
        11,
        "shimano-socorro-5000f.jpg",
    ),
    (
        "Shimano Tiagra Offshore Reel",
        "Heavy-duty offshore reel for targeting large game fish from a boat.",
        "reels",
        "8999.00",
        4,
        "shimano-tiagra.avif",
    ),
    (
        "Berkley ProSpec Chrome Monofilament",
        "Orange professional-grade monofilament line for dependable "
        "everyday rigging.",
        "line",
        "499.00",
        18,
        "berkley-prospec.jpg",
    ),
    (
        "Berkley Trilene Big Game Braid",
        "Blue braided fishing line from the Trilene Big Game range.",
        "line",
        "699.00",
        14,
        "berkley-trilene.jpg",
    ),
    (
        "Daiwa J-Braid Grand X8",
        "Island Blue eight-strand braided line from Daiwa's J-Braid Grand "
        "range.",
        "line",
        "549.00",
        20,
        "daiwa-jbraid.jpg",
    ),
    (
        "SpiderWire Stealth Blue Camo Braid",
        "Retail pack of low-visibility Blue Camo braided fishing line.",
        "line",
        "599.00",
        16,
        "spiderwire-boxed.jpg",
    ),
    (
        "SpiderWire Stealth Blue Camo Bulk Spool",
        "Bulk spool of SpiderWire Stealth Blue Camo braided line.",
        "line",
        "1299.00",
        8,
        "spiderwire-spool.jpg",
    ),
    (
        "Yo-Zuri SuperBraid PE Line 30 lb",
        "Blue 30 lb braided PE line in a 300-yard pack, as shown on "
        "the label.",
        "line",
        "649.00",
        12,
        "yozuri-superbraid.jpg",
    ),
]


class Command(BaseCommand):
    """Populate a demonstration vendor and fishing catalogue."""

    help = (
        "Create or refresh the Reel Deals demonstration vendor and products."
    )

    def handle(self, *args, **options):
        """Create or refresh the demo store and products."""
        vendor, created = User.objects.get_or_create(
            username="reelvendor",
            defaults={"email": "vendor@reeldeals.local"},
        )
        if created:
            vendor.set_password("ReelDeals2026!")
            vendor.save(update_fields=["password"])
        vendor.profile.role = Profile.VENDOR
        vendor.profile.save()
        vendor.groups.add(Group.objects.get(name="Vendors"))

        store, _ = Store.objects.update_or_create(
            vendor=vendor,
            name="Tight Lines Tackle",
            defaults={
                "description": (
                    "Quality reels and dependable fishing equipment for "
                    "South African anglers."
                )
            },
        )

        for number, (
            name,
            description,
            category,
            price,
            stock,
            filename,
        ) in enumerate(PRODUCTS, 1):
            Product.objects.update_or_create(
                store=store,
                name=name,
                defaults={
                    "description": description,
                    "category": category,
                    "price": price,
                    "stock": stock,
                    "is_active": True,
                    "image": f"p/{number}.{filename.rsplit('.', 1)[-1]}",
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo vendor ready with {len(PRODUCTS)} products: reelvendor"
            )
        )
