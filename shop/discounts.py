"""Правило накопительной скидки магазина."""

BASE_DISCOUNT_STEP = 5
MAX_DISCOUNT = 25


def calculate_discount(purchase_count: int) -> int:
    """Вернуть скидку на следующую покупку в процентах."""
    if purchase_count < 0:
        raise ValueError("Количество покупок не может быть отрицательным")
    return min(purchase_count * BASE_DISCOUNT_STEP, MAX_DISCOUNT)
