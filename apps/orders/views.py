from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from . import services
from .models import Order
from .serializers import CheckoutSerializer, OrderSerializer, StatusSerializer


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer

    def get_queryset(self):
        orders = Order.objects.prefetch_related("items")
        if self.request.user.is_staff:
            return orders
        return orders.filter(user=self.request.user)

    def create(self, request):
        """Checkout: turn the cart into an order."""
        serializer = CheckoutSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        order = services.checkout(request.user, serializer.validated_data["address"])
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = services.cancel_by_customer(self.get_object().pk)
        return Response(OrderSerializer(order).data)

    @action(
        detail=True,
        methods=["post"],
        url_path="status",
        permission_classes=[permissions.IsAdminUser],
    )
    def set_status(self, request, pk=None):
        serializer = StatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = services.change_status(self.get_object().pk, serializer.validated_data["status"])
        return Response(OrderSerializer(order).data)
