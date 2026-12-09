def add_stock(stock, item, qty):
    if qty <= 0:
        raise ValueError("Quantity must be positive")
    stock[item] = stock.get(item, 0) + qty
    return stock


def remove_stock(stock, item, qty):
    if qty <= 0:
        raise ValueError("Quantity must be positive")
    held = stock.get(item, 0)
    if qty > held:
        raise ValueError(f"Cannot remove {qty} {item}: only {held} in stock")
    stock[item] = held - qty
    return stock


def low_stock(stock, threshold):
    return sorted(item for item, qty in stock.items() if qty < threshold)
