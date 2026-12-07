# formatter.py
# Converts money between zero-filled file text (e.g. "001000.00") and whole cents.

from error_log import FatalInputError


# Converts money text to and from cents.
class Formatter:

    # Returns the cents value of a money field, e.g. "001000.00" gives 100000.
    @staticmethod
    def parse_money(text):
        dollars_text, cents_text = text.split(".")
        return int(dollars_text) * 100 + int(cents_text)

    # Returns cents as zero-filled money text in the given width, e.g. 100000 in width 9 gives "001000.00".
    @staticmethod
    def format_money(cents, width):
        dollar_digits = width - len(".00")
        # Refuse an amount too big for the field: it would push every later field on the line out of place.
        if cents >= 10 ** dollar_digits * 100:
            raise FatalInputError(f"amount of {cents} cents does not fit a {width}-character money field")
        return f"{cents // 100:0{dollar_digits}d}.{cents % 100:02d}"
