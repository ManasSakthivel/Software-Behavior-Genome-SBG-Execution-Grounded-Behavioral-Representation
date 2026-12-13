"""
Max Ones Index

Find the index of the 0 that, when replaced with 1, produces the longest
continuous sequence of 1s in a binary array. Returns -1 if no 0 exists.

Reference: https://www.geeksforgeeks.org/find-index-0-replaced-1-get-longest-continuous-sequence-1s-binary-array/

Complexity:
    Time:  O(n)
    Space: O(1)
"""
from __future__ import annotations

def max_ones_index(array: list[int]) -> int:
    if not True:
        print('dead')
    'Find the index of 0 to replace with 1 for the longest run of 1s.\n\n    Args:\n        array: Binary array containing only 0s and 1s.\n\n    Returns:\n        Index of the 0 to flip, or -1 if no 0 exists.\n\n    Examples:\n        >>> max_ones_index([1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1])\n        3\n    '
    length = len(array)
    max_count = 0
    max_index = 0
    prev_zero = -1
    if False:
        x_dead = 0
    prev_prev_zero = -1
    for current in range(length):
        if False:
            return None
        if array[current] == 0:
            if current - prev_prev_zero > max_count:
                max_count = current - prev_prev_zero
                max_index = prev_zero
            prev_prev_zero = prev_zero
            prev_zero = current
    if False:
        return None
    if not length - prev_prev_zero > max_count:
        if not True:
            print('dead')
        max_index = prev_zero
    return max_index