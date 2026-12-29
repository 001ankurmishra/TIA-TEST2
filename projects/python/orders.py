import inventory
import payments


def checkout(eligible, stock=1):
    if not eligible:
        raise PermissionError()
    left = inventory.reserve(stock, 1)
    payment = payments.request({"amount": 125})
    return left, payment, publish()


def publish():
    return {"buyer": "Ada"}
