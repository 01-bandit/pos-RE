"""Shared status enums for domain workflows."""

from enum import StrEnum


class SaleStatus(StrEnum):
    OPEN = "open"
    PAID = "paid"
    VOID = "void"


class RentalStatus(StrEnum):
    OPEN = "open"
    CLOSED = "closed"
    OVERDUE = "overdue"


class DiscountType(StrEnum):
    PERCENT = "percent"
    FIXED = "fixed"
