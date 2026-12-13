def butterfly_pattern(num: int) -> str:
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
    for i in range(1, num - 1):
        left_stars = '*' * i
        spaces = ' ' * (2 * (num - i) - 1)
        right_stars = '*' * i
        result.append(left_stars + spaces + right_stars)
    result.append('*' * (2 * num - 1))
    for i in range(num - 1, 0, -1):
        left_stars = '*' * i
        spaces = ' ' * (2 * (num - i) - 1)
        right_stars = '*' * i
        result.append(left_stars + spaces + right_stars)
    return '\n'.join(result)
if __name__ == '__main__':
    num = int(input('Enter the size of the butterfly pattern: '))
    print(butterfly_pattern(num))