def parse_orders(lines):
    """Turn lines like "1,pen,10,1.50" into a list of dicts
    with keys id, item, qty, price (correct types)."""
    orders = []
    append = orders.append
    for line in lines:
        try:
            order_id, item, qty, price = line.split(",")
        except ValueError:
            raise ValueError(f"Bad order line: {line!r}") from None
        append({"id": int(order_id), "item": item, "qty": int(qty), "price": float(price)})
    return orders


def order_total(order):
    """Return qty * price rounded to 2 decimals."""
    return round(order["qty"] * order["price"], 2)
