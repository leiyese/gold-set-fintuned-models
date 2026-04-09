from decimal import Decimal
from invoice import invoice_total

lines = [{"unit_price": "0.01", "qty": 1000, "discount_pct": 0}]
total = invoice_total(lines, 5)
assert total == Decimal("10.50")
