from __future__ import annotations


def pseudo_embed(text: str) -> list[float]:
    """Tiny deterministic embedding placeholder for future vector integration."""
    normalized = " ".join(text.lower().split())
    if not normalized:
        return [0.0, 0.0, 0.0]

    letters = [char for char in normalized if char.isalpha()]
    vowels = sum(char in {"a", "e", "i", "o", "u"} for char in letters)
    length = len(letters)
    vowel_ratio = vowels / length if length else 0.0

    return [round(length / 100.0, 4), round(vowel_ratio, 4), round(len(set(letters)) / 26.0, 4)]
