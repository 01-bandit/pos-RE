from decimal import Decimal
from datetime import datetime, timedelta, timezone

from django.test import TestCase

from apps.accounts.models import Account
from apps.common.models import AuditLog
from apps.inventory.models import Item
from apps.sales.models import Coupon, SaleLine
from apps.sales.services import (
    LineInput,
    SaleLineInput,
    calculate_totals,
    create_sale,
    increment_coupon_usage,
)


class PricingTests(TestCase):
    def setUp(self):
        self.lines = [LineInput(unit_price=Decimal("10.00"), quantity=2)]

    def test_percent_coupon(self):
        now = datetime.now(tz=timezone.utc)
        coupon = Coupon.objects.create(
            code="P10",
            discount_type="percent",
            value=Decimal("10.00"),
            starts_at=now - timedelta(days=1),
            ends_at=now + timedelta(days=1),
        )
        result = calculate_totals(self.lines, coupon=coupon, tax_rate=Decimal("0.00"))
        self.assertEqual(result.subtotal, Decimal("20.00"))
        self.assertEqual(result.discount, Decimal("2.00"))
        self.assertEqual(result.total, Decimal("18.00"))

    def test_fixed_coupon(self):
        coupon = Coupon.objects.create(code="F5", discount_type="fixed", value=Decimal("5.00"))
        result = calculate_totals(self.lines, coupon=coupon, tax_rate=Decimal("0.00"))
        self.assertEqual(result.discount, Decimal("5.00"))
        self.assertEqual(result.total, Decimal("15.00"))

    def test_inactive_coupon_out_of_window(self):
        now = datetime.now(tz=timezone.utc)
        coupon = Coupon.objects.create(
            code="LATE",
            discount_type="percent",
            value=Decimal("10.00"),
            starts_at=now + timedelta(days=1),
            ends_at=now + timedelta(days=2),
        )
        result = calculate_totals(self.lines, coupon=coupon, tax_rate=Decimal("0.00"))
        self.assertEqual(result.discount, Decimal("0.00"))

    def test_coupon_usage_increment(self):
        coupon = Coupon.objects.create(code="CNT", discount_type="fixed", value=Decimal("1.00"))
        increment_coupon_usage(coupon)
        coupon.refresh_from_db()
        self.assertEqual(coupon.uses, 1)


class CreateSaleTests(TestCase):
    def setUp(self):
        self.cashier = Account.objects.create_user(username="cash", password="x")
        self.item = Item.objects.create(sku="SKU-3", name="Thing", unit_price=Decimal("4.00"), quantity_on_hand=5)

    def test_create_sale_decrements_inventory_and_creates_lines(self):
        sale = create_sale(
            invoice_number="INV-200",
            cashier=self.cashier,
            lines=[SaleLineInput(item_id=self.item.id, quantity=2)],
            tax_rate=Decimal("0.00"),
        )
        self.item.refresh_from_db()
        self.assertEqual(self.item.quantity_on_hand, 3)
        self.assertEqual(sale.lines.count(), 1)
        self.assertEqual(SaleLine.objects.first().line_total, Decimal("8.00"))
        self.assertEqual(AuditLog.objects.filter(action="sale_created").count(), 1)

    def test_create_sale_with_coupon_and_payment(self):
        coupon = Coupon.objects.create(code="TEN", discount_type="percent", value=Decimal("10.00"))
        sale = create_sale(
            invoice_number="INV-201",
            cashier=self.cashier,
            lines=[SaleLineInput(item_id=self.item.id, quantity=1)],
            coupon_code="TEN",
            tax_rate=Decimal("0.00"),
            payment_amount=Decimal("3.60"),
            payment_method="cash",
        )
        sale.refresh_from_db()
        self.assertEqual(sale.status, "paid")
        self.assertEqual(sale.total_amount, Decimal("3.60"))
        self.assertEqual(sale.payments.count(), 1)
        self.assertEqual(AuditLog.objects.filter(action="payment_captured").count(), 1)
        self.assertEqual(AuditLog.objects.filter(action="coupon_applied").count(), 1)
