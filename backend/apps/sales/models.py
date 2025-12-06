"""Sales domain models for invoices and receipts."""

from datetime import datetime, timezone

from django.conf import settings
from django.db import models

from apps.common.enums import DiscountType, SaleStatus
from apps.inventory.models import Item


def sale_status_choices():
    return [(s.value, s.value) for s in SaleStatus]


def discount_type_choices():
    return [(d.value, d.value) for d in DiscountType]


class Sale(models.Model):
    invoice_number = models.CharField(max_length=32, unique=True)
    cashier = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="sales",
    )
    status = models.CharField(
        max_length=16,
        choices=sale_status_choices(),
        default=SaleStatus.OPEN.value,
        db_index=True,
    )
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["invoice_number"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"Sale {self.invoice_number}"


class Coupon(models.Model):
    code = models.CharField(max_length=32, unique=True)
    discount_type = models.CharField(
        max_length=16, choices=discount_type_choices(), default=DiscountType.FIXED.value
    )
    value = models.DecimalField(max_digits=8, decimal_places=2)
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)
    max_uses = models.PositiveIntegerField(null=True, blank=True)
    uses = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]
        indexes = [models.Index(fields=["code"])]

    def __str__(self):
        return f"Coupon {self.code}"

    def is_active_now(self, at: datetime | None = None) -> bool:
        at = at or datetime.now(timezone.utc)
        if not self.is_active:
            return False
        if self.starts_at and at < self.starts_at:
            return False
        if self.ends_at and at > self.ends_at:
            return False
        if self.max_uses is not None and self.uses >= self.max_uses:
            return False
        return True


class SaleLine(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name="lines")
    item = models.ForeignKey(
        Item, on_delete=models.PROTECT, related_name="sale_lines"
    )
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    line_total = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]
        indexes = [
            models.Index(fields=["sale"]),
            models.Index(fields=["item"]),
        ]

    def __str__(self):
        return f"SaleLine {self.sale_id} x{self.quantity} {self.item_id}"
