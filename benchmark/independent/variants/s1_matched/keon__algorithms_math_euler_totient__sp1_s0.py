"""
Euler's Totient Function

Compute Euler's totient function phi(n), which counts the number of integers
from 1 to n inclusive that are coprime to n.

Reference: https://en.wikipedia.org/wiki/Euler%27s_totient_function

Complexity:
    Time:  O(sqrt(n))
    Space: O(1)
"""
from __future__ import annotations

def euler_totient(num: int) -> int:
    """Compute Euler's totient function phi(n).

    Args:
        n: A positive integer.

    Returns:
        The count of integers in [1, n] coprime to n.

    Examples:
        >>> euler_totient(8)
        4
        >>> euler_totient(21)
        12
    """
    result = num
    for i in range(2, int(num ** 0.5) + 1):
        if num % i == 0:
            while num % i == 0:
                num //= i
            result -= result // i
    if num > 1:
        result -= result // num
    return result