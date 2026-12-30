"""Simulated payments. No card details are collected and no money moves."""

import uuid

from django.db import transaction
from rest_framework.exceptions import ValidationError

from apps.orders.models import Order
from apps.orders.services import lock_order

from .models import Payment


@transaction.atomic
def pay(order_id, method, simulate_failure=False):
    order = lock_order(order_id)
    if order.status != Order.Status.PENDING:
        raise ValidationError({"order": "This order is not waiting for payment."})

    if method == Payment.Method.CASH:
        payment_status, order_status = Payment.Status.PENDING, Order.Status.CONFIRMED
    elif simulate_failure:
        payment_status, order_status = Payment.Status.FAILED, Order.Status.PENDING
    else:
        payment_status, order_status = Payment.Status.COMPLETED, Order.Status.PAID

    payment, _ = Payment.objects.update_or_create(
        order=order,
        defaults={
            "method": method,
            "status": payment_status,
            "amount": order.total,
            "reference": f"SIM-{uuid.uuid4().hex[:16].upper()}",
        },
    )
    order.status = order_status
    order.save(update_fields=["status"])
    return payment


def on_order_status_change(order):
    """Keep the payment in step when an order is delivered or cancelled."""
    payment = Payment.objects.filter(order=order).first()
    if not payment:
        return
    if order.status == Order.Status.DELIVERED and payment.status == Payment.Status.PENDING:
        payment.status = Payment.Status.COMPLETED
    elif order.status == Order.Status.CANCELLED:
        if payment.status == Payment.Status.COMPLETED:
            payment.status = Payment.Status.REFUNDED
        else:
            payment.status = Payment.Status.CANCELLED
    else:
        return
    payment.save(update_fields=["status", "updated_at"])
