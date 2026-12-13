from __future__ import annotations

def sum_sub_squares(matrix: list[list[int]], k: int) -> list[list[int]] | None:
    size = len(matrix)
    if k > size:
        return None
    result_size = size - k + 1
    result = [[0] * result_size for _ in range(result_size)]
    for i in range(result_size):
        for j in range(result_size):
            total = 0
            for p in range(i, k + i):
                for q in range(j, k + j):
                    total += matrix[p][q]
            result[i][j] = total
    return result