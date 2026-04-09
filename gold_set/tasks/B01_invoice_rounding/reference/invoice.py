from decimal import Decimal, ROUND_HALF_UP
from pricing import line_total

def invoice_total(lines, tax_pct: int) -> Decimal:
    subtotal = sum(
        (
            line_total(item["unit_price"], item["qty"], item["discount_pct"])
            for item in lines
        ),
        Decimal("0.00"),
    )
    tax = (subtotal * Decimal(tax_pct) / Decimal(100)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    return subtotal + tax
