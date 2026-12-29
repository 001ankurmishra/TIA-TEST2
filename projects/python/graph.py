def first(n):
    return second(n-1) if n else 0


def second(n):
    return first(n-1) if n else 0


def isolated():
    return 9
