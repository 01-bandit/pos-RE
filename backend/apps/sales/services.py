"""Sales services for pricing and coupon handling."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable, Optional

from django.db import transaction

from apps.common.audit import record_audit
from apps.common.money import quantize_money
from apps.inventory.models import Item
from apps.payments.models import Payment
from apps.sales.models import Coupon, Sale, SaleLine


@dataclass
class LineInput:
    unit_price: Decimal
    quantity: int


@dataclass
class SaleLineInput:
    item_id: int
    quantity: int


@dataclass
class PriceBreakdown:
    subtotal: Decimal
    discount: Decimal
    tax: Decimal
    total: Decimal


def _coupon_discount(subtotal: Decimal, coupon: Optional[Coupon]) -> Decimal:
    if not coupon:
        return Decimal("0")
    if not coupon.is_active_now():
        return Decimal("0")
    if coupon.discount_type == "percent":
        return quantize_money(subtotal * (coupon.value / Decimal("100")))
    return quantize_money(coupon.value)


def calculate_totals(
    lines: Iterable[LineInput],
    coupon: Optional[Coupon] = None,
    tax_rate: Decimal = Decimal("0.00"),
) -> PriceBreakdown:
    subtotal = quantize_money(
        sum((line.unit_price * line.quantity) for line in lines) or Decimal("0")
    )
    discount = _coupon_discount(subtotal, coupon)
    taxable_base = max(subtotal - discount, Decimal("0"))
    tax = quantize_money(taxable_base * tax_rate)
    total = quantize_money(taxable_base + tax)
    return PriceBreakdown(subtotal=subtotal, discount=discount, tax=tax, total=total)


@transaction.atomic
def increment_coupon_usage(coupon: Coupon) -> None:
    coupon.uses = coupon.uses + 1
    coupon.save(update_fields=["uses", "updated_at"])


@transaction.atomic
def create_sale(
    *,
    invoice_number: str,
    cashier,
    lines: Iterable[SaleLineInput],
    coupon_code: Optional[str] = None,
    tax_rate: Decimal = Decimal("0.00"),
    payment_amount: Optional[Decimal] = None,
    payment_method: Optional[str] = None,
) -> Sale:
    line_inputs = list(lines)
    if not line_inputs:
        raise ValueError("At least one line is required")

    item_ids = {li.item_id for li in line_inputs}
    items = {i.id: i for i in Item.objects.filter(id__in=item_ids, is_active=True)}
    if len(items) != len(item_ids):
        missing = item_ids - set(items.keys())
        raise ValueError(f"Missing or inactive items: {missing}")

    coupon = None
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code=coupon_code)
        except Coupon.DoesNotExist as exc:
            raise ValueError("Invalid coupon code") from exc

    # Validate stock availability
    for li in line_inputs:
        item = items[li.item_id]
        if li.quantity <= 0:
            raise ValueError("Quantity must be positive")
        if item.quantity_on_hand < li.quantity:
            raise ValueError(f"Insufficient stock for item {item.sku}")

    # Price calc
    price_inputs = [
        LineInput(unit_price=items[li.item_id].unit_price, quantity=li.quantity)
        for li in line_inputs
    ]
    breakdown = calculate_totals(price_inputs, coupon=coupon, tax_rate=tax_rate)

    sale = Sale.objects.create(
        invoice_number=invoice_number,
        cashier=cashier,
        status="paid" if payment_amount and payment_amount >= breakdown.total else "open",
        total_amount=breakdown.total,
        paid_at=None,
    )

    sale_lines = []
    for li in line_inputs:
        item = items[li.item_id]
        line_total = quantize_money(item.unit_price * li.quantity)
        sale_lines.append(
            SaleLine(
                sale=sale,
                item=item,
                quantity=li.quantity,
                unit_price=item.unit_price,
                line_total=line_total,
            )
        )
        # decrement stock
        item.quantity_on_hand -= li.quantity
        item.save(update_fields=["quantity_on_hand", "updated_at"])
    SaleLine.objects.bulk_create(sale_lines)

    if coupon and breakdown.discount > 0:
        increment_coupon_usage(coupon)
        record_audit(
            actor=cashier,
            action="coupon_applied",
            entity="sale",
            entity_id=invoice_number,
            metadata={"coupon": coupon.code, "discount": str(breakdown.discount)},
        )

    if payment_amount is not None and payment_method is not None:
        payment = Payment.objects.create(
            sale=sale,
            amount=breakdown.total if payment_amount >= breakdown.total else payment_amount,
            method=payment_method,
            captured_by=cashier,
        )
        record_audit(
            actor=cashier,
            action="payment_captured",
            entity="sale",
            entity_id=invoice_number,
            metadata={"payment_id": payment.id, "amount": str(payment.amount), "method": payment.method},
        )
        if payment_amount >= breakdown.total:
            sale.status = "paid"
            sale.paid_at = sale.created_at
            sale.save(update_fields=["status", "paid_at"])

    record_audit(
        actor=cashier,
        action="sale_created",
        entity="sale",
        entity_id=invoice_number,
        metadata={"total": str(breakdown.total)},
    )

    return sale
