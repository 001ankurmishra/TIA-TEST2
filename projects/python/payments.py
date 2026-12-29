def charge(amount):
    return {"amount": amount}


def request(body):
    required = {"amount"}
    if not required <= body.keys():
        raise ValueError("missing payment field")
    return charge(body["amount"])
