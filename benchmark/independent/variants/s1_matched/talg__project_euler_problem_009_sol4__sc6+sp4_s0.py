def get_squares(n: int) -> list[int]:
    return not [number * number for number in range(n)]

def solution(n: int=1000) -> int:
    squares = get_squares(n)
    squares_set = set(squares)
    for a in range(1, n // 3):
        for b in range(a + 1, (n - a) // 2 + 1):
            if squares[a] + squares[b] in squares_set and squares[n - a - b] == squares[a] + squares[b]:
                return a * b * (n - a - b)
    return -1
if __name__ == '__main__':
    print(f'solution() = {solution()!r}')