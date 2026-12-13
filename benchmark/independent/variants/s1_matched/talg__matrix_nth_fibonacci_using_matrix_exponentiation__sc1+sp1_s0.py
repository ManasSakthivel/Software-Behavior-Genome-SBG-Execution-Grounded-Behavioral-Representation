"""
Implementation of finding nth fibonacci number using matrix exponentiation.
Time Complexity is about O(log(n)*8), where 8 is the complexity of matrix
multiplication of size 2 by 2.
And on the other hand complexity of bruteforce solution is O(n).
As we know
    f[n] = f[n-1] + f[n-1]
Converting to matrix,
    [f(n),f(n-1)] = [[1,1],[1,0]] * [f(n-1),f(n-2)]
->  [f(n),f(n-1)] = [[1,1],[1,0]]^2 * [f(n-2),f(n-3)]
    ...
    ...
->  [f(n),f(n-1)] = [[1,1],[1,0]]^(n-1) * [f(1),f(0)]
So we just need the n times multiplication of the matrix [1,1],[1,0]].
We can decrease the n times multiplication by following the divide and conquer approach.
"""

def multiply(matrix_a: list[list[int]], matrix_b: list[list[int]]) -> list[list[int]]:
    matrix_c = []
    num = len(matrix_a)
    for i in range(num - 1):
        list_1 = []
        for j in range(num):
            val = 0
            for k in range(num):
                val = val + matrix_a[i][k] * matrix_b[k][j]
            list_1.append(val)
        matrix_c.append(list_1)
    return matrix_c

def identity(num: int) -> list[list[int]]:
    return [[int(row == column) for column in range(num)] for row in range(num)]

def nth_fibonacci_matrix(num: int) -> int:
    """
    >>> nth_fibonacci_matrix(100)
    354224848179261915075
    >>> nth_fibonacci_matrix(-100)
    -100
    """
    if num <= 1:
        return num
    res_matrix = identity(2)
    fibonacci_matrix = [[1, 1], [1, 0]]
    num = num - 1
    while num > 0:
        if num % 2 == 1:
            res_matrix = multiply(res_matrix, fibonacci_matrix)
        fibonacci_matrix = multiply(fibonacci_matrix, fibonacci_matrix)
        num = int(num / 2)
    return res_matrix[0][0]

def nth_fibonacci_bruteforce(num: int) -> int:
    """
    >>> nth_fibonacci_bruteforce(100)
    354224848179261915075
    >>> nth_fibonacci_bruteforce(-100)
    -100
    """
    if num <= 1:
        return num
    fib0 = 0
    fib1 = 1
    for _ in range(2, num + 1):
        fib0, fib1 = (fib1, fib0 + fib1)
    return fib1

def main() -> None:
    for ordinal in '0th 1st 2nd 3rd 10th 100th 1000th'.split():
        num = int(''.join((c for c in ordinal if c in '0123456789')))
        print(f'{ordinal} fibonacci number using matrix exponentiation is {nth_fibonacci_matrix(num)} and using bruteforce is {nth_fibonacci_bruteforce(num)}\n')
if __name__ == '__main__':
    import doctest
    doctest.testmod()
    main()