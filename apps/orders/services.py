"""Order rules live here so the API and the admin behave the same way."""

from django.db import transaction
from django.db.models import F
from rest_framework.exceptions import ValidationError

from apps.cart.services import get_cart
from apps.catalog.models import Product

from .models import Order, OrderItem

Status = Order.Status

# Changes an administrator may make. Paid and confirmed are set only by payment.
ADMIN_TRANSITIONS = {
    Status.PENDING: {Status.CANCELLED},
    Status.PAID: {Status.SHIPPED, Status.CANCELLED},
    Status.CONFIRMED: {Status.SHIPPED, Status.CANCELLED},
    Status.SHIPPED: {Status.DELIVERED},
    Status.DELIVERED: set(),
    Status.CANCELLED: set(),
}


@transaction.atomic
def checkout(user, address):
    cart = get_cart(user)
    items = list(cart.items.all())
    if not items:
        raise ValidationError({"detail": "Your cart is empty."})

    products = Product.objects.select_for_update().in_bulk([i.product_id for i in items])
    order = Order.objects.create(
        user=user,
        shipping_name=address.full_name,
        shipping_phone=address.phone,
        shipping_address=", ".join(
            p for p in (address.street, address.city, address.postal_code, address.country) if p
        ),
    )

    total = 0
    for item in items:
        product = products[item.product_id]
        if not product.is_active:
            raise ValidationError({"detail": f"{product.name} is no longer available."})
        if item.quantity > product.stock:
            raise ValidationError(
                {"detail": f"Only {product.stock} of {product.name} left in stock."}
            )
        product.stock -= item.quantity
        product.save(update_fields=["stock"])
        line = OrderItem.objects.create(
            order=order,
            product=product,
            product_name=product.name,
            unit_price=product.price,
            quantity=item.quantity,
        )
        total += line.subtotal

    order.total = total
    order.save(update_fields=["total"])
    cart.items.all().delete()
    return order


def lock_order(order_id):
    """Fetch an order and lock it. Must be called inside a transaction."""
    return Order.objects.select_for_update().get(pk=order_id)


def _restore_stock(order):
    for item in order.items.all():
        Product.objects.filter(pk=item.product_id).update(stock=F("stock") + item.quantity)


def _apply_status(order, new_status):
    from apps.payments.services import on_order_status_change

    order.status = new_status
    order.save(update_fields=["status"])
    if new_status == Status.CANCELLED:
        _restore_stock(order)
    on_order_status_change(order)


@transaction.atomic
def cancel_by_customer(order_id):
    order = lock_order(order_id)
    if order.status != Status.PENDING:
        raise ValidationError({"detail": "Only pending orders can be cancelled."})
    _apply_status(order, Status.CANCELLED)
    return order


@transaction.atomic
def change_status(order_id, new_status):
    order = lock_order(order_id)
    if new_status not in ADMIN_TRANSITIONS[order.status]:
        raise ValidationError(
            {"status": f"Cannot change an order from {order.status} to {new_status}."}
        )
    _apply_status(order, new_status)
    return order
