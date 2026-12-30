from django.contrib import admin, messages
from rest_framework.exceptions import ValidationError

from . import services
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = ["product", "product_name", "unit_price", "quantity"]

    def has_add_permission(self, request, obj=None):
        return False


def status_action(new_status, label):
    @admin.action(description=label, permissions=["change"])
    def run(modeladmin, request, queryset):
        for order in queryset:
            try:
                services.change_status(order.pk, new_status)
            except ValidationError as error:
                modeladmin.message_user(
                    request, f"{order}: {error.detail['status']}", messages.ERROR
                )

    run.__name__ = f"mark_{new_status}"
    return run


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "status", "total", "created_at"]
    list_filter = ["status"]
    search_fields = ["user__username", "shipping_name"]
    # Status changes go through the actions, which keep stock and payments correct.
    readonly_fields = ["user", "status", "total", "created_at"]
    inlines = [OrderItemInline]
    actions = [
        status_action(Order.Status.SHIPPED, "Mark as shipped"),
        status_action(Order.Status.DELIVERED, "Mark as delivered"),
        status_action(Order.Status.CANCELLED, "Cancel orders"),
    ]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
