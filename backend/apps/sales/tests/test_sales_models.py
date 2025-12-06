from decimal import Decimal

from django.test import TestCase

from apps.inventory.models import Item
from apps.sales.models import Sale, SaleLine


class SalesModelTests(TestCase):
    def test_sale_str(self):
        sale = Sale.objects.create(invoice_number="INV-1", total_amount=5)
        self.assertIn("INV-1", str(sale))

    def test_sale_line_links_item(self):
        item = Item.objects.create(
            sku="SKU-1", name="Widget", unit_price=Decimal("2.50"), quantity_on_hand=5
        )
        sale = Sale.objects.create(invoice_number="INV-2", total_amount=0)
        line = SaleLine.objects.create(
            sale=sale,
            item=item,
            quantity=2,
            unit_price=item.unit_price,
            line_total=Decimal("5.00"),
        )
        self.assertEqual(line.line_total, Decimal("5.00"))
        self.assertEqual(sale.lines.count(), 1)
