# fixed_width.py
#
# Helpers for the fixed-width text shared by the master files and the daily
# transaction lines. A line is a list of fields, each padded to a known width
# and separated from the next by one space. Nothing here knows what a field
# means; callers choose the widths.

SEPARATOR = " "  # one space between neighbouring fields


# Splits one line into its fields, with the padding spaces removed.
# widths lists the width of each field in order.
def split_fields(line, widths):
    fields = []
    position = 0
    for width in widths:
        fields.append(line[position:position + width].strip())
        position += width + len(SEPARATOR)
    return fields


# Joins field texts into one line. Each text is left-justified to its width,
# and the fields are separated by one space.
def join_fields(texts, widths):
    padded = [text.ljust(width) for text, width in zip(texts, widths)]
    return SEPARATOR.join(padded)
