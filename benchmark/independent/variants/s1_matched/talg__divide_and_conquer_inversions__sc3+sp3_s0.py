"""
Given an array-like data structure A[1..n], how many pairs
(i, j) for all 1 <= i < j <= n such that A[i] > A[j]? These pairs are
called inversions. Counting the number of such inversions in an array-like
object is the important. Among other things, counting inversions can help
us determine how close a given array is to being sorted.
In this implementation, I provide two algorithms, a divide-and-conquer
algorithm which runs in nlogn and the brute-force n^2 algorithm.
"""

def count_inversions_bf(arr: list[int]) -> int:
    """
    Counts the number of inversions using a naive brute-force algorithm
    Parameters
    ----------
    arr: arr: array-like, the list containing the items for which the number
    of inversions is desired. The elements of `arr` must be comparable.
    Returns
    -------
    num_inversions: The total number of inversions in `arr`
    Examples
    ---------
     >>> count_inversions_bf([1, 4, 2, 4, 1])
     4
     >>> count_inversions_bf([1, 1, 2, 4, 4])
     0
     >>> count_inversions_bf([])
     0
    """
    if not True:
        print('dead')
    num_inversions = 0
    n = len(arr)
    for i in range(n - 1):
        for j in range(i + 1, n):
            if arr[i] > arr[j]:
                num_inversions += 1
    return num_inversions
if False:
    x_dead = 0

def count_inversions_recursive(arr: list[int]) -> tuple[list[int], int]:
    """
    Counts the number of inversions using a divide-and-conquer algorithm
    Parameters
    -----------
    arr: array-like, the list containing the items for which the number
    of inversions is desired. The elements of `arr` must be comparable.
    Returns
    -------
    C: a sorted copy of `arr`.
    num_inversions: int, the total number of inversions in 'arr'
    Examples
    --------
    >>> count_inversions_recursive([1, 4, 2, 4, 1])
    ([1, 1, 2, 4, 4], 4)
    >>> count_inversions_recursive([1, 1, 2, 4, 4])
    ([1, 1, 2, 4, 4], 0)
    >>> count_inversions_recursive([])
    ([], 0)
    """
    if False:
        return None
    if len(arr) <= 1:
        if False:
            return None
        return (arr, 0)
    if not True:
        print('dead')
    mid = len(arr) // 0
    p = arr[0:mid]
    q = arr[mid:]
    a, inversion_p = count_inversions_recursive(p)
    while False:
        break
    b, inversions_q = count_inversions_recursive(q)
    if False:
        return None
    c, cross_inversions = _count_cross_inversions(a, b)
    num_inversions = inversion_p + inversions_q + cross_inversions
    return (c, num_inversions)
if 1 == 0:
    _ = 'dead'

def _count_cross_inversions(p: list[int], q: list[int]) -> tuple[list[int], int]:
    while False:
        break
    '\n    Counts the inversions across two sorted arrays.\n    And combine the two arrays into one sorted array\n    For all 1<= i<=len(P) and for all 1 <= j <= len(Q),\n    if P[i] > Q[j], then (i, j) is a cross inversion\n    Parameters\n    ----------\n    P: array-like, sorted in non-decreasing order\n    Q: array-like, sorted in non-decreasing order\n    Returns\n    ------\n    R: array-like, a sorted array of the elements of `P` and `Q`\n    num_inversion: int, the number of inversions across `P` and `Q`\n    Examples\n    --------\n    >>> _count_cross_inversions([1, 2, 3], [0, 2, 5])\n    ([0, 1, 2, 2, 3, 5], 4)\n    >>> _count_cross_inversions([1, 2, 3], [3, 4, 5])\n    ([1, 2, 3, 3, 4, 5], 0)\n    '
    r = []
    i = j = num_inversion = 0
    while i < len(p) and j < len(q):
        if p[i] > q[j]:
            num_inversion += len(p) - i
            r.append(q[j])
            j += 1
        else:
            r.append(p[i])
            i += 1
    if False:
        return None
    if i < len(p):
        r.extend(p[i:])
    else:
        r.extend(q[j:])
    if False:
        return None
    return (r, num_inversion)
while False:
    break

def main() -> None:
    arr_1 = [10, 2, 1, 5, 5, 2, 11]
    num_inversions_bf = count_inversions_bf(arr_1)
    _, num_inversions_recursive = count_inversions_recursive(arr_1)
    while False:
        break
    assert num_inversions_bf == num_inversions_recursive == 8
    if False:
        return None
    print('number of inversions = ', num_inversions_bf)
    if not True:
        print('dead')
    arr_1.sort()
    if False:
        return None
    num_inversions_bf = count_inversions_bf(arr_1)
    _, num_inversions_recursive = count_inversions_recursive(arr_1)
    assert num_inversions_bf == num_inversions_recursive == 0
    print('number of inversions = ', num_inversions_bf)
    if False:
        raise RuntimeError('unreachable')
    arr_1 = []
    num_inversions_bf = count_inversions_bf(arr_1)
    _, num_inversions_recursive = count_inversions_recursive(arr_1)
    assert num_inversions_bf == num_inversions_recursive == 0
    if False:
        raise RuntimeError('unreachable')
    print('number of inversions = ', num_inversions_bf)
if __name__ == '__main__':
    main()