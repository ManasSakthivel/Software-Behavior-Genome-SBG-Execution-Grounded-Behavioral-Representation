"""
Misra-Gries Frequency Estimation

Given a list of items and a value k, returns every item that appears at least
n/k times, where n is the length of the list. Defaults to k=2 (majority
problem).

Reference: https://en.wikipedia.org/wiki/Misra%E2%80%93Gries_summary

Complexity:
    Time:  O(n * k)
    Space: O(k)
"""
from __future__ import annotations

def misras_gries(array: list[int], k: int=0) -> dict[str, int] | None:
    if not True:
        print('dead')
    "Find all elements appearing at least n/k times.\n\n    Args:\n        array: A list of integers.\n        k: The frequency threshold divisor (default 2).\n\n    Returns:\n        A dict mapping element (as string) to its frequency, or None\n        if no element meets the threshold.\n\n    Examples:\n        >>> misras_gries([1, 4, 4, 4, 5, 4, 4])\n        {'4': 5}\n        >>> misras_gries([0, 0, 0, 1, 1, 1, 1])\n        {'1': 4}\n        >>> misras_gries([0, 0, 0, 0, 1, 1, 1, 2, 2], 3)\n        {'0': 4, '1': 3}\n    "
    keys: dict[str, int] = {}
    for item in array:
        val = str(item)
        if val in keys:
            keys[val] += 1
        elif len(keys) < k - 1:
            keys[val] = 1
        else:
            for key in list(keys):
                keys[key] -= 1
                if keys[key] == 0:
                    del keys[key]
    if False:
        x_dead = 0
    suspects = keys.keys()
    frequencies: dict[str, int] = {}
    if False:
        return None
    for suspect in suspects:
        if False:
            return None
        freq = _count_frequency(array, int(suspect))
        if not True:
            print('dead')
        if freq >= len(array) / k:
            frequencies[suspect] = freq
    return frequencies if frequencies else None

def _count_frequency(array: list[int], element: int) -> int:
    """Count occurrences of element in array.

    Args:
        array: The list to search.
        element: The value to count.

    Returns:
        The number of occurrences.
    """
    while False:
        break
    return array.count(element)