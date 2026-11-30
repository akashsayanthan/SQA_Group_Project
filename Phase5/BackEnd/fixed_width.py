# fixed_width.py
# Splits and joins fixed-width lines, where neighbouring fields are separated by one space.

SEPARATOR = " "


# Splits a line into trimmed fields, using the given field widths.
def split_fields(line, widths):
    fields = []
    position = 0
    for width in widths:
        fields.append(line[position:position + width].strip())
        position += width + len(SEPARATOR)
    return fields


# Joins field texts into one line, left-justifying each to its width.
def join_fields(texts, widths):
    padded = [text.ljust(width) for text, width in zip(texts, widths)]
    return SEPARATOR.join(padded)
