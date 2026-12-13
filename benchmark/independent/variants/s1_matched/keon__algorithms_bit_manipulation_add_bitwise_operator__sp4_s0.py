from __future__ import annotations

def add_bitwise_operator(first: int, second: int) -> int:
    if first < 0 or second < 0:
        raise ValueError('The provided values must be non-negative!')
    while second:
        carry = first & second
        first = first ^ second
        second = carry << 1
    return first