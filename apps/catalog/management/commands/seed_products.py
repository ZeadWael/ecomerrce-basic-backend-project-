from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.catalog.models import Category, Product

SAMPLE = {
    "Electronics": [("Wireless Mouse", "250.00", 40), ("USB-C Charger", "400.00", 25)],
    "Books": [("Python Basics", "320.00", 15), ("Django in Practice", "450.00", 10)],
    "Clothing": [("Cotton T-Shirt", "180.00", 60)],
}


class Command(BaseCommand):
    help = "Add sample categories and products. Safe to run more than once."

    def handle(self, *args, **options):
        for category_name, products in SAMPLE.items():
            category, _ = Category.objects.get_or_create(
                slug=slugify(category_name), defaults={"name": category_name}
            )
            for name, price, stock in products:
                Product.objects.get_or_create(
                    slug=slugify(name),
                    defaults={
                        "category": category,
                        "name": name,
                        "price": price,
                        "stock": stock,
                    },
                )
        self.stdout.write(self.style.SUCCESS("Sample products are ready."))
