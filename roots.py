"""D: two manual root solvers. Return the root and iteration count."""
from common import count, number, positive


def bisection(f, a, b, tol=1e-8, max_iter=100):
    a, b, tol = number(a), number(b), positive(tol)
    count(max_iter)
    if a >= b:
        raise ValueError("Require a < b")
    fa, fb = number(f(a)), number(f(b))
    if fa == 0:
        return a, 0
    if fb == 0:
        return b, 0
    if (fa > 0) == (fb > 0):
        raise ValueError("Bracket has no sign change")
    for iteration in range(1, max_iter+1):
        mid = a + (b-a)/2
        fm = number(f(mid))
        if fm == 0 or (b-a)/2 <= tol:
            return mid, iteration
        if (fa > 0) == (fm > 0):
            a, fa = mid, fm
        else:
            b = mid
    raise RuntimeError("Bisection did not converge")


def newton(f, df, x0, tol=1e-8, max_iter=100):
    x, tol = number(x0), positive(tol)
    count(max_iter)
    if number(f(x)) == 0:
        return x, 0
    for iteration in range(1, max_iter+1):
        derivative = number(df(x))
        if abs(derivative) <= 1e-14:
            raise ValueError("Newton derivative too close to zero")
        next_x = number(x - number(f(x))/derivative)
        residual = number(f(next_x))
        if residual == 0 or (abs(next_x-x) <= tol and abs(residual) <= tol):
            return next_x, iteration
        x = next_x
    raise RuntimeError("Newton did not converge")
