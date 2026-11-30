# Unit tests for fixed_width.py: splitting and joining fixed-width lines.
from fixed_width import join_fields, split_fields


class TestSplitFields:

    # Splits a line into trimmed fields using the given widths.
    def test_splits_three_fields(self):
        line = "Hades".ljust(15) + " " + "fulluser".ljust(15) + " " + "010.00"
        assert split_fields(line, [15, 15, 6]) == ["Hades", "fulluser", "010.00"]

    # A line shorter than its widths gives empty strings for the missing fields.
    def test_short_line_gives_empty_fields(self):
        assert split_fields("ab", [5, 5]) == ["ab", ""]

    # An empty line gives an empty field for every width.
    def test_empty_line_gives_empty_fields(self):
        assert split_fields("", [3, 3]) == ["", ""]


class TestJoinFields:

    # Left-justifies each text to its width and separates the fields with one space.
    def test_joins_with_padding(self):
        assert join_fields(["a", "bb"], [3, 4]) == "a   bb  "

    # The joined length is the sum of the widths plus one space between fields.
    def test_length_is_widths_plus_separators(self):
        assert len(join_fields(["x", "y", "z"], [5, 2, 4])) == 5 + 1 + 2 + 1 + 4

    # Splitting a joined line returns the original texts.
    def test_round_trip_with_split(self):
        widths = [15, 2, 9]
        line = join_fields(["admin", "AA", "001000.00"], widths)
        assert split_fields(line, widths) == ["admin", "AA", "001000.00"]
