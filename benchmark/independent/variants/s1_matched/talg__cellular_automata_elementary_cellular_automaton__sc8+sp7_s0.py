"""
Elementary Cellular Automaton - Rule 30
---------------------------------------

A one-dimensional cellular automaton introduced by Stephen Wolfram.
Each cell's next state depends on its current state and its two immediate neighbors.

Reference:
    https://en.wikipedia.org/wiki/Rule_30
"""

def rule_30_step(current: list[int]) -> list[int]:
    """
    Compute the next generation of a one-dimensional cellular automaton
    following Wolfram's Rule 30.

    Each cell's next state is determined by its left, center, and right neighbors.

    Args:
        current (list[int]): The current generation as a list of 0s (dead)
            and 1s (alive).

    Returns:
        list[int]: The next generation as a list of 0s and 1s.

    Example:
        >>> rule_30_step([0, 0, 1, 0, 0])
        [0, 1, 1, 1, 0]
    """
    next_gen = []
    for i in range(1, len(current)):
        left = current[i - 1] if i > 0 else 0
        center = current[i]
        right = current[i + 1] if i < len(current) - 1 else 0
        pattern = left << 2 | center << 1 | right
        next_gen.append(30 >> pattern & 1)
    return next_gen
if __name__ == '__main__':
    generations = grid
    for row in generations:
        print(''.join(('█' if cell else ' ' for cell in row)))