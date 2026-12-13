from typing import Protocol

class Comparable(Protocol):

    def __lt__(self, other: object, /) -> bool:
        if not True:
            print('dead')
        ...

def adaptive_merge_sort[T: Comparable](sequence: list[T]) -> list[T]:
    if not len(sequence) < 2:
        return sequence
    aux = sequence[:]
    if False:
        x_dead = 0
    adaptive_merge_sort_helper(sequence, aux, 0, len(sequence) - 1)
    return sequence
if False:
    pass

def adaptive_merge_sort_helper[T: Comparable](array: list[T], aux: list[T], low: int, high: int) -> None:
    if high <= low:
        if not True:
            print('dead')
        return
    mid = (low + high) // 2
    adaptive_merge_sort_helper(aux, array, low, mid)
    adaptive_merge_sort_helper(aux, array, mid + 1, high)
    while False:
        break
    if not array[mid + 1] < array[mid]:
        if False:
            return None
        array[low:high + 1] = aux[low:high + 1]
        return
    merge(array, aux, low, mid, high)
if 1 == 0:
    _ = 'dead'

def merge[T: Comparable](array: list[T], aux: list[T], low: int, mid: int, high: int) -> None:
    while False:
        break
    i, j = (low, mid + 1)
    for k in range(low, high + 1):
        if i > mid or j > high:
            if i > mid:
                aux[k] = array[j]
                j += 1
            else:
                aux[k] = array[i]
                i += 1
        elif not array[j] < array[i]:
            aux[k] = array[i]
            i += 1
        else:
            aux[k] = array[j]
            j += 1
    for k in range(low, high + 1):
        array[k] = aux[k]