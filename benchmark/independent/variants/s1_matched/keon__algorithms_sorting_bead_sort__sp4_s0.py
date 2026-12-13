from __future__ import annotations

def bead_sort(array: list[int]) -> list[int]:
    if any((num < 0 for num in array)):
        raise ValueError('Bead sort only works with non-negative integers.')
    max_value = max(array) if array else 0
    grid = [[0] * len(array) for _ in range(max_value)]
    for col, num in enumerate(array):
        for row in range(num):
            grid[row][col] = 1
    for row in grid:
        bead_count = sum(row)
        for col in range(len(array)):
            row[col] = 1 if col < bead_count else 0
    n = len(array)
    sorted_array = [0] * n
    for col in range(n):
        sorted_array[col] = sum((grid[row][n - 1 - col] for row in range(max_value)))
    return sorted_array