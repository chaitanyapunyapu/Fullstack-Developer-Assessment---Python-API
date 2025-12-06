import csv
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from django.core.management.base import BaseCommand

from orders.models import Category, Item, Menu, Order, OrderItem, Payment


class Command(BaseCommand):
    help = "Seed the database with sample data from CSV files based on the assessment PDF."

    def handle(self, *args, **options):
        if Menu.objects.exists():
            self.stdout.write(self.style.WARNING("Sample data already exists. Skipping."))
            return

        # Get the directory where this command file is located
        command_dir = Path(__file__).parent

        # Menus
        menus = Menu.objects.bulk_create([
            Menu(id=1, name="Food"),
            Menu(id=2, name="Drinks"),
        ])
        food = menus[0]
        drinks = menus[1]

        # Categories
        categories = Category.objects.bulk_create([
            Category(id=1, name="Starters", menu=food),
            Category(id=2, name="Soft Drinks", menu=drinks),
            Category(id=3, name="Mains", menu=food),
            Category(id=4, name="Desserts", menu=drinks),
            Category(id=5, name="Hot Drinks", menu=drinks),
        ])
        cat_map = {cat.id: cat for cat in categories}
        menu_map = {1: food, 2: drinks}

        # Items - read from CSV
        menu_csv_path = command_dir / "menu_items.csv"
        items = []
        item_map = {}

        with open(menu_csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                item_id = int(row['Item ID'])
                category = cat_map[int(row['Cat ID'])]
                menu = menu_map[int(row['Menu ID'])]

                item = Item(
                    id=item_id,
                    name=row['Item Name'],
                    category=category,
                    menu=menu,
                    size_desc=row['Size'] if row['Size'] else '',
                    price_desc=row['Price'] if row['Price'] else '',
                )
                items.append(item)

        Item.objects.bulk_create(items)
        # Refresh items to get IDs and create mapping
        item_map = {item.id: item for item in Item.objects.all()}

        # Orders - extract unique orders from orders_history.csv
        orders_csv_path = command_dir / "orders_history.csv"
        order_data = {}

        with open(orders_csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                order_id = int(row['Order ID'])
                order_date_str = row['Order Date']
                # Parse date: "01 Oct 2025" -> date(2025, 10, 1)
                order_date = datetime.strptime(order_date_str, "%d %b %Y").date()
                status = row['Order Status']

                if order_id not in order_data:
                    order_data[order_id] = {
                        'order_date': order_date,
                        'status': status
                    }

        orders = []
        for order_id, data in order_data.items():
            orders.append(Order(id=order_id, order_date=data['order_date'], status=data['status']))

        Order.objects.bulk_create(orders)
        order_map = {order.id: order for order in Order.objects.all()}

        # Order Items - read from CSV
        order_items = []

        with open(orders_csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                order_id = int(row['Order ID'])
                item_id = int(row['Item ID'])
                size = row['Size'] if row['Size'] else ''
                price = Decimal(row['Price'])
                quantity = int(row['Qty'])
                line_total = Decimal(row['Total'])

                order_items.append(OrderItem(
                    order=order_map[order_id],
                    item=item_map[item_id],
                    size=size,
                    price=price,
                    quantity=quantity,
                    line_total=line_total,
                ))

        OrderItem.objects.bulk_create(order_items)

        # Payments - read from CSV
        payments_csv_path = command_dir / "payments.csv"
        payments = []

        with open(payments_csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                payment_id = int(row['Payment ID'])
                payment_date_str = row['Payment Date']
                payment_date = datetime.strptime(payment_date_str, "%d %b %Y").date()
                order_id = int(row['Order ID'])
                amount_due = Decimal(row['Amount Due'])
                tips = Decimal(row['Tips'])
                discount = Decimal(row['Discount'])
                total_paid = Decimal(row['Total Paid'])
                payment_type = row['Payment Type']
                payment_status = row['Payment Status']

                payments.append(Payment(
                    payment_id=payment_id,
                    payment_date=payment_date,
                    order=order_map[order_id],
                    amount_due=amount_due,
                    tips=tips,
                    discount=discount,
                    total_paid=total_paid,
                    payment_type=payment_type,
                    payment_status=payment_status,
                ))

        Payment.objects.bulk_create(payments)

        self.stdout.write(self.style.SUCCESS("Sample data created successfully from CSV files."))
