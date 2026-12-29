def reserve(stock, units):
    if units <= stock:
        return stock - units
    return None
