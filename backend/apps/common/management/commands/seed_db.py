from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.inventory.models import Item
from apps.sales.models import Sale, SaleLine, Coupon
from apps.rentals.models import Rental, RentalItem
from apps.payments.models import Payment
from apps.common.models import AuditLog
from decimal import Decimal
from django.utils import timezone
from datetime import timedelta


class Command(BaseCommand):
    help = 'Seed database with sample data'

    def handle(self, *args, **options):
        User = get_user_model()

        self.stdout.write("🌱 Seeding database with sample data...")

        # Create users
        cashier1, _ = User.objects.get_or_create(
            username="cashier1",
            defaults={
                "email": "cashier1@pos.local",
                "first_name": "John",
                "last_name": "Doe",
            }
        )
        cashier1.set_password("cashier123")
        cashier1.save()

        cashier2, _ = User.objects.get_or_create(
            username="cashier2",
            defaults={
                "email": "cashier2@pos.local",
                "first_name": "Jane",
                "last_name": "Smith",
            }
        )
        cashier2.set_password("cashier123")
        cashier2.save()

        admin_user = User.objects.filter(username="admin").first()

        self.stdout.write(f"✓ Users: {User.objects.count()}")

        # Create items
        items_data = [
            ("ITEM-001", "Laptop Dell XPS 15", Decimal("899.99"), 15),
            ("ITEM-002", "Wireless Mouse Logitech", Decimal("29.99"), 50),
            ("ITEM-003", "Mechanical Keyboard", Decimal("79.99"), 30),
            ("ITEM-004", "Monitor 24-inch Samsung", Decimal("199.99"), 20),
            ("ITEM-005", "USB-C Cable 2m", Decimal("9.99"), 100),
            ("ITEM-006", "Noise Cancelling Headphones", Decimal("149.99"), 25),
            ("ITEM-007", "HD Webcam 1080p", Decimal("89.99"), 18),
            ("ITEM-008", "External Hard Drive 1TB", Decimal("69.99"), 40),
            ("ITEM-009", "HDMI Cable 3m", Decimal("14.99"), 75),
            ("ITEM-010", "LED Desk Lamp", Decimal("39.99"), 35),
        ]

        created_items = []
        for sku, name, price, qty in items_data:
            item, _ = Item.objects.get_or_create(
                sku=sku,
                defaults={"name": name, "unit_price": price, "quantity_on_hand": qty}
            )
            created_items.append(item)

        self.stdout.write(f"✓ Items: {Item.objects.count()}")

        # Create coupons
        coupons_data = [
            ("SAVE10", "percent", Decimal("10")),
            ("SAVE20", "percent", Decimal("20")),
            ("FLAT50", "fixed", Decimal("50")),
            ("WELCOME15", "percent", Decimal("15")),
        ]

        for code, disc_type, value in coupons_data:
            Coupon.objects.get_or_create(
                code=code,
                defaults={
                    "discount_type": disc_type,
                    "value": value,
                    "starts_at": timezone.now() - timedelta(days=30),
                    "ends_at": timezone.now() + timedelta(days=30),
                }
            )

        self.stdout.write(f"✓ Coupons: {Coupon.objects.count()}")

        # Create sales
        if Sale.objects.count() == 0:
            sale1 = Sale.objects.create(
                invoice_number="INV-001",
                total_amount=Decimal("979.98"),
                status="completed",
                cashier=cashier1,
            )
            SaleLine.objects.create(
                sale=sale1, item=created_items[0], quantity=1, 
                unit_price=created_items[0].unit_price,
                line_total=created_items[0].unit_price
            )
            SaleLine.objects.create(
                sale=sale1, item=created_items[1], quantity=2, 
                unit_price=created_items[1].unit_price,
                line_total=created_items[1].unit_price * 2
            )
            Payment.objects.create(sale=sale1, method="credit_card", amount=sale1.total_amount)

            sale2 = Sale.objects.create(
                invoice_number="INV-002",
                total_amount=Decimal("289.97"),
                status="completed",
                cashier=cashier2,
            )
            SaleLine.objects.create(
                sale=sale2, item=created_items[3], quantity=1, 
                unit_price=created_items[3].unit_price,
                line_total=created_items[3].unit_price
            )
            SaleLine.objects.create(
                sale=sale2, item=created_items[2], quantity=1, 
                unit_price=created_items[2].unit_price,
                line_total=created_items[2].unit_price
            )
            Payment.objects.create(sale=sale2, method="cash", amount=sale2.total_amount)

            sale3 = Sale.objects.create(
                invoice_number="INV-003",
                total_amount=Decimal("159.98"),
                status="open",
                cashier=cashier1,
            )
            SaleLine.objects.create(
                sale=sale3, item=created_items[5], quantity=1, 
                unit_price=created_items[5].unit_price,
                line_total=created_items[5].unit_price
            )

        self.stdout.write(f"✓ Sales: {Sale.objects.count()}")

        # Create rentals
        if Rental.objects.count() == 0:
            rental1 = Rental.objects.create(
                customer_phone="555-1234",
                status="open",
                created_by=cashier1,
            )
            RentalItem.objects.create(
                rental=rental1,
                item=created_items[0],
                due_at=timezone.now() + timedelta(days=7),
            )
            RentalItem.objects.create(
                rental=rental1,
                item=created_items[1],
                due_at=timezone.now() + timedelta(days=7),
            )

            rental2 = Rental.objects.create(
                customer_phone="555-5678",
                status="closed",
                created_by=cashier2,
                closed_at=timezone.now() - timedelta(days=2),
            )
            RentalItem.objects.create(
                rental=rental2,
                item=created_items[6],
                due_at=timezone.now() - timedelta(days=5),
                returned_at=timezone.now() - timedelta(days=2),
                returned_flag=True,
            )

        self.stdout.write(f"✓ Rentals: {Rental.objects.count()}")

        # Create audit logs
        if AuditLog.objects.count() < 4 and admin_user:
            AuditLog.objects.get_or_create(
                action="auth.login",
                entity="user",
                entity_id=str(admin_user.id),
                defaults={"actor": admin_user, "metadata": {"ip": "127.0.0.1"}},
            )

            sale = Sale.objects.first()
            if sale:
                AuditLog.objects.get_or_create(
                    action="sale.created",
                    entity="sale",
                    entity_id=str(sale.id),
                    defaults={"actor": cashier1, "metadata": {"total": str(sale.total_amount)}},
                )

            rental = Rental.objects.first()
            if rental:
                AuditLog.objects.get_or_create(
                    action="rental.opened",
                    entity="rental",
                    entity_id=str(rental.id),
                    defaults={"actor": cashier1, "metadata": {"customer": "555-1234"}},
                )

        self.stdout.write(f"✓ Audit Logs: {AuditLog.objects.count()}")

        self.stdout.write(self.style.SUCCESS("\n✅ Database seeded successfully!"))
        self.stdout.write("\n🔑 Login: admin / admin123")
