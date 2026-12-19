"""AST node classes for expressions and statements."""


class Expr:
    def children(self):
        return []


class Literal(Expr):
    def __init__(self, value):
        self.value = value


class ColumnRef(Expr):
    def __init__(self, name):
        self.name = name


class UnaryOp(Expr):
    def __init__(self, op, operand):
        self.op = op
        self.operand = operand

    def children(self):
        return [self.operand]


class BinaryOp(Expr):
    def __init__(self, op, left, right):
        self.op = op
        self.left = left
        self.right = right

    def children(self):
        return [self.left, self.right]


class IsNull(Expr):
    def __init__(self, operand, negated):
        self.operand = operand
        self.negated = negated

    def children(self):
        return [self.operand]


class Like(Expr):
    def __init__(self, operand, pattern, negated):
        self.operand = operand
        self.pattern = pattern
        self.negated = negated

    def children(self):
        return [self.operand, self.pattern]


class InList(Expr):
    def __init__(self, operand, items, negated):
        self.operand = operand
        self.items = items
        self.negated = negated

    def children(self):
        return [self.operand] + self.items


class Between(Expr):
    def __init__(self, operand, low, high, negated):
        self.operand = operand
        self.low = low
        self.high = high
        self.negated = negated

    def children(self):
        return [self.operand, self.low, self.high]


class CaseExpr(Expr):
    """CASE expression; `subject` is None for the searched form."""

    def __init__(self, subject, whens, default):
        self.subject = subject
        self.whens = whens
        self.default = default

    def children(self):
        result = []
        if self.subject is not None:
            result.append(self.subject)
        for condition, value in self.whens:
            result.append(condition)
            result.append(value)
        if self.default is not None:
            result.append(self.default)
        return result


class FunctionCall(Expr):
    def __init__(self, name, args):
        self.name = name
        self.args = args

    def children(self):
        return self.args


class ColumnDef:
    def __init__(self, name, type_name, not_null, primary_key):
        self.name = name
        self.type_name = type_name
        self.not_null = not_null
        self.primary_key = primary_key


class CreateTable:
    def __init__(self, table, columns):
        self.table = table
        self.columns = columns


class DropTable:
    def __init__(self, table, if_exists):
        self.table = table
        self.if_exists = if_exists


class Insert:
    def __init__(self, table, columns, rows):
        self.table = table
        self.columns = columns
        self.rows = rows


class SelectItem:
    """One entry of a select list; `expr` is None for `*`."""

    def __init__(self, expr, alias, text):
        self.expr = expr
        self.alias = alias
        self.text = text


class OrderItem:
    def __init__(self, expr, descending):
        self.expr = expr
        self.descending = descending


class Select:
    def __init__(self, items, table, where, order_by, limit, offset, distinct):
        self.items = items
        self.table = table
        self.where = where
        self.order_by = order_by
        self.limit = limit
        self.offset = offset
        self.distinct = distinct


class Assignment:
    def __init__(self, column, expr):
        self.column = column
        self.expr = expr


class Update:
    def __init__(self, table, assignments, where):
        self.table = table
        self.assignments = assignments
        self.where = where


class Delete:
    def __init__(self, table, where):
        self.table = table
        self.where = where
