"""Evaluation of expression trees against a single row."""

from minidb.errors import CatalogError, SqlTypeError
from minidb.nodes import Literal, ColumnRef, UnaryOp, BinaryOp, IsNull, Like, InList, Between
from minidb.nodes import CaseExpr, FunctionCall
from minidb.values import apply_comparison, apply_arithmetic, logical_and, logical_or
from minidb.values import logical_not, negate, like_matches, check_boolean, type_name, TYPE_TEXT
from minidb.functions import lookup_function
from minidb.formatter import format_value

ARITHMETIC_OPERATORS = {"+", "-", "*", "/", "%"}


class RowScope:
    """Maps column names to positions in a row."""

    def __init__(self, column_names):
        self.positions = {}
        for i in range(len(column_names)):
            self.positions[column_names[i]] = i

    def position(self, name):
        if name not in self.positions:
            raise CatalogError("no such column: " + name)
        return self.positions[name]


def validate_expression(expr, scope):
    """Check column names and function calls before any row is evaluated."""
    if isinstance(expr, ColumnRef):
        scope.position(expr.name)
    elif isinstance(expr, FunctionCall):
        lookup_function(expr.name).check_arity(len(expr.args))
    for child in expr.children():
        validate_expression(child, scope)


class Evaluator:
    def __init__(self, scope):
        self.scope = scope

    def evaluate(self, expr, row):
        if isinstance(expr, Literal):
            return expr.value
        if isinstance(expr, ColumnRef):
            return row[self.scope.position(expr.name)]
        if isinstance(expr, BinaryOp):
            return self.eval_binary(expr, row)
        if isinstance(expr, UnaryOp):
            return self.eval_unary(expr, row)
        if isinstance(expr, IsNull):
            is_null = self.evaluate(expr.operand, row) is None
            return is_null != expr.negated
        if isinstance(expr, Like):
            return self.eval_like(expr, row)
        if isinstance(expr, InList):
            return self.eval_in(expr, row)
        if isinstance(expr, Between):
            return self.eval_between(expr, row)
        if isinstance(expr, CaseExpr):
            return self.eval_case(expr, row)
        if isinstance(expr, FunctionCall):
            args = [self.evaluate(arg, row) for arg in expr.args]
            return lookup_function(expr.name).call(args)
        raise SqlTypeError("unsupported expression")

    def eval_unary(self, expr, row):
        value = self.evaluate(expr.operand, row)
        if expr.op == "NOT":
            return logical_not(value)
        return negate(value)

    def eval_binary(self, expr, row):
        op = expr.op
        left = self.evaluate(expr.left, row)
        right = self.evaluate(expr.right, row)
        if op == "AND":
            return logical_and(left, right)
        if op == "OR":
            return logical_or(left, right)
        if op == "||":
            return concatenate(left, right)
        if op in ARITHMETIC_OPERATORS:
            return apply_arithmetic(op, left, right)
        return apply_comparison(op, left, right)

    def eval_like(self, expr, row):
        value = self.evaluate(expr.operand, row)
        pattern = self.evaluate(expr.pattern, row)
        if value is None or pattern is None:
            return None
        if type_name(value) != TYPE_TEXT or type_name(pattern) != TYPE_TEXT:
            raise SqlTypeError("LIKE expects TEXT, got " + type_name(value)
                               + " and " + type_name(pattern))
        return like_matches(value, pattern) != expr.negated

    def eval_in(self, expr, row):
        value = self.evaluate(expr.operand, row)
        if value is None:
            return None
        saw_null = False
        found = False
        for item in expr.items:
            result = apply_comparison("=", value, self.evaluate(item, row))
            if result is None:
                saw_null = True
            elif result:
                found = True
                break
        if found:
            return not expr.negated
        if saw_null:
            return None
        return expr.negated

    def eval_between(self, expr, row):
        value = self.evaluate(expr.operand, row)
        low = apply_comparison(">=", value, self.evaluate(expr.low, row))
        high = apply_comparison("<=", value, self.evaluate(expr.high, row))
        result = logical_and(low, high)
        if expr.negated:
            return logical_not(result)
        return result

    def eval_case(self, expr, row):
        subject = None
        if expr.subject is not None:
            subject = self.evaluate(expr.subject, row)
        for condition, value in expr.whens:
            if expr.subject is None:
                matched = check_boolean(self.evaluate(condition, row), "CASE WHEN")
            else:
                matched = apply_comparison("=", subject, self.evaluate(condition, row))
            if matched is True:
                return self.evaluate(value, row)
        if expr.default is None:
            return None
        return self.evaluate(expr.default, row)

    def is_true(self, expr, row, context):
        """Evaluate a condition; only TRUE counts as a match."""
        value = self.evaluate(expr, row)
        check_boolean(value, context)
        return value is True


def concatenate(left, right):
    if left is None or right is None:
        return None
    return format_value(left) + format_value(right)
