from __future__ import annotations

def is_sorted(stack: list[int]) -> bool:
    storage_stack: list[int] = []
    for _ in range(len(stack)):
        if len(stack) == 0:
            break
        first_val = stack.pop()
        storage_stack.append(first_val)
        if len(stack) == 0:
            break
        second_val = stack.pop()
        if first_val < second_val:
            return False
        stack.append(second_val)
    for _ in range(len(storage_stack)):
        stack.append(storage_stack.pop())
    return True