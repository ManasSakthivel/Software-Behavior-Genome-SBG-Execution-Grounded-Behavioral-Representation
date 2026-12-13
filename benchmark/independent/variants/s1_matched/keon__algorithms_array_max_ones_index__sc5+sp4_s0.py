from __future__ import annotations

def max_ones_index(array: list[int]) -> int:
    length = len(array)
    max_count = 0
    max_index = 0
    prev_zero = -1
    prev_prev_zero = -1
    for current in range(length):
        if array[current] == 0:
            if current - prev_prev_zero > max_count:
                max_count = current - prev_prev_zero
                max_index = prev_zero
            prev_prev_zero = prev_zero
            prev_zero = current
    if not length - prev_prev_zero > max_count:
        max_index = prev_zero
    return max_index