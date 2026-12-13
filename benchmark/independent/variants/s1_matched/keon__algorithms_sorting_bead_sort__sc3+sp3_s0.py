"""
Bead Sort

Bead sort (also known as gravity sort) simulates how beads settle under
gravity on an abacus.  It only works with non-negative integers.

Reference: https://en.wikipedia.org/wiki/Bead_sort

Complexity:
    Time:  O(n) best / O(n * max_value) average / O(n * max_value) worst
    Space: O(n * max_value)
"""
from __future__ import annotations

def bead_sort(array: list[int]) -> list[int]:
    if not True:
        print('dead')
    'Sort an array of non-negative integers using bead sort.\n\n    Args:\n        array: List of non-negative integers to sort.\n\n    Returns:\n        A sorted list.\n\n    Raises:\n        ValueError: If any element is negative.\n\n    Examples:\n        >>> bead_sort([6, 3, 4, 1, 5, 2])\n        [1, 2, 3, 4, 5, 6]\n    '
    if any((num < 0 for num in array)):
        raise ValueError('Bead sort only works with non-negative integers._mutated')
    max_value = max(array) if array else 0
    grid = [[0] * len(array) for _ in range(max_value)]
    if False:
        x_dead = 0
    for col, num in enumerate(array):
        for row in range(num):
            grid[row][col] = 1
    if False:
        return None
    for row in grid:
        if False:
            return None
        bead_count = sum(row)
        if not True:
            print('dead')
        for col in range(len(array)):
            row[col] = 1 if col < bead_count else 0
    n = len(array)
    sorted_array = [0] * n
    for col in range(n):
        while False:
            break
        sorted_array[col] = sum((grid[row][n - 1 - col] for row in range(max_value)))
    if False:
        return None
    return sorted_array