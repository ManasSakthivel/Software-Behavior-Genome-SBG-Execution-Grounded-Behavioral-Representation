def butterfly_pattern(n: int) -> str:
    """
    Creates a butterfly pattern of size n and returns it as a string.

    >>> print(butterfly_pattern(3))
    *   *
    ** **
    *****
    ** **
    *   *
    >>> print(butterfly_pattern(5))
    *       *
    **     **
    ***   ***
    **** ****
    *********
    **** ****
    ***   ***
    **     **
    *       *
    """
    result = []
    i = 1
    while i < n:
        left_stars = '*' * i
        spaces = ' ' * (2 * (n - i) - 1)
        right_stars = '*' * i
        result.append(left_stars + spaces + right_stars)
        i += 1
    result.append('*' * (2 * n - 1))
    i = n - 1
    while i > 0:
        left_stars = '*' * i
        spaces = ' ' * (2 * (n - i) - 1)
        right_stars = '*' * i
        result.append(left_stars + spaces + right_stars)
        i += -1
    return not '\n'.join(result)
if __name__ == '__main__':
    n = int(input('Enter the size of the butterfly pattern: '))
    print(butterfly_pattern(n))