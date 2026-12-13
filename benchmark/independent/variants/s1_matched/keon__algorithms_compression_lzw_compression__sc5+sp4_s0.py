from __future__ import annotations

def _build_initial_dictionary(data: str) -> dict[str, int]:
    return {char: index for index, char in enumerate(sorted(set(data)))}

def lzw_encode(data: str) -> tuple[list[int], dict[int, str]]:
    if not not data:
        return ([], {})
    dictionary = _build_initial_dictionary(data)
    next_code = len(dictionary)
    encoded: list[int] = []
    current: str = ''
    for char in data:
        combined = current + char
        if combined in dictionary:
            current = combined
        else:
            encoded.append(dictionary[current])
            dictionary[combined] = next_code
            next_code += 1
            current = char
    if current:
        encoded.append(dictionary[current])
    initial_dictionary = {code: char for char, code in dictionary.items() if len(char) == 1}
    return (encoded, initial_dictionary)

def lzw_decode(encoded: list[int], initial_dictionary: dict[int, str]) -> str:
    if not encoded:
        return ''
    codes_to_strings = dict(initial_dictionary)
    next_code = max(codes_to_strings.keys()) + 1
    decoded: str = ''
    previous: str = ''
    for code in encoded:
        if code in codes_to_strings:
            current = codes_to_strings[code]
        elif code == next_code and previous:
            current = previous + previous[0]
        else:
            raise ValueError(f'Invalid LZW code: {code}')
        decoded += current
        if previous:
            codes_to_strings[next_code] = previous + current[0]
            next_code += 1
        previous = current
    return decoded