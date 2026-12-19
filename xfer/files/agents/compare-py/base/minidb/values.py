"""SQL values: type names, comparison, arithmetic and three-valued logic.

Values are represented with plain Python objects: None is NULL, bool is
BOOLEAN, int is INT, float is REAL and str is TEXT.
"""

from minidb.errors import SqlTypeError, EvaluationError

TYPE_NULL = "NULL"
TYPE_BOOLEAN = "BOOLEAN"
TYPE_INT = "INT"
TYPE_REAL = "REAL"
TYPE_TEXT = "TEXT"


def type_name(value):
    if value is None:
        return TYPE_NULL
    if isinstance(value, bool):
        return TYPE_BOOLEAN
    if isinstance(value, int):
        return TYPE_INT
    if isinstance(value, float):
        return TYPE_REAL
    return TYPE_TEXT


def is_number(value):
    kind = type_name(value)
    return kind == TYPE_INT or kind == TYPE_REAL


def coerce_to_column(value, column_type, column_name):
    """Convert a value for storage in a column of the given type."""
    if value is None:
        return None
    kind = type_name(value)
    if kind == column_type:
        return value
    if column_type == TYPE_REAL and kind == TYPE_INT:
        return float(value)
    if column_type == TYPE_INT and kind == TYPE_REAL:
        if value == int(value):
            return int(value)
        raise SqlTypeError("cannot store non-integral REAL in INT column: " + column_name)
    raise SqlTypeError("cannot store " + kind + " in " + column_type + " column: " + column_name)


def compare_values(left, right):
    """Return -1, 0 or 1 for two non-NULL values of compatible types."""
    left_kind = type_name(left)
    right_kind = type_name(right)
    comparable = left_kind == right_kind or (is_number(left) and is_number(right))
    if not comparable:
        raise SqlTypeError("cannot compare " + left_kind + " with " + right_kind)
    if left < right:
        return -1
    if left > right:
        return 1
    return 0


def compare_for_sort(left, right):
    """Like compare_values, but NULL sorts before everything else."""
    if left is None and right is None:
        return 0
    if left is None:
        return -1
    if right is None:
        return 1
    return compare_values(left, right)


def apply_comparison(op, left, right):
    if left is None or right is None:
        return None
    order = compare_values(left, right)
    if op == "=":
        return order == 0
    if op == "!=":
        return order != 0
    if op == "<":
        return order < 0
    if op == "<=":
        return order <= 0
    if op == ">":
        return order > 0
    return order >= 0


def check_boolean(value, context):
    if value is not None and not isinstance(value, bool):
        raise SqlTypeError(context + " expects BOOLEAN, got " + type_name(value))
    return value


def logical_and(left, right):
    check_boolean(left, "AND")
    check_boolean(right, "AND")
    if left is False or right is False:
        return False
    if left is None or right is None:
        return None
    return True


def logical_or(left, right):
    check_boolean(left, "OR")
    check_boolean(right, "OR")
    if left is True or right is True:
        return True
    if left is None or right is None:
        return None
    return False


def logical_not(value):
    check_boolean(value, "NOT")
    if value is None:
        return None
    return not value


def check_numeric_operands(op, left, right):
    if not is_number(left) or not is_number(right):
        raise SqlTypeError("operator " + op + " expects numbers, got "
                           + type_name(left) + " and " + type_name(right))


def truncating_divide(left, right):
    quotient = abs(left) // abs(right)
    if (left < 0) != (right < 0):
        quotient = -quotient
    return quotient


def apply_arithmetic(op, left, right):
    if left is None or right is None:
        return None
    check_numeric_operands(op, left, right)
    both_int = type_name(left) == TYPE_INT and type_name(right) == TYPE_INT
    if op == "+":
        return left + right
    if op == "-":
        return left - right
    if op == "*":
        return left * right
    if right == 0:
        raise EvaluationError("division by zero")
    if op == "/":
        if both_int:
            return truncating_divide(left, right)
        return left / right
    if both_int:
        return left - right * truncating_divide(left, right)
    left = float(left)
    right = float(right)
    return left - right * int(left / right)


def negate(value):
    if value is None:
        return None
    if not is_number(value):
        raise SqlTypeError("cannot negate " + type_name(value))
    return -value


def like_matches(text, pattern):
    """Match text against a LIKE pattern where % and _ are wildcards."""
    rows = len(text) + 1
    previous = [False] * rows
    previous[0] = True
    for symbol in pattern:
        current = [False] * rows
        if symbol == "%":
            current[0] = previous[0]
            for i in range(1, rows):
                current[i] = current[i - 1] or previous[i]
        else:
            for i in range(1, rows):
                if previous[i - 1] and (symbol == "_" or symbol == text[i - 1]):
                    current[i] = True
        previous = current
    return previous[rows - 1]


def distinct_key(value):
    """A string key under which equal values collide."""
    kind = type_name(value)
    if kind == TYPE_NULL:
        return "N"
    if kind == TYPE_BOOLEAN:
        if value:
            return "B1"
        return "B0"
    if kind == TYPE_INT:
        return "I" + str(value)
    if kind == TYPE_REAL:
        if value == int(value):
            return "I" + str(int(value))
        return "R" + repr(value)
    return "T" + value


def row_key(values):
    return "\x1f".join([distinct_key(value) for value in values])
