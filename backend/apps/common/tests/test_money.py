from decimal import Decimal

from django.test import SimpleTestCase

from apps.common.money import from_cents, quantize_money, to_cents
from apps.common.enums import SaleStatus


class MoneyHelpersTests(SimpleTestCase):
    def test_round_trip_cents(self):
        cents = to_cents(10.015)
        self.assertEqual(cents, 1002)
        self.assertEqual(from_cents(cents), Decimal("10.02"))

    def test_invalid_value_raises(self):
        with self.assertRaises(ValueError):
            to_cents("not-a-number")


class EnumTests(SimpleTestCase):
    def test_sale_status_values(self):
        self.assertEqual(SaleStatus.PAID.value, "paid")
        self.assertIn("open", {s.value for s in SaleStatus})
