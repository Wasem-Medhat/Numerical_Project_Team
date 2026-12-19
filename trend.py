"""C: least-squares line, expressed around the sample averages."""
from common import pairs


def fit_line(x, y):
    x, y = pairs(x, y)
    x_mean, y_mean = sum(x)/len(x), sum(y)/len(y)
    numerator = sum((u-x_mean)*(v-y_mean) for u, v in zip(x, y))
    denominator = sum((u-x_mean)**2 for u in x)
    b = numerator / denominator
    a = y_mean - b*x_mean
    fitted = [a + b*u for u in x]
    residuals = [v - estimate for v, estimate in zip(y, fitted)]
    sse = sum(r*r for r in residuals)
    return a, b, fitted, residuals, sse
