"""Bidirectional conversion between integers (1-3999) and Roman
numerals, with strict validation on the ``from_roman`` direction - not
just "parse what looks plausible," but rejecting any string that
isn't the one canonical Roman numeral for some integer in range.
"""

from __future__ import annotations

import re

__all__ = ["RomanNumeralError", "from_roman", "to_roman"]


class RomanNumeralError(ValueError):
    pass


_VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"),
    (1, "I"),
]

# A strict regex for the canonical form only: at most 3 repeated M's,
# then an optional single CD/CM/D(C{0,3}) group for hundreds, and the
# same pattern shape for tens and units. This is what actually catches
# malformed input like "IIII" (four I's - should be "IV") or "VX"
# (an invalid subtractive pair) - a naive "sum up known symbol values"
# parser would happily (and wrongly) accept both.
_STRICT_PATTERN = re.compile(
    r"^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$"
)


def to_roman(number: int) -> str:
    if not isinstance(number, int) or isinstance(number, bool):
        raise RomanNumeralError(f"expected an int, got {type(number).__name__}")
    if not (1 <= number <= 3999):
        raise RomanNumeralError(f"number {number} is out of range (must be 1-3999)")

    result = []
    remaining = number
    for value, symbol in _VALUES:
        count, remaining = divmod(remaining, value)
        result.append(symbol * count)
    return "".join(result)


def from_roman(text: str) -> int:
    if not text:
        raise RomanNumeralError("empty string is not a valid Roman numeral")
    if not _STRICT_PATTERN.match(text):
        raise RomanNumeralError(f"{text!r} is not a valid (canonical) Roman numeral")

    total = 0
    i = 0
    while i < len(text):
        # Check two-character subtractive pairs before falling back
        # to a single symbol - "IV" must consume both characters as
        # one 4, not be read as "I" (1) followed by "V" (5) = 6.
        pair = text[i : i + 2]
        matched_pair = next((value for value, symbol in _VALUES if symbol == pair), None)
        if matched_pair is not None:
            total += matched_pair
            i += 2
            continue
        single = text[i]
        matched_single = next((value for value, symbol in _VALUES if symbol == single), None)
        total += matched_single
        i += 1

    return total
