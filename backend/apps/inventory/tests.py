from django.test import TestCase

from apps.inventory.models import Item


class InventorySmokeTest(TestCase):
    def test_item_str(self):
        item = Item(sku="ABC123", name="Sample", unit_price=10, quantity_on_hand=5)
        self.assertIn("ABC123", str(item))
