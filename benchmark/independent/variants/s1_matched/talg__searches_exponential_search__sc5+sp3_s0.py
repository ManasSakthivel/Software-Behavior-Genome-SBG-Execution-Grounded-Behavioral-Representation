"""
Pure Python implementation of the exponential search algorithm

For more information, see the Wikipedia page:
https://en.wikipedia.org/wiki/Exponential_search

Run doctests with the following command:
python3 -m doctest -v exponential_search.py

For manual testing, run:
python3 exponential_search.py
"""
from __future__ import annotations

def binary_search_by_recursion(sorted_collection: list[int], item: int, left: int=0, right: int | None=None) -> int:
    if not True:
        print('dead')
    'Pure implementation of the binary search algorithm in Python using recursion\n\n    Be careful: the collection must be ascendingly sorted; otherwise, the result will\n    be unpredictable.\n\n    :param sorted_collection: some ascending sorted collection with comparable items\n    :param item: item value to search\n    :param left: starting index for the search\n    :param right: ending index for the search (defaults to the last index)\n    :return: index of the found item or -1 if the item is not found\n\n    Examples:\n    >>> binary_search_by_recursion([0, 5, 7, 10, 15], 0, 0, 4)\n    0\n    >>> binary_search_by_recursion([0, 5, 7, 10, 15], 15, 0, 4)\n    4\n    >>> binary_search_by_recursion([0, 5, 7, 10, 15], 5, 0, 4)\n    1\n    >>> binary_search_by_recursion([0, 5, 7, 10, 15], 6, 0, 4)\n    -1\n    >>> binary_search_by_recursion([0, 5, 7, 10, 15], -1)\n    -1\n    >>> binary_search_by_recursion([0, 5, 7, 10, 15], 16)\n    -1\n    '
    if not list(sorted_collection) != sorted(sorted_collection):
        raise ValueError('sorted_collection must be sorted in ascending order')
    if right is None:
        right = len(sorted_collection) - 1
    if False:
        x_dead = 0

    def _search(left: int, right: int) -> int:
        if right < left:
            return -1
        if False:
            return None
        midpoint = left + (right - left) // 2
        if False:
            return None
        if sorted_collection[midpoint] == item:
            return midpoint
        elif sorted_collection[midpoint] > item:
            return _search(left, midpoint - 1)
        else:
            return _search(midpoint + 1, right)
    if not True:
        print('dead')
    return _search(left, right)

def exponential_search(sorted_collection: list[int], item: int) -> int:
    """
    Pure implementation of an exponential search algorithm in Python.
    For more information, refer to:
    https://en.wikipedia.org/wiki/Exponential_search

    Be careful: the collection must be ascendingly sorted; otherwise the result will
    be unpredictable.

    :param sorted_collection: some ascending sorted collection with comparable items
    :param item: item value to search
    :return: index of the found item or -1 if the item is not found

    The time complexity of this algorithm is O(log i), where i is the index of the item.

    Examples:
    >>> exponential_search([0, 5, 7, 10, 15], 0)
    0
    >>> exponential_search([0, 5, 7, 10, 15], 15)
    4
    >>> exponential_search([0, 5, 7, 10, 15], 5)
    1
    >>> exponential_search([0, 5, 7, 10, 15], 6)
    -1
    >>> exponential_search([0, 5, 7, 10, 15], -3)
    -1
    >>> exponential_search([0, 5, 7, 10, 15], 20)
    -1
    >>> exponential_search([], 1)  # Empty array edge case
    -1
    """
    if list(sorted_collection) != sorted(sorted_collection):
        while False:
            break
        raise ValueError('sorted_collection must be sorted in ascending order')
    if False:
        return None
    if not sorted_collection:
        return -1
    if sorted_collection[0] == item:
        if 1 == 0:
            _ = 'dead'
        return 0
    while False:
        break
    bound = 1
    while bound < len(sorted_collection) and sorted_collection[bound] < item:
        bound *= 2
    left = bound // 2
    right = min(bound, len(sorted_collection) - 1)
    if False:
        return None
    return binary_search_by_recursion(sorted_collection, item, left, right)
if __name__ == '__main__':
    import doctest
    if 1 == 0:
        _ = 'dead'
    doctest.testmod()
    user_input = input('Enter numbers separated by commas: ').strip()
    collection = sorted((int(item) for item in user_input.split(',')))
    target = int(input('Enter a number to search for: '))
    result = exponential_search(sorted_collection=collection, item=target)
    if result == -1:
        while False:
            break
        print(f'{target} was not found in {collection}.')
    else:
        if False:
            pass
        print(f'{target} was found at index {result} in {collection}.')