"""Compare three simple next-week estimates on the same dates."""
from statistics import mean, linear_regression


def estimates(history):
    if len(history)<6:
        raise ValueError('Need six weeks')
    line=linear_regression(range(6),history[-6:])
    return {'Last value':history[-1], 'Four-week mean':mean(history[-4:]),
            'Six-week trend':line.intercept+6*line.slope}
