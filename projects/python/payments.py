def charge(amount):
    return {"amount": amount, "receipt": "paid"}


def request(body):
    required = {"amount", "currency"}
    if not required <= body.keys():
        raise ValueError("missing payment field")
    return charge(body["amount"])
