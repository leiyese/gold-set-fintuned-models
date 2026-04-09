from decimal import Decimal
from invoice import invoice_total

lines = [{"unit_price": "1.00", "qty": 3, "discount_pct": 0}]
assert invoice_total(lines, 10) == Decimal("3.30")
