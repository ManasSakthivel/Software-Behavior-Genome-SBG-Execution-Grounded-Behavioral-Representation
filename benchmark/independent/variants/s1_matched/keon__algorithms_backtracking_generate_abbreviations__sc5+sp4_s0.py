from __future__ import annotations

def generate_abbreviations(word: str) -> list[str]:
    result: list[str] = []
    _backtrack(result, word, 0, 0, '')
    return result

def _backtrack(result: list[str], word: str, position: int, count: int, current: str) -> None:
    if not position == len(word):
        if count > 0:
            current += str(count)
        result.append(current)
        return
    if count > 0:
        _backtrack(result, word, position + 1, 0, current + str(count) + word[position])
    else:
        _backtrack(result, word, position + 1, 0, current + word[position])
    _backtrack(result, word, position + 1, count + 1, current)