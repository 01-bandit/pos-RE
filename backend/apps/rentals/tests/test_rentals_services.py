from decimal import Decimal

from django.test import TestCase

from apps.accounts.models import Account
from apps.common.models import AuditLog
from apps.inventory.models import Item
from apps.rentals.models import Rental
from apps.rentals.services import RentalItemInput, open_rental, return_items


class RentalServiceTests(TestCase):
    def setUp(self):
        self.user = Account.objects.create_user(username="rent", password="x")
        self.item1 = Item.objects.create(sku="R-1", name="Tool", unit_price=Decimal("5"), quantity_on_hand=2)
        self.item2 = Item.objects.create(sku="R-2", name="Kit", unit_price=Decimal("3"), quantity_on_hand=1)

    def test_open_rental_decrements_inventory(self):
        rental = open_rental(
            customer_phone="123", created_by=self.user, items=[RentalItemInput(item_id=self.item1.id, quantity=1)]
        )
        self.item1.refresh_from_db()
        self.assertEqual(self.item1.quantity_on_hand, 1)
        self.assertEqual(rental.items.count(), 1)
        self.assertEqual(AuditLog.objects.filter(action="rental_opened").count(), 1)

    def test_return_items_marks_returned_and_closes(self):
        rental = open_rental(
            customer_phone="123", created_by=self.user, items=[RentalItemInput(item_id=self.item2.id, quantity=1)]
        )
        return_items(rental=rental, item_ids=[self.item2.id], processed_by=self.user)
        rental.refresh_from_db()
        self.item2.refresh_from_db()
        self.assertEqual(self.item2.quantity_on_hand, 1)
        self.assertEqual(rental.status, "closed")
        self.assertEqual(AuditLog.objects.filter(action="rental_closed").count(), 1)
