from rest_framework.routers import SimpleRouter

from . import views

router = SimpleRouter()
router.register("", views.PaymentViewSet, basename="payment")

urlpatterns = router.urls
