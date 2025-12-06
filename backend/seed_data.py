"""
Seed database with sample data for demonstration.
Run: python manage.py shell < seed_data.py
"""

from django.contrib.auth import get_user_model
from apps.inventory.models import Item
from apps.sales.models import Sale, SaleLine, Coupon
from apps.rentals.models import Rental, RentalItem
from apps.payments.models import Payment
from apps.common.models import AuditLog
from decimal import Decimal
from django.utils import timezone
from datetime import timedelta

User = get_user_model()

print("🌱 Seeding database with sample data...")

# Create users
admin_user, _ = User.objects.get_or_create(
    username="admin",
    defaults={
        "email": "admin@pos.local",
        "is_staff": True,
        "is_superuser": True,
        "role": "admin",
    }
)
admin_user.set_password("admin123")
admin_user.save()

cashier1, _ = User.objects.get_or_create(
    username="cashier1",
    defaults={
        "email": "cashier1@pos.local",
        "first_name": "John",
        "last_name": "Doe",
        "role": "cashier",
        "phone": "555-0101",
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
        "role": "cashier",
        "phone": "555-0102",
    }
)
cashier2.set_password("cashier123")
cashier2.save()

print(f"✓ Created {User.objects.count()} users")

# Create items
items_data = [
    ("Laptop", Decimal("899.99"), 15),
    ("Wireless Mouse", Decimal("29.99"), 50),
    ("Keyboard", Decimal("79.99"), 30),
    ("Monitor 24-inch", Decimal("199.99"), 20),
    ("USB Cable", Decimal("9.99"), 100),
    ("Headphones", Decimal("149.99"), 25),
    ("Webcam", Decimal("89.99"), 18),
    ("External Hard Drive 1TB", Decimal("69.99"), 40),
    ("HDMI Cable", Decimal("14.99"), 75),
    ("Desk Lamp", Decimal("39.99"), 35),
]

created_items = []
for name, price, qty in items_data:
    item, _ = Item.objects.get_or_create(
        name=name,
        defaults={
            "unit_price": price,
            "quantity_on_hand": qty,
        }
    )
    created_items.append(item)

print(f"✓ Created {Item.objects.count()} inventory items")

# Create coupons
coupons_data = [
    ("SAVE10", "percent", Decimal("10"), "10% Off"),
    ("SAVE20", "percent", Decimal("20"), "20% Off - Special"),
    ("FLAT50", "fixed", Decimal("50"), "$50 Off Purchase"),
    ("WELCOME15", "percent", Decimal("15"), "Welcome Discount"),
]

for code, disc_type, value, desc in coupons_data:
    Coupon.objects.get_or_create(
        code=code,
        defaults={
            "discount_type": disc_type,
            "value": value,
            "description": desc,
            "valid_from": timezone.now() - timedelta(days=30),
            "valid_to": timezone.now() + timedelta(days=30),
        }
    )

print(f"✓ Created {Coupon.objects.count()} coupons")

# Create sales
sale1 = Sale.objects.create(
    total_amount=Decimal("979.98"),
    status="completed",
    created_by=cashier1,
)
SaleLine.objects.create(
    sale=sale1,
    item=created_items[0],  # Laptop
    quantity=1,
    unit_price=created_items[0].unit_price,
)
SaleLine.objects.create(
    sale=sale1,
    item=created_items[1],  # Mouse
    quantity=2,
    unit_price=created_items[1].unit_price,
)
Payment.objects.create(
    sale=sale1,
    method="credit_card",
    amount=sale1.total_amount,
)

sale2 = Sale.objects.create(
    total_amount=Decimal("289.97"),
    status="completed",
    created_by=cashier2,
)
SaleLine.objects.create(
    sale=sale2,
    item=created_items[3],  # Monitor
    quantity=1,
    unit_price=created_items[3].unit_price,
)
SaleLine.objects.create(
    sale=sale2,
    item=created_items[2],  # Keyboard
    quantity=1,
    unit_price=created_items[2].unit_price,
)
Payment.objects.create(
    sale=sale2,
    method="cash",
    amount=sale2.total_amount,
)

sale3 = Sale.objects.create(
    total_amount=Decimal("159.98"),
    status="pending",
    created_by=cashier1,
)
SaleLine.objects.create(
    sale=sale3,
    item=created_items[5],  # Headphones
    quantity=1,
    unit_price=created_items[5].unit_price,
)

print(f"✓ Created {Sale.objects.count()} sales")

# Create rentals
rental1 = Rental.objects.create(
    customer_phone="555-1234",
    status="open",
    created_by=cashier1,
)
RentalItem.objects.create(
    rental=rental1,
    item=created_items[0],  # Laptop
    due_at=timezone.now() + timedelta(days=7),
)
RentalItem.objects.create(
    rental=rental1,
    item=created_items[1],  # Mouse
    due_at=timezone.now() + timedelta(days=7),
)

rental2 = Rental.objects.create(
    customer_phone="555-5678",
    status="closed",
    created_by=cashier2,
    closed_at=timezone.now() - timedelta(days=2),
)
rental_item = RentalItem.objects.create(
    rental=rental2,
    item=created_items[6],  # Webcam
    due_at=timezone.now() - timedelta(days=5),
    returned_at=timezone.now() - timedelta(days=2),
    returned_flag=True,
)

print(f"✓ Created {Rental.objects.count()} rentals")

# Create audit logs
AuditLog.objects.create(
    actor=admin_user,
    action="auth.login",
    entity="user",
    entity_id=str(admin_user.id),
    metadata={"ip": "127.0.0.1"},
)

AuditLog.objects.create(
    actor=cashier1,
    action="sale.created",
    entity="sale",
    entity_id=str(sale1.id),
    metadata={"total": str(sale1.total_amount), "items": 2},
)

AuditLog.objects.create(
    actor=cashier2,
    action="rental.opened",
    entity="rental",
    entity_id=str(rental1.id),
    metadata={"customer": "555-1234", "items": 2},
)

AuditLog.objects.create(
    actor=cashier2,
    action="rental.closed",
    entity="rental",
    entity_id=str(rental2.id),
    metadata={"customer": "555-5678"},
)

print(f"✓ Created {AuditLog.objects.count()} audit log entries")

print("\n✅ Database seeded successfully!")
print(f"\n📊 Summary:")
print(f"   Users: {User.objects.count()}")
print(f"   Items: {Item.objects.count()}")
print(f"   Coupons: {Coupon.objects.count()}")
print(f"   Sales: {Sale.objects.count()}")
print(f"   Rentals: {Rental.objects.count()}")
print(f"   Audit Logs: {AuditLog.objects.count()}")
print("\n🔑 Login credentials:")
print("   Admin: admin / admin123")
print("   Cashier: cashier1 / cashier123")
