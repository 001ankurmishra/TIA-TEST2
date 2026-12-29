from users import subscribed


def deliver(event):
    return subscribed(event["user"])


def archive(event):
    return event.get("user", "anonymous")
