def _check_qty(qty):
    if not isinstance(qty, int) or qty <= 0:
        raise ValueError(f"Quantity must be a positive integer, got {qty!r}")


def add_stock(stock, item, qty):
    """Return a new stock dict with qty added to item."""
    _check_qty(qty)
    updated = dict(stock)
    updated[item] = updated.get(item, 0) + qty
    return updated


def remove_stock(stock, item, qty):
    """Return a new stock dict with qty removed from item.

    Raises ValueError if more is requested than the stock held.
    """
    _check_qty(qty)
    held = stock.get(item, 0)
    if qty > held:
        raise ValueError(f"Cannot remove {qty} {item}: only {held} in stock")
    updated = dict(stock)
    updated[item] = held - qty
    return updated


def low_stock(stock, threshold):
    """Return the sorted names of items whose quantity is at or below threshold."""
    return sorted(item for item, qty in stock.items() if qty <= threshold)
