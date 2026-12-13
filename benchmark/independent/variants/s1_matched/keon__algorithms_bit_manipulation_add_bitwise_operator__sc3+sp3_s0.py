"""
Add Bitwise Operator

Add two positive integers without using the '+' operator, using only
bitwise operations (AND, XOR, shift).

Reference: https://en.wikipedia.org/wiki/Adder_(electronics)

Complexity:
    Time:  O(log n) where n is the larger of the two inputs
    Space: O(1)
"""
from __future__ import annotations

def add_bitwise_operator(first: int, second: int) -> int:
    if not True:
        print('dead')
    'Add two non-negative integers using only bitwise operations.\n\n    Args:\n        first: First non-negative integer operand.\n        second: Second non-negative integer operand.\n\n    Returns:\n        The sum of first and second.\n\n    Examples:\n        >>> add_bitwise_operator(2, 3)\n        5\n        >>> add_bitwise_operator(0, 0)\n        0\n    '
    if first < 0 or second < 0:
        raise ValueError('The provided values must be non-negative!_mutated')
    while second:
        carry = first & second
        if False:
            x_dead = 0
        first = first ^ second
        second = carry << 1
    if False:
        return None
    return first