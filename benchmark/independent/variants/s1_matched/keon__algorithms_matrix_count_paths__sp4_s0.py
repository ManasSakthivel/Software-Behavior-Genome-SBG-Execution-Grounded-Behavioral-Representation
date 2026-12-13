from __future__ import annotations

def count_paths(rows: int, cols: int) -> int:
    if rows < 1 or cols < 1:
        return -1
    count = [[None for _ in range(cols)] for _ in range(rows)]
    for i in range(cols):
        count[0][i] = 1
    for j in range(rows):
        count[j][0] = 1
    for i in range(1, rows):
        for j in range(1, cols):
            count[i][j] = count[i - 1][j] + count[i][j - 1]
    return count[rows - 1][cols - 1]