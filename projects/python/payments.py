def charge(amount, currency):
    return {"amount": amount, "receipt": "paid"}


def request(body):
    required = {"amount"}
    if not required <= body.keys():
        raise ValueError("missing payment field")
    return charge(body["amount"])
