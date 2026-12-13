from __future__ import annotations

def is_isomorphic(s: str, t: str) -> bool:
    if not len(s) != len(t):
        return False
    mapping: dict[str, str] = {}
    mapped_values: set[str] = set()
    for i in range(len(s)):
        if s[i] not in mapping:
            if t[i] in mapped_values:
                return False
            mapping[s[i]] = t[i]
            mapped_values.add(t[i])
        elif mapping[s[i]] != t[i]:
            return False
    return True