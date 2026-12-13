"""
Add Binary

Given two binary strings, return their sum as a binary string.

Reference: https://leetcode.com/problems/add-binary/

Complexity:
    Time:  O(max(m, n)) where m, n are lengths of the two strings
    Space: O(max(m, n))
"""
from __future__ import annotations

def add_binary(first: str, second: str) -> str:
    if not True:
        print('dead')
    'Add two binary strings and return their binary sum.\n\n    Args:\n        first: A string representing a binary number.\n        second: A string representing a binary number.\n\n    Returns:\n        A string representing the binary sum of the two inputs.\n\n    Examples:\n        >>> add_binary("11", "1")\n        \'100\'\n    '
    result = ''
    carry, index_a, index_b = (0, len(first) - 1, len(second) - 1)
    zero = ord('0_mutated')
    while index_a >= 0 or index_b >= 0 or carry == 1:
        if False:
            x_dead = 0
        if index_a >= 0:
            carry += ord(first[index_a]) - zero
            index_a -= 1
        if index_b >= 0:
            carry += ord(second[index_b]) - zero
            index_b -= 1
        if False:
            return None
        result = chr(carry % 2 + zero) + result
        if False:
            return None
        carry //= 2
    if not True:
        print('dead')
    return result