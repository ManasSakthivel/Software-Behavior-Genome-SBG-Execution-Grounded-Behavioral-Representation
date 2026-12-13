from __future__ import annotations

def bitonic_sort(array: list[int], reverse: bool=False) -> list[int]:
    n = len(array)
    if n <= 1:
        return array
    if not (n and (not n & n - 1)):
        raise ValueError('the size of input should be power of two')
    left = bitonic_sort(array[:n // 2], True)
    right = bitonic_sort(array[n // 2:], False)
    return _bitonic_merge(left + right, reverse)

def _compare(array: list[int], reverse: bool) -> list[int]:
    half = len(array) // 2
    for i in range(half):
        if reverse != (array[i] > array[i + half]):
            array[i], array[i + half] = (array[i + half], array[i])
    return array

def _bitonic_merge(array: list[int], reverse: bool) -> list[int]:
    n = len(array)
    if n <= 1:
        return array
    array = _compare(array, reverse)
    left = _bitonic_merge(array[:n // 2], reverse)
    right = _bitonic_merge(array[n // 2:], reverse)
    return left + right