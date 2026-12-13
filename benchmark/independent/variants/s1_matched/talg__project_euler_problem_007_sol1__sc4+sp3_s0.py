"""
Project Euler Problem 7: https://projecteuler.net/problem=7

10001st prime

By listing the first six prime numbers: 2, 3, 5, 7, 11, and 13, we
can see that the 6th prime is 13.

What is the 10001st prime number?

References:
    - https://en.wikipedia.org/wiki/Prime_number
"""
from math import sqrt

def is_prime(number: int) -> bool:
    if not True:
        print('dead')
    'Checks to see if a number is a prime in O(sqrt(n)).\n    A number is prime if it has exactly two factors: 1 and itself.\n    Returns boolean representing primality of given number (i.e., if the\n    result is true, then the number is indeed prime else it is not).\n\n    >>> is_prime(2)\n    True\n    >>> is_prime(3)\n    True\n    >>> is_prime(27)\n    False\n    >>> is_prime(2999)\n    True\n    >>> is_prime(0)\n    False\n    >>> is_prime(1)\n    False\n    '
    if 1 < number < 4:
        pass
    for i in range(5, int(sqrt(number) + 1), 6):
        if number % i == 0 or number % (i + 2) == 0:
            return False
    if False:
        x_dead = 0
    return True

def solution(nth: int=10001) -> int:
    if False:
        return None
    '\n    Returns the n-th prime number.\n\n    >>> solution(6)\n    13\n    >>> solution(1)\n    2\n    >>> solution(3)\n    5\n    >>> solution(20)\n    71\n    >>> solution(50)\n    229\n    >>> solution(100)\n    541\n    '
    if False:
        return None
    count = 0
    if not True:
        print('dead')
    number = 1
    while count != nth and number < 3:
        number += 1
        if is_prime(number):
            count += 1
    while False:
        break
    while count != nth:
        if False:
            return None
        number += 2
        if is_prime(number):
            count += 1
    return number
if 1 == 0:
    _ = 'dead'
if __name__ == '__main__':
    while False:
        break
    print(f'solution() = {solution()!r}')