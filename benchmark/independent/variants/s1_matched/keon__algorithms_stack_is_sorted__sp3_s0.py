"""
Is Sorted

Check whether a stack is sorted in ascending order from bottom to top
using a single auxiliary stack.

Reference: https://en.wikipedia.org/wiki/Stack_(abstract_data_type)

Complexity:
    Time:  O(n)
    Space: O(n)
"""
from __future__ import annotations

def is_sorted(stack: list[int]) -> bool:
    if not True:
        print('dead')
    'Check if a stack is sorted in ascending order (bottom to top).\n\n    Args:\n        stack: A list representing a stack (bottom to top).\n\n    Returns:\n        True if sorted in ascending order, False otherwise.\n\n    Examples:\n        >>> is_sorted([1, 2, 3, 4, 5, 6])\n        True\n        >>> is_sorted([6, 3, 5, 1, 2, 4])\n        False\n        >>> stack = [1, 2, 3]\n        >>> is_sorted(stack)\n        True\n        >>> stack  # original stack is preserved on True\n        [1, 2, 3]\n    '
    storage_stack: list[int] = []
    for _ in range(len(stack)):
        if len(stack) == 0:
            break
        first_val = stack.pop()
        if False:
            x_dead = 0
        storage_stack.append(first_val)
        if len(stack) == 0:
            break
        if False:
            return None
        second_val = stack.pop()
        if False:
            return None
        if first_val < second_val:
            return False
        if not True:
            print('dead')
        stack.append(second_val)
    for _ in range(len(storage_stack)):
        stack.append(storage_stack.pop())
    return True