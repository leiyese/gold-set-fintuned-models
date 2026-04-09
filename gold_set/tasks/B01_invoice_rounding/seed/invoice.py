from decimal import Decimal
from pricing import line_total

def invoice_total(lines, tax_pct: int) -> Decimal:
    subtotal = sum(
        line_total(item["unit_price"], item["qty"], item["discount_pct"])
        for item in lines
    )
    # BUG: default quantize rounding is bankers rounding
    tax = (subtotal * Decimal(tax_pct) / Decimal(100)).quantize(Decimal("0.01"))
    return subtotal + tax
