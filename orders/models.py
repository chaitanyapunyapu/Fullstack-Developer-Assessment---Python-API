from django.db import models


class Menu(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100)

    def __str__(self) -> str:
        return self.name


class Category(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100)
    menu = models.ForeignKey(Menu, related_name="categories", on_delete=models.CASCADE)

    def __str__(self) -> str:
        return self.name


class Item(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100)
    category = models.ForeignKey(
        Category, related_name="items", on_delete=models.CASCADE
    )
    menu = models.ForeignKey(Menu, related_name="items", on_delete=models.CASCADE)
    # From Menu sheet, kept as descriptive strings (source of truth is Orders)
    size_desc = models.CharField(max_length=100, blank=True, null=True)
    price_desc = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self) -> str:
        return self.name


class Order(models.Model):
    id = models.IntegerField(primary_key=True)
    order_date = models.DateField()
    status = models.CharField(max_length=50, default="Completed")

    def __str__(self) -> str:
        return f"Order {self.id}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, related_name="items", on_delete=models.CASCADE
    )
    item = models.ForeignKey(
        Item, related_name="order_items", on_delete=models.CASCADE
    )
    size = models.CharField(max_length=20, blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=4)
    quantity = models.IntegerField()
    line_total = models.DecimalField(max_digits=10, decimal_places=4)

    def __str__(self) -> str:
        return f"{self.item.name} x{self.quantity} (Order {self.order_id})"


class Payment(models.Model):
    payment_id = models.IntegerField()
    payment_date = models.DateField()
    order = models.ForeignKey(
        Order, related_name="payments", on_delete=models.CASCADE
    )
    amount_due = models.DecimalField(max_digits=10, decimal_places=4)
    tips = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    discount = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    total_paid = models.DecimalField(max_digits=10, decimal_places=4)
    payment_type = models.CharField(max_length=20)
    payment_status = models.CharField(max_length=20)

    def __str__(self) -> str:
        return f"Payment {self.payment_id} for Order {self.order_id}"


