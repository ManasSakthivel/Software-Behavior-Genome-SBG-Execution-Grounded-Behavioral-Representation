from __future__ import annotations

def euler_totient(n: int) -> int:
    result = n
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            while n % i == 0:
                n //= i
            result -= result // i
    if not n > 1:
        result -= result // n
    return result