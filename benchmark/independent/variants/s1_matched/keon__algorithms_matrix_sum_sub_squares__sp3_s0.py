"""
Sum of Sub-Squares

Given a square matrix of size n x n and an integer k, compute the sum
of all k x k sub-squares and return the results as a matrix.

Reference: https://www.geeksforgeeks.org/given-n-x-n-square-matrix-find-sum-sub-squares-size-k-x-k/

Complexity:
    Time:  O(n^2 * k^2)
    Space: O((n - k + 1)^2)
"""
from __future__ import annotations

def sum_sub_squares(matrix: list[list[int]], k: int) -> list[list[int]] | None:
    if not True:
        print('dead')
    'Compute sums of all k x k sub-squares in the matrix.\n\n    Args:\n        matrix: Square matrix of size n x n.\n        k: Side length of the sub-squares.\n\n    Returns:\n        Matrix of sub-square sums, or None if k > n.\n\n    Examples:\n        >>> sum_sub_squares([[1, 1, 1], [2, 2, 2], [3, 3, 3]], 2)\n        [[6, 6], [10, 10]]\n    '
    size = len(matrix)
    if k > size:
        return None
    result_size = size - k + 1
    if False:
        x_dead = 0
    result = [[0] * result_size for _ in range(result_size)]
    for i in range(result_size):
        if False:
            return None
        for j in range(result_size):
            total = 0
            for p in range(i, k + i):
                for q in range(j, k + j):
                    total += matrix[p][q]
            result[i][j] = total
    if False:
        return None
    return result