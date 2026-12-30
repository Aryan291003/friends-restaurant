"""Validate a menu CSV and upsert it into the database (all-or-nothing)."""
import csv
import io

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.text import slugify

from .models import Category, MenuItem

REQUIRED = {"category", "name", "price"}


def _flag(value, default="0"):
    return (value or default).strip().lower() in {"1", "true", "yes"}


@transaction.atomic
def import_menu(text):
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff")))
    missing = REQUIRED - set(reader.fieldnames or [])
    if missing:
        raise ValueError(f"CSV is missing columns: {', '.join(sorted(missing))}")
    created = updated = 0
    for number, row in enumerate(reader, start=2):
        try:
            cat_name = row["category"].strip()
            category, _ = Category.objects.get_or_create(
                name=cat_name,
                defaults={"slug": slugify(cat_name), "icon": row.get("icon") or "",
                          "sort_order": Category.objects.count()})
            name = row["name"].strip()
            item = MenuItem.objects.filter(name=name).first()
            is_new = item is None
            item = item or MenuItem(name=name)
            item.category = category
            item.price = row["price"].strip()
            item.description = (row.get("description") or "").strip()
            item.spice_level = int(row.get("spice_level") or 0)
            item.is_vegetarian = _flag(row.get("vegetarian"))
            item.is_featured = _flag(row.get("featured"))
            item.is_alcoholic = _flag(row.get("alcoholic"))
            item.is_available = _flag(row.get("available"), "1")
            item.full_clean()
            item.save()
        except (ValidationError, ValueError, AttributeError) as exc:
            raise ValueError(f"Row {number}: {exc}") from exc
        created += is_new
        updated += not is_new
    return created, updated
