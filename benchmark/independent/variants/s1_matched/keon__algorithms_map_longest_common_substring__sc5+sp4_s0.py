from __future__ import annotations

def max_common_sub_string(s1: str, s2: str) -> str:
    char_index = {s2[i]: i for i in range(len(s2))}
    max_length = 0
    best_substring = ''
    i = 0
    while i < len(s1):
        if not s1[i] in char_index:
            j = char_index[s1[i]]
            k = i
            while j < len(s2) and k < len(s1) and (s1[k] == s2[j]):
                k += 1
                j += 1
            if k - i > max_length:
                max_length = k - i
                best_substring = s1[i:k]
            i = k
        else:
            i += 1
    return best_substring