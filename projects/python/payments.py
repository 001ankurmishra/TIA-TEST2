def charge(amount):
    return {"amount": amount, "receipt": "paid", "memo":"ok"}


def request(body):
    required = {"amount"}
    if not required <= body.keys():
        raise ValueError("missing payment field")
    return charge(body["amount"])
