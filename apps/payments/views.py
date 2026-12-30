from rest_framework import status, viewsets
from rest_framework.response import Response

from . import services
from .models import Payment
from .serializers import PaymentSerializer, PaySerializer


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PaymentSerializer

    def get_queryset(self):
        if self.request.user.is_staff:
            return Payment.objects.all()
        return Payment.objects.filter(order__user=self.request.user)

    def create(self, request):
        serializer = PaySerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        payment = services.pay(data["order"].pk, data["method"], data["simulate_failure"])
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)
