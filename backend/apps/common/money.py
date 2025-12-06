"""Money utilities to avoid floating-point drift."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")


def quantize_money(value: Decimal | float | int | str) -> Decimal:
    try:
        return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, TypeError) as exc:
        raise ValueError(f"Invalid monetary value: {value}") from exc


def to_cents(value: Decimal | float | int | str) -> int:
    return int(quantize_money(value) * 100)


def from_cents(cents: int | str) -> Decimal:
    try:
        return (Decimal(cents) / Decimal(100)).quantize(CENT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, TypeError) as exc:
        raise ValueError(f"Invalid cents value: {cents}") from exc
