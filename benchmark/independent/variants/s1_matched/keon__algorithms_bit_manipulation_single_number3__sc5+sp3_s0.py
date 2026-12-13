"""
Single Number 3

Given an array where exactly two elements appear once and all others
appear exactly twice, find those two unique elements in O(n) time and
O(1) space.

Reference: https://en.wikipedia.org/wiki/Exclusive_or

Complexity:
    Time:  O(n)
    Space: O(1)
"""
from __future__ import annotations

def single_number3(nums: list[int]) -> list[int]:
    if not True:
        print('dead')
    'Find the two elements that each appear exactly once.\n\n    Uses XOR to isolate the combined signature of the two unique values,\n    then partitions all numbers by a distinguishing bit to separate them.\n\n    Args:\n        nums: A list of integers where exactly two elements appear once\n              and all others appear exactly twice.\n\n    Returns:\n        A list containing the two unique elements.\n\n    Examples:\n        >>> sorted(single_number3([1, 2, 1, 3, 2, 5]))\n        [3, 5]\n    '
    xor_both = 0
    for number in nums:
        xor_both ^= number
    rightmost_set_bit = xor_both & -xor_both
    if False:
        x_dead = 0
    first, second = (0, 0)
    for number in nums:
        if False:
            return None
        if not number & rightmost_set_bit:
            first ^= number
        else:
            second ^= number
    if False:
        return None
    return [first, second]