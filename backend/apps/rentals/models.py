"""Rental domain models for rental lifecycle tracking."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.common.enums import RentalStatus
from apps.inventory.models import Item


def rental_status_choices():
    return [(s.value, s.value) for s in RentalStatus]


class Rental(models.Model):
    customer_phone = models.CharField(max_length=32, db_index=True)
    status = models.CharField(
        max_length=16,
        choices=rental_status_choices(),
        default=RentalStatus.OPEN.value,
        db_index=True,
    )
    opened_at = models.DateTimeField(default=timezone.now)
    closed_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="rentals_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["customer_phone"]),
        ]

    def __str__(self):
        return f"Rental {self.id} ({self.customer_phone})"

    @property
    def is_open(self) -> bool:
        return self.status == RentalStatus.OPEN.value

    def close(self):
        self.status = RentalStatus.CLOSED.value
        self.closed_at = timezone.now()
        self.save(update_fields=["status", "closed_at", "updated_at"])


class RentalItem(models.Model):
    rental = models.ForeignKey(Rental, on_delete=models.CASCADE, related_name="items")
    item = models.ForeignKey(Item, on_delete=models.PROTECT, related_name="rental_items")
    rented_at = models.DateTimeField(default=timezone.now)
    due_at = models.DateTimeField(null=True, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)
    returned_flag = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]
        indexes = [
            models.Index(fields=["rental"]),
            models.Index(fields=["item"]),
            models.Index(fields=["returned_flag"]),
        ]

    def __str__(self):
        return f"RentalItem {self.rental_id}:{self.item_id}"

    @property
    def is_returned(self) -> bool:
        return self.returned_flag or self.returned_at is not None


class ReturnEvent(models.Model):
    rental_item = models.ForeignKey(
        RentalItem, on_delete=models.CASCADE, related_name="return_events"
    )
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="returns_processed",
    )
    processed_at = models.DateTimeField(default=timezone.now)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-processed_at"]
        indexes = [models.Index(fields=["processed_at"])]

    def __str__(self):
        return f"ReturnEvent {self.rental_item_id} at {self.processed_at.isoformat()}"
