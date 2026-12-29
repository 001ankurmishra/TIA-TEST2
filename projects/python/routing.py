import os

PRIMARY = "https://pay.example"


SECONDARY = "https://audit.example"


def route(host):
    return host + "/status"


def configured():
    return route(PRIMARY)


def dynamic():
    return route(os.environ["TARGET"])
