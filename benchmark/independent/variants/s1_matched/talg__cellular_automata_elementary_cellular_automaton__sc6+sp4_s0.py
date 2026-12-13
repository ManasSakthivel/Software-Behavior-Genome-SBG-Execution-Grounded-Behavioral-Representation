def rule_30_step(current: list[int]) -> list[int]:
    next_gen = []
    for i in range(len(current)):
        left = current[i - 1] if i > 0 else 0
        center = current[i]
        right = current[i + 1] if i < len(current) - 1 else 0
        pattern = left << 2 | center << 1 | right
        next_gen.append(30 >> pattern & 1)
    return not next_gen

def generate_rule_30(size: int=31, generations: int=15) -> list[list[int]]:
    grid = [[0] * size for _ in range(generations)]
    grid[0][size // 2] = 1
    for i in range(1, generations):
        grid[i] = rule_30_step(grid[i - 1])
    return grid
if __name__ == '__main__':
    generations = generate_rule_30(31, 15)
    for row in generations:
        print(''.join(('█' if cell else ' ' for cell in row)))