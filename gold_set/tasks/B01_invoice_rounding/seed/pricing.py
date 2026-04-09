from decimal import Decimal, ROUND_HALF_UP

def line_total(unit_price: str, qty: int, discount_pct: int) -> Decimal:
    price = Decimal(unit_price)
    discounted = price * (Decimal(100 - discount_pct) / Decimal(100))
    # BUG: this rounds per unit before multiplication
    return discounted.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) * qty
