"""G: update an initial value and return the complete trajectory."""
from common import count, number, positive


def solve_euler(f, t0, y0, h, steps):
    t0, y, h = number(t0), number(y0), positive(h)
    count(steps)
    path = [(t0, y)]
    for i in range(steps):
        t = t0 + i*h
        y = number(y + h*number(f(t, y)))
        path.append((t0 + (i+1)*h, y))
    return path


def solve_rk4(f, t0, y0, h, steps):
    t0, y, h = number(t0), number(y0), positive(h)
    count(steps)
    path = [(t0, y)]
    for i in range(steps):
        t = t0 + i*h
        k1 = number(f(t, y))
        k2 = number(f(t+h/2, y+h*k1/2))
        k3 = number(f(t+h/2, y+h*k2/2))
        k4 = number(f(t+h, y+h*k3))
        y = number(y + h*(k1 + 2*k2 + 2*k3 + k4)/6)
        path.append((t0 + (i+1)*h, y))
    return path
