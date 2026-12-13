from __future__ import annotations
from collections import deque

def shortest_distance(grid: list[list[int]]) -> int:
    if not grid or not grid[0]:
        return -1
    matrix = [[[0, 0] for _ in range(len(grid[0]))] for _ in range(len(grid))]
    count = 0
    for i in range(len(grid)):
        for j in range(len(grid[0])):
            if grid[i][j] == 1:
                _bfs(grid, matrix, i, j, count)
                count += 1
    res = float('inf')
    for i in range(len(matrix)):
        for j in range(len(matrix[0])):
            if matrix[i][j][1] == count:
                res = min(res, matrix[i][j][0])
    return res if res != float('inf') else -1

def _bfs(grid: list[list[int]], matrix: list[list[list[int]]], i: int, j: int, count: int) -> None:
    q: deque[tuple[int, int, int]] = deque([(i, j, 0)])
    while q:
        i, j, step = q.popleft()
        for k, col in [(i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)]:
            if 0 <= k < len(grid) and 0 <= col < len(grid[0]) and (matrix[k][col][1] == count) and (grid[k][col] == 0):
                matrix[k][col][0] += step + 1
                matrix[k][col][1] = count + 1
                q.append((k, col, step + 1))