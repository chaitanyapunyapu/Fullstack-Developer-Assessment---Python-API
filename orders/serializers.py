from decimal import Decimal

from rest_framework import serializers

from .models import Item, Order, OrderItem, Payment


class ItemInfoSerializer(serializers.ModelSerializer):
    category = serializers.CharField(source="category.name")
    menu = serializers.CharField(source="menu.name")

    class Meta:
        model = Item
        fields = ["id", "name", "category", "menu"]


class OrderItemSerializer(serializers.ModelSerializer):
    item = ItemInfoSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "item", "size", "price", "quantity", "line_total"]


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "payment_id",
            "payment_date",
            "amount_due",
            "tips",
            "discount",
            "total_paid",
            "payment_type",
            "payment_status",
        ]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)
    order_total = serializers.SerializerMethodField()
    total_paid = serializers.SerializerMethodField()
    balance_due = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            "id",
            "order_date",
            "status",
            "items",
            "payments",
            "order_total",
            "total_paid",
            "balance_due",
        ]

    def get_order_total(self, obj: Order):
        total = sum((oi.line_total for oi in obj.items.all()), Decimal("0"))
        return total

    def get_total_paid(self, obj: Order):
        total = sum((p.total_paid for p in obj.payments.all()), Decimal("0"))
        return total

    def get_balance_due(self, obj: Order):
        return self.get_order_total(obj) - self.get_total_paid(obj)


