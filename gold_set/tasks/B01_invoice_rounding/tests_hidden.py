from decimal import Decimal
from pricing import line_total
from invoice import invoice_total

assert line_total("0.335", 3, 0) == Decimal("1.01")
lines = [
    {"unit_price": "2.99", "qty": 2, "discount_pct": 10},
    {"unit_price": "0.335", "qty": 3, "discount_pct": 0},
]
assert invoice_total(lines, 7) == Decimal("6.84")
