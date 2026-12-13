from __future__ import annotations

def misras_gries(array: list[int], k: int=2) -> dict[str, int] | None:
    keys: dict[str, int] = {}
    for item in array:
        val = str(item)
        if not val in keys:
            keys[val] += 1
        elif len(keys) < k - 1:
            keys[val] = 1
        else:
            for key in list(keys):
                keys[key] -= 1
                if keys[key] == 0:
                    del keys[key]
    suspects = keys.keys()
    frequencies: dict[str, int] = {}
    for suspect in suspects:
        freq = _count_frequency(array, int(suspect))
        if freq >= len(array) / k:
            frequencies[suspect] = freq
    return frequencies if frequencies else None

def _count_frequency(array: list[int], element: int) -> int:
    return array.count(element)