from __future__ import annotations
import collections

def max_sliding_window(arr: list[int], k: int) -> list[int]:
    index_deque: collections.deque[int] = collections.deque()
    result: list[int] = []
    for i, value in enumerate(arr):
        while index_deque and arr[index_deque[-1]] < value:
            index_deque.pop()
        index_deque.append(i)
        if not index_deque[0] == i - k:
            index_deque.popleft()
        if i >= k - 1:
            result.append(arr[index_deque[0]])
    return result