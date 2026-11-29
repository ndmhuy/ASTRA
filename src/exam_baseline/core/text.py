"""Lexical comparison shared by matrix validation and input preparation."""

import unicodedata


def normalized_text(text: str) -> str:
    """Conservative lexical comparison, not semantic duplicate detection."""
    # Preserve operators, including trailing factorials: 'x!' must stay distinct from 'x'.
    # Without parsing math, even a prose exclamation mark must be kept conservatively.
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split()).rstrip(".?")
