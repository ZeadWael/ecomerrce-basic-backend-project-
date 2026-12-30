from apps.base_test import StoreTestCase


class OrderTests(StoreTestCase):
    def test_checkout_reduces_stock_empties_cart_and_keeps_price(self):
        order_id = self.place_order(2)
        self.assertEqual(self.stock(), 3)
        self.assertEqual(self.client.get("/api/cart/").data["items"], [])

        self.product.price = "999.00"
        self.product.save()
        order = self.client.get(f"/api/orders/{order_id}/").data
        self.assertEqual(order["total"], "200.00")

    def test_empty_cart_cannot_check_out(self):
        self.assertEqual(self.checkout().status_code, 400)

    def test_failed_checkout_changes_nothing(self):
        self.add_to_cart(3)
        self.product.stock = 1
        self.product.save()
        self.assertEqual(self.checkout().status_code, 400)
        self.assertEqual(self.stock(), 1)
        self.assertEqual(self.client.get("/api/orders/").data["count"], 0)

    def test_cannot_ship_to_another_users_address(self):
        self.add_to_cart()
        theirs = self.make_address(self.other)
        response = self.client.post("/api/orders/", {"address": theirs.pk})
        self.assertEqual(response.status_code, 400)

    def test_cancel_restores_stock_only_once(self):
        url = f"/api/orders/{self.place_order(2)}/cancel/"
        self.assertEqual(self.client.post(url).status_code, 200)
        self.assertEqual(self.client.post(url).status_code, 400)
        self.assertEqual(self.stock(), 5)

    def test_orders_are_private(self):
        order_id = self.place_order()
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(f"/api/orders/{order_id}/").status_code, 404)
        self.assertEqual(self.client.post(f"/api/orders/{order_id}/cancel/").status_code, 404)

    def test_only_staff_change_status_and_transitions_are_checked(self):
        url = f"/api/orders/{self.place_order()}/status/"
        self.assertEqual(self.client.post(url, {"status": "cancelled"}).status_code, 403)
        self.client.force_authenticate(self.staff)
        self.assertEqual(self.client.post(url, {"status": "delivered"}).status_code, 400)

    def test_admin_action_cancels_and_restores_stock(self):
        order_id = self.place_order(2)
        self.staff.is_superuser = True
        self.staff.save()
        self.client.force_login(self.staff)
        self.client.post(
            "/admin/orders/order/",
            {"action": "mark_cancelled", "_selected_action": [order_id]},
        )
        self.assertEqual(self.stock(), 5)
