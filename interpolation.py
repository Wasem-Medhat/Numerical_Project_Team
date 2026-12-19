"""B: interpolate locally between neighbors, or label extrapolation."""
from bisect import bisect_left
from common import number, pairs


def interpolate(x, y, target):
    x, y = pairs(x, y)
    target = number(target)
    j = bisect_left(x, target)
    if j < len(x) and x[j] == target:
        return y[j], "observed"
    kind = "extrapolation" if target < x[0] or target > x[-1] else "interpolation"
    j = min(max(j, 1), len(x)-1)
    fraction = (target-x[j-1]) / (x[j]-x[j-1])
    return y[j-1] + fraction * (y[j]-y[j-1]), kind
