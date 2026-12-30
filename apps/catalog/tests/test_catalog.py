from django.core.management import call_command

from apps.base_test import StoreTestCase
from apps.catalog.models import Product


class CatalogTests(StoreTestCase):
    def test_anyone_can_browse_and_filter(self):
        self.client.force_authenticate(None)
        count = lambda query: self.client.get(f"/api/products/?{query}").data["count"]
        self.assertEqual(count("category=books"), 1)
        self.assertEqual(count("search=djan"), 1)
        self.assertEqual(count("min_price=200"), 0)

    def test_only_staff_can_add_products(self):
        data = {"category": "books", "name": "New", "slug": "new", "price": "10.00"}
        self.assertEqual(self.client.post("/api/products/", data).status_code, 403)
        self.client.force_authenticate(self.staff)
        self.assertEqual(self.client.post("/api/products/", data).status_code, 201)

    def test_inactive_products_are_hidden_from_customers(self):
        Product.objects.update(is_active=False)
        self.assertEqual(self.client.get("/api/products/django/").status_code, 404)

    def test_category_with_products_cannot_be_deleted(self):
        self.client.force_authenticate(self.staff)
        self.assertEqual(self.client.delete("/api/categories/books/").status_code, 409)

    def test_seed_command_can_run_twice(self):
        call_command("seed_products", verbosity=0)
        total = Product.objects.count()
        call_command("seed_products", verbosity=0)
        self.assertEqual(Product.objects.count(), total)
