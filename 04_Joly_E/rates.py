"""E: finite differences for first and second derivatives."""
from common import number, positive


def forward(f, x, h):
    x, h = number(x), positive(h)
    return (number(f(x+h)) - number(f(x))) / h


def backward(f, x, h):
    x, h = number(x), positive(h)
    return (number(f(x)) - number(f(x-h))) / h


def central(f, x, h):
    x, h = number(x), positive(h)
    return (number(f(x+h)) - number(f(x-h))) / (2*h)


def second_central(f, x, h):
    x, h = number(x), positive(h)
    return (number(f(x+h)) - 2*number(f(x)) + number(f(x-h))) / (h*h)
