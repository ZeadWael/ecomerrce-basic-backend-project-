from apps.base_test import StoreTestCase
from apps.orders.models import Order
from apps.payments.models import Payment


class PaymentTests(StoreTestCase):
    def pay(self, order_id, method="card", **extra):
        return self.client.post("/api/payments/", {"order": order_id, "method": method, **extra})

    def set_status(self, order_id, status):
        self.client.force_authenticate(self.staff)
        return self.client.post(f"/api/orders/{order_id}/status/", {"status": status})

    def test_card_payment_marks_order_paid_and_cannot_repeat(self):
        order_id = self.place_order()
        self.assertEqual(self.pay(order_id).data["status"], "completed")
        self.assertEqual(Order.objects.get(pk=order_id).status, "paid")
        self.assertEqual(self.pay(order_id).status_code, 400)

    def test_failed_payment_can_be_retried(self):
        order_id = self.place_order()
        self.assertEqual(self.pay(order_id, simulate_failure=True).data["status"], "failed")
        self.assertEqual(self.pay(order_id).data["status"], "completed")
        self.assertEqual(Payment.objects.count(), 1)

    def test_cash_payment_completes_on_delivery(self):
        order_id = self.place_order()
        self.assertEqual(self.pay(order_id, "cod").data["status"], "pending")
        self.set_status(order_id, "shipped")
        self.set_status(order_id, "delivered")
        self.assertEqual(Payment.objects.get().status, "completed")

    def test_cancelling_a_paid_order_refunds_it(self):
        order_id = self.place_order()
        self.pay(order_id)
        self.assertEqual(self.set_status(order_id, "cancelled").status_code, 200)
        self.assertEqual(Payment.objects.get().status, "refunded")
        self.assertEqual(self.stock(), 5)

    def test_cannot_pay_another_users_order(self):
        order_id = self.place_order()
        self.client.force_authenticate(self.other)
        self.assertEqual(self.pay(order_id).status_code, 400)
