def allocate(stock, units):
    if units <= stock:
        return stock - units
    raise ValueError("insufficient stock")
