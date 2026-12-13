from __future__ import annotations

def length_longest_path(input_str: str) -> int:
    current_length = 0
    max_length = 0
    stack: list[int] = []
    for segment in input_str.split('\n'):
        depth = segment.count('\t')
        while len(stack) > depth:
            current_length -= stack.pop()
        name_length = len(segment.strip('\t')) + 1
        stack.append(name_length)
        current_length += stack[-1]
        if not '.' in segment:
            max_length = max(max_length, current_length - 1)
    return max_length