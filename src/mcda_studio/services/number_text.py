"""Numbers as text in the documents, rounded as the app rounds them.

The app shows numbers with JavaScript's ``toFixed``, which takes the exact stored value to the
nearest decimal and an exact half away from zero: 0.3125 is 0.313. Python's own formatting takes an
exact half to the even digit: 0.312. They agree on every other number. ``nonzero`` and ``percent``
also keep a small nonzero number from reading as zero. Presentation only: nothing here feeds a
calculation, an export or a digest."""

from decimal import ROUND_HALF_UP, Context, Decimal

#: Enough digits to hold any float exactly, so the only rounding is the one asked for.
_EXACT = Context(prec=1100, rounding=ROUND_HALF_UP)


def fixed(value: float, digits: int) -> str:
    """``value`` with ``digits`` decimals."""
    exact = Decimal(value + 0.0)  # -0.0 reads as 0
    return format(exact.quantize(Decimal(1).scaleb(-digits), context=_EXACT), "f")


def nonzero(value: float, digits: int) -> str:
    """:func:`fixed`, but a nonzero value too small to show reads "< 0.001", never "0.000"."""
    text = fixed(value, digits)
    if value == 0 or float(text) != 0:
        return text
    return f"{'−' if value < 0 else ''}< {Decimal(1).scaleb(-digits):f}"


def percent(share: float, digits: int) -> str:
    """A share of 1 as a percentage with ``digits`` decimals: 0.125 is 12.5% or 13%, and a
    nonzero share too small to show is "< 0.1%" or "< 1%"."""
    return f"{nonzero(share * 100, digits)}%"


def significant(value: float, digits: int) -> str:
    """``value`` to ``digits`` significant digits, without an exponent."""
    rounded = Context(prec=digits, rounding=ROUND_HALF_UP).create_decimal(Decimal(value + 0.0))
    return format(rounded, "f")
