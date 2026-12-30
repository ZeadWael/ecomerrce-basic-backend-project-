from apps.base_test import StoreTestCase


class CartTests(StoreTestCase):
    def test_adding_twice_increases_quantity(self):
        self.add_to_cart(2)
        self.add_to_cart(1)
        cart = self.client.get("/api/cart/").data
        self.assertEqual(cart["items"][0]["quantity"], 3)
        self.assertEqual(cart["total"], "300.00")

    def test_cannot_exceed_stock(self):
        self.assertEqual(self.add_to_cart(6).status_code, 400)

    def test_update_and_remove_item(self):
        item = self.add_to_cart(1).data["id"]
        url = f"/api/cart/items/{item}/"
        self.assertEqual(self.client.patch(url, {"quantity": 4}).data["quantity"], 4)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_cannot_touch_another_users_item(self):
        item = self.add_to_cart(1).data["id"]
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.delete(f"/api/cart/items/{item}/").status_code, 404)

    def test_login_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/cart/").status_code, 401)
