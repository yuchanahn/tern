"""Rendering of values and result tables as text."""

from minidb.values import type_name, is_number, TYPE_NULL, TYPE_BOOLEAN, TYPE_REAL

REAL_DECIMALS = 6


def format_real(value):
    """Format a REAL with up to six decimals, trimming trailing zeros.

    At least one digit is kept after the decimal point, so 2.0 stays 2.0.
    """
    text = "%.6f" % value
    whole, fraction = text.split(".")
    fraction = fraction.rstrip("0")
    if fraction == "":
        fraction = "0"
    if whole == "-0" and fraction == "0":
        whole = "0"
    return whole + "." + fraction


def format_value(value):
    kind = type_name(value)
    if kind == TYPE_NULL:
        return "NULL"
    if kind == TYPE_BOOLEAN:
        if value:
            return "TRUE"
        return "FALSE"
    if kind == TYPE_REAL:
        return format_real(value)
    return str(value)


def is_numeric_column(rows, index):
    """A column is right-aligned when all of its non-NULL values are numbers."""
    seen_value = False
    for row in rows:
        value = row[index]
        if value is None:
            continue
        if not is_number(value):
            return False
        seen_value = True
    return seen_value


def pad_cell(text, width, right_align):
    if right_align:
        return text.rjust(width)
    return text.ljust(width)


def render_line(cells, widths, alignments):
    padded = []
    for i in range(len(cells)):
        padded.append(pad_cell(cells[i], widths[i], alignments[i]))
    return " | ".join(padded).rstrip()


def render_table(headers, rows):
    """Return the lines of an ASCII table for a query result."""
    texts = [[format_value(value) for value in row] for row in rows]
    widths = [len(header) for header in headers]
    for row in texts:
        for i in range(len(row)):
            widths[i] = max(widths[i], len(row[i]))
    alignments = [is_numeric_column(rows, i) for i in range(len(headers))]
    lines = [render_line(headers, widths, alignments)]
    lines.append("-+-".join(["-" * width for width in widths]))
    for row in texts:
        lines.append(render_line(row, widths, alignments))
    lines.append(row_count_text(len(rows)))
    return lines


def row_count_text(count):
    if count == 1:
        return "(1 row)"
    return "(" + str(count) + " rows)"
