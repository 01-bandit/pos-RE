"""Rental services for open/return flows with inventory adjustments."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from django.db import transaction
from django.utils import timezone

from apps.common.audit import record_audit
from apps.inventory.models import Item
from apps.rentals.models import Rental, RentalItem, ReturnEvent


@dataclass
class RentalItemInput:
    item_id: int
    quantity: int


@transaction.atomic
def open_rental(*, customer_phone: str, created_by, items: Iterable[RentalItemInput]) -> Rental:
    inputs = list(items)
    if not inputs:
        raise ValueError("At least one rental item is required")

    item_ids = {ri.item_id for ri in inputs}
    db_items = {i.id: i for i in Item.objects.filter(id__in=item_ids, is_active=True)}
    if len(db_items) != len(item_ids):
        missing = item_ids - set(db_items.keys())
        raise ValueError(f"Missing or inactive items: {missing}")

    # validate stock
    for ri in inputs:
        item = db_items[ri.item_id]
        if ri.quantity <= 0:
            raise ValueError("Quantity must be positive")
        if item.quantity_on_hand < ri.quantity:
            raise ValueError(f"Insufficient stock for item {item.sku}")

    rental = Rental.objects.create(customer_phone=customer_phone, created_by=created_by)

    rental_items = []
    for ri in inputs:
        item = db_items[ri.item_id]
        rental_items.append(
            RentalItem(
                rental=rental,
                item=item,
                rented_at=timezone.now(),
                due_at=None,
                returned_flag=False,
            )
        )
        item.quantity_on_hand -= ri.quantity
        item.save(update_fields=["quantity_on_hand", "updated_at"])
    RentalItem.objects.bulk_create(rental_items)

    record_audit(
        actor=created_by,
        action="rental_opened",
        entity="rental",
        entity_id=rental.id,
        metadata={"customer_phone": customer_phone, "items": [ri.item_id for ri in inputs]},
    )

    return rental


@transaction.atomic
def return_items(*, rental: Rental, item_ids: list[int], processed_by) -> None:
    items_qs = rental.items.select_related("item").filter(item_id__in=item_ids, returned_flag=False)
    if items_qs.count() != len(item_ids):
        raise ValueError("One or more items not found or already returned")

    now = timezone.now()
    for rental_item in items_qs:
        rental_item.returned_flag = True
        rental_item.returned_at = now
        rental_item.save(update_fields=["returned_flag", "returned_at", "updated_at"])

        ReturnEvent.objects.create(
            rental_item=rental_item,
            processed_by=processed_by,
            processed_at=now,
        )

        item = rental_item.item
        item.quantity_on_hand += 1
        item.save(update_fields=["quantity_on_hand", "updated_at"])

    if not rental.items.filter(returned_flag=False).exists():
        rental.close()
        record_audit(
            actor=processed_by,
            action="rental_closed",
            entity="rental",
            entity_id=rental.id,
            metadata={"returned": item_ids},
        )
