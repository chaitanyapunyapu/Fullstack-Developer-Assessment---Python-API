from rest_framework import viewsets

from .models import Order
from .serializers import OrderSerializer


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Read-only endpoints to list and retrieve orders with nested items and payments.
    """

    queryset = (
        Order.objects.all()
        .prefetch_related(
            "items__item__category",
            "items__item__menu",
            "payments",
        )
        .order_by("id")
    )
    serializer_class = OrderSerializer


