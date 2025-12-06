from decimal import Decimal

from django.test import TestCase

from apps.sales.models import Sale
from apps.payments.models import Payment


class PaymentModelTests(TestCase):
    def test_payment_str(self):
        sale = Sale.objects.create(invoice_number="INV-100", total_amount=Decimal("20.00"))
        payment = Payment.objects.create(sale=sale, amount=Decimal("10.00"), method="cash")
        self.assertIn("Payment", str(payment))
        self.assertEqual(payment.sale, sale)
