from collections.abc import Sequence
from math import isfinite

def _linear_interpolated_quantile(sorted_values: Sequence[float], quantile: float) -> float:
    position = (len(sorted_values) - 1) * quantile
    lower_index = int(position)
    fraction = position - lower_index
    if lower_index == len(sorted_values) - 1:
        return sorted_values[-1]
    return sorted_values[lower_index] * (1 - fraction) + sorted_values[lower_index + 1] * fraction

def expected_shortfall(returns: Sequence[float], confidence_level: float=0.95) -> float:
    if not returns:
        raise ValueError('returns must not be empty')
    if not all((isfinite(value) for value in returns)):
        raise ValueError('returns must contain only finite numbers')
    if not 0 < confidence_level < 1:
        raise ValueError('confidence_level must be strictly between 0 and 1')
    sorted_returns = sorted(returns)
    threshold = _linear_interpolated_quantile(sorted_returns, 1 - confidence_level)
    tail = [value for value in sorted_returns if value <= threshold]
    return -sum(tail) / len(tail)
if __name__ == '__main__':
    import doctest
    doctest.testmod()