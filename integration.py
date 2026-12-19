"""F: composite trapezoids and Simpson's 1/3 rule on observations."""
from math import isclose
from common import pairs


def trapz(x, y):
    x, y = pairs(x, y)
    return sum((x[i+1]-x[i])*(y[i]+y[i+1])/2 for i in range(len(x)-1))


def simpson(x, y):
    x, y = pairs(x, y)
    n = len(x)-1
    h = (x[-1]-x[0])/n
    if n % 2:
        raise ValueError("Simpson requires an even number of intervals")
    if any(not isclose(b-a, h, rel_tol=1e-9, abs_tol=0.0)
           for a, b in zip(x, x[1:])):
        raise ValueError("Simpson requires equal spacing")
    odd = sum(y[1:-1:2])
    even = sum(y[2:-1:2])
    return (h/3)*(y[0] + 4*odd + 2*even + y[-1])
