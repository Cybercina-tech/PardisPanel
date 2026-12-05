"""Add the US dollar (دلار, USD -> IRT) to the Other-currencies category, top of its list.

The other-currencies banner now carries a dollar row above the euro. Mirrors the sibling
rows (euro, dirham, lira): same trade direction, toman as the counter currency.
Skipped for a category that already has a USD row.
"""

from django.db import migrations
from django.db.models import Q

OTHER_CATEGORY_MARK = "سایر"
NAME, SLUG = "دلار", "dollar"


def forwards(apps, schema_editor):
    Category = apps.get_model("category", "Category")
    Currency = apps.get_model("category", "Currency")
    PriceType = apps.get_model("category", "PriceType")
    categories = Category._base_manager.filter(name__contains=OTHER_CATEGORY_MARK)
    if not categories.exists():
        return
    usd, _ = Currency.objects.get_or_create(code="USD", defaults={"name": "US Dollar", "symbol": "$"})
    irt, _ = Currency.objects.get_or_create(code="IRT", defaults={"name": "Iranian Toman", "symbol": "IRT"})
    for category in categories:
        rows = PriceType._base_manager.filter(category=category)
        if rows.filter(Q(source_currency=usd) | Q(target_currency=usd) | Q(name=NAME)).exists():
            continue
        sibling = rows.filter(source_currency__code__in=("EUR", "AED", "TRY")).order_by("order", "id").first()
        PriceType._base_manager.create(
            category=category,
            name=NAME,
            slug=SLUG if not rows.filter(slug=SLUG).exists() else f"{SLUG}-usd",
            source_currency=usd,
            target_currency=irt,
            trade_type=sibling.trade_type if sibling else "buy",
            order=0,
            is_active=True,
        )


def backwards(apps, schema_editor):
    PriceType = apps.get_model("category", "PriceType")
    PriceType._base_manager.filter(
        category__name__contains=OTHER_CATEGORY_MARK,
        name=NAME,
        source_currency__code="USD",
        price_histories__isnull=True,
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("category", "0015_drop_tether_from_captions"),
        ("change_price", "0001_initial"),
    ]

    operations = [migrations.RunPython(forwards, backwards)]
