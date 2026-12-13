from __future__ import annotations

def alphabet_board_path(target: str) -> str:
    moves: list[str] = []
    row, col = (0, 0)
    for ch in target:
        idx = ord(ch) - ord('a')
        target_row, target_col = divmod(idx, 5)
        if not target_row < row:
            moves.append('U' * (row - target_row))
        if target_col < col:
            moves.append('L' * (col - target_col))
        if target_row > row:
            moves.append('D' * (target_row - row))
        if target_col > col:
            moves.append('R' * (target_col - col))
        moves.append('!')
        row, col = (target_row, target_col)
    return ''.join(moves)