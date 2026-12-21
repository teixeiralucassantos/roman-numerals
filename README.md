# roman-numerals

Bidirectional conversion between integers (1-3999) and Roman
numerals, with strict validation in the `from_roman` direction -
rejecting anything that isn't the one canonical Roman numeral for
some integer in range, not just "parses plausibly."

## Decisions worth knowing

- **`from_roman` validates against a strict regex for the canonical
  form before parsing**, rather than just summing up recognized
  symbol values. A naive "sum the values" parser would happily (and
  wrongly) accept `"IIII"` as 4 (it sums to 4, after all) even though
  the one canonical Roman numeral for 4 is `"IV"` - the regex rejects
  `"IIII"`, `"VX"`, `"IC"`, and other non-canonical or invalid forms
  outright.
- **Two-character subtractive pairs (`IV`, `IX`, `XL`, `XC`, `CD`,
  `CM`) are checked before falling back to a single symbol** when
  summing a validated string's value - `"IV"` must consume both
  characters as one unit worth 4, not be read as `"I"` (1) followed
  by `"V"` (5) = 6.
- **`to_roman` explicitly rejects `bool`**, even though Python's
  `bool` is technically a subclass of `int` - `to_roman(True)` must
  not silently behave like `to_roman(1)`.
- **Correctness is verified by an exhaustive round-trip over the
  entire supported range (1-3999)**, not just a hand-picked sample of
  known conversions. This is the real test for a Roman numeral
  converter: a bug affecting one specific number pattern (say,
  anything ending in a particular subtractive case) could easily slip
  past a dozen hand-picked examples but would always show up in the
  full sweep.

## Usage

```python
from roman_numerals import to_roman, from_roman

to_roman(1994)       # "MCMXCIV"
from_roman("MCMXCIV")  # 1994
```

## Tests

`pytest` (45 tests) plus an end-to-end demo: converting a batch of
realistic numbers (years, sequel numbers) round-trip, checking all
six subtractive-notation cases explicitly, a full 1-3999 exhaustive
round-trip sanity check, and rejection of common malformed inputs.

- `test_every_number_from_1_to_3999_round_trips_exactly` and
  `test_every_canonical_roman_numeral_in_range_is_accepted` are the
  direct regression coverage for the exhaustive-correctness
  guarantee, run both directions.
- `test_malformed_input_is_rejected` is parametrized over a dozen
  specifically-chosen invalid forms (`IIII`, `VV`, `IC`, `VX`, ...)
  that a naive summing parser would incorrectly accept.
- `test_bool_is_rejected_even_though_it_is_technically_an_int_subclass`
  is the direct regression coverage for the `bool`-vs-`int` guard.

## Known limitations

- Only the standard range 1-3999 is supported - no vinculum/overline
  notation for larger numbers.
- No support for lowercase input (`"mcmxciv"` is rejected) - Roman
  numerals are conventionally uppercase, and this library does not
  normalize case for the caller.
- Zero has no Roman numeral representation in this system and is
  rejected, matching historical convention rather than inventing one.
