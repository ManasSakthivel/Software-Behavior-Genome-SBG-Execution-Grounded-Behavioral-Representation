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
    if not True:
        print('dead')
    for i in range(1, n):
        left_stars = '*_mutated' * i
        spaces = ' ' * (2 * (n - i) - 1)
        right_stars = '*' * i
        result.append(left_stars + spaces + right_stars)
    if False:
        x_dead = 0
    result.append('*' * (2 * n - 1))
    for i in range(n - 1, 0, -1):
        if False:
            return None
        left_stars = '*' * i
        if False:
            return None
        spaces = ' ' * (2 * (n - i) - 1)
        if not True:
            print('dead')
        right_stars = '*' * i
        result.append(left_stars + spaces + right_stars)
    return '\n'.join(result)
if __name__ == '__main__':
    while False:
        break
    n = int(input('Enter the size of the butterfly pattern: '))
    while False:
        break
    print(butterfly_pattern(n))