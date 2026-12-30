"""Shared test setup."""

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from apps.accounts.models import Address
from apps.catalog.models import Category, Product

User = get_user_model()


class StoreTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="buyer", email="buyer@example.com", password="test-pass-123!"
        )
        self.other = User.objects.create_user(
            username="other", email="other@example.com", password="test-pass-123!"
        )
        self.staff = User.objects.create_user(
            username="boss", email="boss@example.com", password="test-pass-123!", is_staff=True
        )
        self.category = Category.objects.create(name="Books", slug="books")
        self.product = Product.objects.create(
            category=self.category, name="Django", slug="django", price="100.00", stock=5
        )
        self.address = self.make_address(self.user)
        self.client.force_authenticate(self.user)

    def make_address(self, user):
        return Address.objects.create(
            user=user, full_name="Test User", phone="0100", street="1 Street",
            city="Cairo", country="Egypt",
        )

    def add_to_cart(self, quantity=2):
        return self.client.post(
            "/api/cart/items/", {"product": self.product.pk, "quantity": quantity}
        )

    def checkout(self):
        return self.client.post("/api/orders/", {"address": self.address.pk})

    def place_order(self, quantity=2):
        self.add_to_cart(quantity)
        return self.checkout().data["id"]

    def stock(self):
        self.product.refresh_from_db()
        return self.product.stock
