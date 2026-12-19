"""Registry of scalar SQL functions."""

from minidb.errors import SqlError, SqlTypeError
from minidb.values import type_name, is_number, TYPE_INT, TYPE_TEXT


class ScalarFunction:
    def __init__(self, name, min_args, max_args, implementation):
        self.name = name
        self.min_args = min_args
        self.max_args = max_args
        self.implementation = implementation

    def check_arity(self, count):
        if self.min_args <= count <= self.max_args:
            return
        if self.min_args == self.max_args:
            expected = str(self.min_args)
        elif self.max_args >= 1000:
            expected = "at least " + str(self.min_args)
        else:
            expected = str(self.min_args) + " to " + str(self.max_args)
        noun = "arguments"
        if expected == "1" or expected == "at least 1":
            noun = "argument"
        raise SqlError("function " + self.name + " expects " + expected
                       + " " + noun + ", got " + str(count))

    def call(self, args):
        self.check_arity(len(args))
        return self.implementation(args)


def require_type(function_name, value, expected):
    if type_name(value) != expected:
        raise SqlTypeError("function " + function_name + " expects " + expected
                           + ", got " + type_name(value))


def require_number(function_name, value):
    if not is_number(value):
        raise SqlTypeError("function " + function_name + " expects a number, got "
                           + type_name(value))


def sql_upper(args):
    if args[0] is None:
        return None
    require_type("UPPER", args[0], TYPE_TEXT)
    return args[0].upper()


def sql_lower(args):
    if args[0] is None:
        return None
    require_type("LOWER", args[0], TYPE_TEXT)
    return args[0].lower()


def sql_length(args):
    if args[0] is None:
        return None
    require_type("LENGTH", args[0], TYPE_TEXT)
    return len(args[0])


def sql_abs(args):
    if args[0] is None:
        return None
    require_number("ABS", args[0])
    return abs(args[0])


def round_half_away(value, digits):
    scale = 10 ** digits
    magnitude = int(abs(value) * scale + 0.5) / scale
    if value < 0:
        return -magnitude
    return magnitude


def sql_round(args):
    value = args[0]
    digits = 0
    if len(args) == 2:
        if args[1] is None:
            return None
        require_type("ROUND", args[1], TYPE_INT)
        digits = args[1]
    if value is None:
        return None
    require_number("ROUND", value)
    if type_name(value) == TYPE_INT:
        return value
    if digits < 0:
        raise SqlError("function ROUND expects a non-negative number of digits")
    return round_half_away(value, digits)


def sql_coalesce(args):
    for value in args:
        if value is not None:
            return value
    return None


def sql_substr(args):
    text = args[0]
    if text is None or args[1] is None:
        return None
    require_type("SUBSTR", text, TYPE_TEXT)
    require_type("SUBSTR", args[1], TYPE_INT)
    begin = args[1] - 1
    if len(args) == 2:
        return text[max(begin, 0):]
    if args[2] is None:
        return None
    require_type("SUBSTR", args[2], TYPE_INT)
    if args[2] < 0:
        raise SqlError("function SUBSTR expects a non-negative length")
    end = begin + args[2]
    if end <= 0:
        return ""
    return text[max(begin, 0):end]


FUNCTION_REGISTRY = {}


def register_function(name, min_args, max_args, implementation):
    FUNCTION_REGISTRY[name] = ScalarFunction(name, min_args, max_args, implementation)


register_function("UPPER", 1, 1, sql_upper)
register_function("LOWER", 1, 1, sql_lower)
register_function("LENGTH", 1, 1, sql_length)
register_function("ABS", 1, 1, sql_abs)
register_function("ROUND", 1, 2, sql_round)
register_function("COALESCE", 1, 1000, sql_coalesce)
register_function("SUBSTR", 2, 3, sql_substr)


def lookup_function(name):
    if name not in FUNCTION_REGISTRY:
        raise SqlError("no such function: " + name)
    return FUNCTION_REGISTRY[name]
