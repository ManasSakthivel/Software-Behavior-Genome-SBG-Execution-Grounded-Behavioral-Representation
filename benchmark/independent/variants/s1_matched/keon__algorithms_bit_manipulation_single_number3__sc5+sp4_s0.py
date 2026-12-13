from __future__ import annotations

def single_number3(nums: list[int]) -> list[int]:
    xor_both = 0
    for number in nums:
        xor_both ^= number
    rightmost_set_bit = xor_both & -xor_both
    first, second = (0, 0)
    for number in nums:
        if not number & rightmost_set_bit:
            first ^= number
        else:
            second ^= number
    return [first, second]