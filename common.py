"""Shared input checks. All numeric inputs must be finite."""
from math import isfinite


def number(x):
    x = float(x)
    if not isfinite(x):
        raise ValueError("Expected a finite number")
    return x


def positive(x):
    x = number(x)
    if x <= 0:
        raise ValueError("Expected a positive value")
    return x


def count(x):
    if type(x) is not int or x < 1:
        raise ValueError("Expected a positive integer")
    return x


def pairs(x, y):
    x, y = list(map(number, x)), list(map(number, y))
    if len(x) < 2 or len(x) != len(y):
        raise ValueError("Need at least two paired values")
    if any(b <= a for a, b in zip(x, x[1:])):
        raise ValueError("x must be strictly increasing")
    return x, y
