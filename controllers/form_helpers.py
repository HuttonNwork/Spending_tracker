from decimal import Decimal, InvalidOperation


def parse_bool(value):
    """HTML selects send the strings "true"/"false"; turn them into real booleans."""
    return str(value).strip().lower() == "true"


def parse_optional_int(value):
    """An empty or missing select value means "no filter"."""
    if value is None or str(value).strip() == "":
        return None
    try:
        return int(value)
    except ValueError:
        return None


def parse_money(value):
    """Parse a non-negative amount with at most 2 decimal places, or return None if invalid."""
    try:
        amount = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        return None
    if not amount.is_finite() or amount < 0 or amount != amount.quantize(Decimal("0.01")):
        return None
    return amount
