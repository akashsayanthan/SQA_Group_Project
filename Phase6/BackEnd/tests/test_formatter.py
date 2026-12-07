# Unit tests for formatter.py: converting money between file text and cents.
import pytest

from error_log import FatalInputError
from formatter import Formatter


class TestParseMoney:

    # Converts a zero-filled credit field to cents.
    def test_whole_dollars(self):
        assert Formatter.parse_money("001000.00") == 100000

    # Converts a field that holds only cents.
    def test_cents_only(self):
        assert Formatter.parse_money("000000.05") == 5

    # Converts a price field.
    def test_price(self):
        assert Formatter.parse_money("015.50") == 1550


class TestFormatMoney:

    # Writes cents as zero-filled text sized to a 9-character credit field.
    def test_credit_width(self):
        assert Formatter.format_money(100000, 9) == "001000.00"

    # Writes cents as text sized to a 6-character price field.
    def test_price_width(self):
        assert Formatter.format_money(1550, 6) == "015.50"

    # Writes zero as all zeros.
    def test_zero(self):
        assert Formatter.format_money(0, 9) == "000000.00"

    # Pads the dollar part with zeros when there are no whole dollars.
    def test_cents_only_is_padded(self):
        assert Formatter.format_money(5, 6) == "000.05"

    # An amount too large for the field must be refused, because it would push every later field on the line out of place.
    def test_amount_too_large_for_field_is_refused(self):
        with pytest.raises(FatalInputError):
            Formatter.format_money(100000000, 9)
