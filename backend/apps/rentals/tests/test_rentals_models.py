from django.test import TestCase

from apps.inventory.models import Item
from apps.rentals.models import Rental, RentalItem, ReturnEvent


class RentalModelTests(TestCase):
    def test_rental_and_item_link(self):
        rental = Rental.objects.create(customer_phone="1234567890")
        item = Item.objects.create(sku="SKU-9", name="Widget", unit_price=1, quantity_on_hand=2)
        rental_item = RentalItem.objects.create(rental=rental, item=item)
        self.assertEqual(rental.items.count(), 1)
        self.assertFalse(rental_item.is_returned)

    def test_return_event_marks_returned(self):
        rental = Rental.objects.create(customer_phone="9876543210")
        item = Item.objects.create(sku="SKU-8", name="Gadget", unit_price=2, quantity_on_hand=5)
        rental_item = RentalItem.objects.create(rental=rental, item=item)
        ReturnEvent.objects.create(rental_item=rental_item)
        self.assertEqual(rental_item.return_events.count(), 1)
