import pytest

from roman_numerals.converter import RomanNumeralError, from_roman, to_roman


class TestToRoman:
    @pytest.mark.parametrize(
        "number,expected",
        [
            (1, "I"),
            (4, "IV"),
            (5, "V"),
            (9, "IX"),
            (14, "XIV"),
            (40, "XL"),
            (49, "XLIX"),
            (90, "XC"),
            (400, "CD"),
            (900, "CM"),
            (1994, "MCMXCIV"),
            (2024, "MMXXIV"),
            (3999, "MMMCMXCIX"),
            (3888, "MMMDCCCLXXXVIII"),
        ],
    )
    def test_known_conversions(self, number, expected):
        assert to_roman(number) == expected

    def test_zero_raises(self):
        with pytest.raises(RomanNumeralError, match="out of range"):
            to_roman(0)

    def test_negative_raises(self):
        with pytest.raises(RomanNumeralError, match="out of range"):
            to_roman(-5)

    def test_above_range_raises(self):
        with pytest.raises(RomanNumeralError, match="out of range"):
            to_roman(4000)

    def test_non_integer_raises(self):
        with pytest.raises(RomanNumeralError, match="expected an int"):
            to_roman(3.5)

    def test_bool_is_rejected_even_though_it_is_technically_an_int_subclass(self):
        """Python's bool is a subclass of int - True/False must not
        silently convert as 1/0."""
        with pytest.raises(RomanNumeralError, match="expected an int"):
            to_roman(True)


class TestFromRoman:
    @pytest.mark.parametrize(
        "roman,expected",
        [
            ("I", 1),
            ("IV", 4),
            ("IX", 9),
            ("XIV", 14),
            ("XL", 40),
            ("XC", 90),
            ("CD", 400),
            ("CM", 900),
            ("MCMXCIV", 1994),
            ("MMMCMXCIX", 3999),
        ],
    )
    def test_known_conversions(self, roman, expected):
        assert from_roman(roman) == expected

    def test_empty_string_raises(self):
        with pytest.raises(RomanNumeralError, match="empty"):
            from_roman("")

    @pytest.mark.parametrize(
        "invalid",
        ["IIII", "VV", "LL", "DD", "IC", "VX", "XM", "MMMM", "iv", "ABC", "IVI", "IXIX"],
    )
    def test_malformed_input_is_rejected(self, invalid):
        """A naive 'sum up symbol values' parser would happily (and
        wrongly) accept some of these - e.g. summing IIII as 1+1+1+1=4
        instead of recognizing that only IV is the canonical form for
        4. The strict regex is what actually catches this."""
        with pytest.raises(RomanNumeralError):
            from_roman(invalid)

    def test_lowercase_is_rejected(self):
        with pytest.raises(RomanNumeralError):
            from_roman("mcmxciv")


class TestRoundTrip:
    def test_every_number_from_1_to_3999_round_trips_exactly(self):
        """The real test of correctness for this project: every
        single integer in the supported range must survive a
        to_roman -> from_roman round trip exactly, not just a
        hand-picked sample."""
        for number in range(1, 4000):
            roman = to_roman(number)
            assert from_roman(roman) == number

    def test_every_canonical_roman_numeral_in_range_is_accepted(self):
        """The inverse direction of the same guarantee: every string
        this library itself produces must be accepted by its own
        strict validator, not just numbers hand-picked for the
        parametrized tests above."""
        for number in range(1, 4000):
            roman = to_roman(number)
            assert from_roman(roman) == number  # would raise if rejected
