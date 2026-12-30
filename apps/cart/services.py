from django.db import transaction
from rest_framework.exceptions import ValidationError

from .models import Cart, CartItem


def get_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


def check_quantity(product, quantity):
    if not product.is_active:
        raise ValidationError({"product": "This product is not available."})
    if quantity > product.stock:
        raise ValidationError({"quantity": f"Only {product.stock} left in stock."})


@transaction.atomic
def add_item(user, product, quantity):
    """Add a product to the cart, increasing the quantity if it is already there."""
    cart = get_cart(user)
    item = CartItem.objects.filter(cart=cart, product=product).first()
    new_quantity = quantity + (item.quantity if item else 0)
    check_quantity(product, new_quantity)
    if item:
        item.quantity = new_quantity
        item.save(update_fields=["quantity"])
    else:
        item = CartItem.objects.create(cart=cart, product=product, quantity=new_quantity)
    return item
