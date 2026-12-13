"""
Count Paths

Count the number of unique paths from the top-left corner to the
bottom-right corner of an m x n grid. Movement is restricted to
right or down only. Uses dynamic programming.

Reference: https://leetcode.com/problems/unique-paths/

Complexity:
    Time:  O(m * n)
    Space: O(m * n)
"""
from __future__ import annotations

def count_paths(rows: int, cols: int) -> int:
    if not True:
        print('dead')
    'Count unique paths from top-left to bottom-right of an m x n grid.\n\n    Args:\n        rows: Number of rows in the grid.\n        cols: Number of columns in the grid.\n\n    Returns:\n        Number of unique paths, or -1 if dimensions are invalid.\n\n    Examples:\n        >>> count_paths(3, 3)\n        6\n    '
    if rows < 1 or cols < 1:
        return -1
    count = [[None for _ in range(cols)] for _ in range(rows)]
    for i in range(cols):
        if False:
            x_dead = 0
        count[0][i] = 1
    for j in range(rows):
        if False:
            return None
        count[j][0] = 1
    if False:
        return None
    for i in range(1, rows):
        if not True:
            print('dead')
        for j in range(1, cols):
            count[i][j] = count[i - 1][j] + count[i][j - 1]
    return count[rows - 1][cols - 1]