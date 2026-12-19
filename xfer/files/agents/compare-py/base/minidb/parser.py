"""Recursive descent parser producing statement nodes."""

from minidb.errors import SqlSyntaxError
from minidb.lexer import tokenize, TK_EOF, TK_IDENT, TK_INT, TK_REAL, TK_STRING, TK_KEYWORD, TK_OP
from minidb.nodes import Literal, ColumnRef, UnaryOp, BinaryOp, IsNull, Like, InList, Between
from minidb.nodes import CaseExpr, FunctionCall, ColumnDef, CreateTable, DropTable, Insert
from minidb.nodes import SelectItem, OrderItem, Select, Assignment, Update, Delete

COMPARISON_OPERATORS = {"=", "!=", "<>", "<", "<=", ">", ">="}
COLUMN_TYPES = {"INT": "INT", "INTEGER": "INT", "REAL": "REAL", "TEXT": "TEXT"}


class Parser:
    def __init__(self, source):
        self.source = source
        self.tokens = tokenize(source)
        self.index = 0

    # -- token helpers -------------------------------------------------

    def current(self):
        return self.tokens[self.index]

    def advance(self):
        token = self.tokens[self.index]
        if token.kind != TK_EOF:
            self.index += 1
        return token

    def error(self):
        token = self.current()
        if token.kind == TK_EOF:
            return SqlSyntaxError("syntax error at end of input")
        text = self.source[token.start:token.end]
        return SqlSyntaxError("syntax error near '" + text + "'")

    def accept_keyword(self, word):
        if self.current().is_keyword(word):
            self.advance()
            return True
        return False

    def expect_keyword(self, word):
        if not self.accept_keyword(word):
            raise self.error()

    def accept_op(self, symbol):
        if self.current().is_op(symbol):
            self.advance()
            return True
        return False

    def expect_op(self, symbol):
        if not self.accept_op(symbol):
            raise self.error()

    def expect_identifier(self):
        token = self.current()
        if token.kind != TK_IDENT:
            raise self.error()
        self.advance()
        return token.value

    # -- statements ----------------------------------------------------

    def parse_statement(self):
        token = self.current()
        if token.is_keyword("SELECT"):
            statement = self.parse_select()
        elif token.is_keyword("INSERT"):
            statement = self.parse_insert()
        elif token.is_keyword("UPDATE"):
            statement = self.parse_update()
        elif token.is_keyword("DELETE"):
            statement = self.parse_delete()
        elif token.is_keyword("CREATE"):
            statement = self.parse_create()
        elif token.is_keyword("DROP"):
            statement = self.parse_drop()
        else:
            raise self.error()
        if self.current().kind != TK_EOF:
            raise self.error()
        return statement

    def parse_create(self):
        self.expect_keyword("CREATE")
        self.expect_keyword("TABLE")
        table = self.expect_identifier()
        self.expect_op("(")
        columns = [self.parse_column_def()]
        while self.accept_op(","):
            columns.append(self.parse_column_def())
        self.expect_op(")")
        return CreateTable(table, columns)

    def parse_column_def(self):
        name = self.expect_identifier()
        token = self.current()
        if token.kind != TK_IDENT:
            raise self.error()
        type_name = token.value.upper()
        if type_name not in COLUMN_TYPES:
            raise SqlSyntaxError("unknown column type: " + type_name)
        self.advance()
        not_null = False
        primary_key = False
        while True:
            if self.accept_keyword("NOT"):
                self.expect_keyword("NULL")
                not_null = True
            elif self.accept_keyword("PRIMARY"):
                self.expect_keyword("KEY")
                primary_key = True
            else:
                break
        return ColumnDef(name, COLUMN_TYPES[type_name], not_null, primary_key)

    def parse_drop(self):
        self.expect_keyword("DROP")
        self.expect_keyword("TABLE")
        if_exists = False
        if self.accept_keyword("IF"):
            self.expect_keyword("EXISTS")
            if_exists = True
        return DropTable(self.expect_identifier(), if_exists)

    def parse_insert(self):
        self.expect_keyword("INSERT")
        self.expect_keyword("INTO")
        table = self.expect_identifier()
        columns = None
        if self.accept_op("("):
            columns = [self.expect_identifier()]
            while self.accept_op(","):
                columns.append(self.expect_identifier())
            self.expect_op(")")
        self.expect_keyword("VALUES")
        rows = [self.parse_value_row()]
        while self.accept_op(","):
            rows.append(self.parse_value_row())
        return Insert(table, columns, rows)

    def parse_value_row(self):
        self.expect_op("(")
        values = self.parse_expression_list()
        self.expect_op(")")
        return values

    def parse_select(self):
        self.expect_keyword("SELECT")
        distinct = self.accept_keyword("DISTINCT")
        items = [self.parse_select_item()]
        while self.accept_op(","):
            items.append(self.parse_select_item())
        table = None
        if self.accept_keyword("FROM"):
            table = self.expect_identifier()
        where = self.parse_optional_where()
        order_by = []
        if self.accept_keyword("ORDER"):
            self.expect_keyword("BY")
            order_by.append(self.parse_order_item())
            while self.accept_op(","):
                order_by.append(self.parse_order_item())
        limit = None
        offset = None
        if self.accept_keyword("LIMIT"):
            limit = self.parse_count()
            if self.accept_keyword("OFFSET"):
                offset = self.parse_count()
        return Select(items, table, where, order_by, limit, offset, distinct)

    def parse_select_item(self):
        if self.accept_op("*"):
            return SelectItem(None, None, "*")
        start = self.current().start
        expr = self.parse_expression()
        end = self.tokens[self.index - 1].end
        alias = None
        if self.accept_keyword("AS"):
            alias = self.expect_identifier()
        elif self.current().kind == TK_IDENT:
            alias = self.expect_identifier()
        if isinstance(expr, ColumnRef):
            text = expr.name
        else:
            text = self.source[start:end]
        return SelectItem(expr, alias, text)

    def parse_order_item(self):
        expr = self.parse_expression()
        descending = False
        if self.accept_keyword("DESC"):
            descending = True
        else:
            self.accept_keyword("ASC")
        return OrderItem(expr, descending)

    def parse_count(self):
        token = self.current()
        if token.kind != TK_INT:
            raise self.error()
        self.advance()
        return token.value

    def parse_update(self):
        self.expect_keyword("UPDATE")
        table = self.expect_identifier()
        self.expect_keyword("SET")
        assignments = [self.parse_assignment()]
        while self.accept_op(","):
            assignments.append(self.parse_assignment())
        return Update(table, assignments, self.parse_optional_where())

    def parse_assignment(self):
        column = self.expect_identifier()
        self.expect_op("=")
        return Assignment(column, self.parse_expression())

    def parse_delete(self):
        self.expect_keyword("DELETE")
        self.expect_keyword("FROM")
        table = self.expect_identifier()
        return Delete(table, self.parse_optional_where())

    def parse_optional_where(self):
        if self.accept_keyword("WHERE"):
            return self.parse_expression()
        return None

    # -- expressions ---------------------------------------------------

    def parse_expression_list(self):
        items = [self.parse_expression()]
        while self.accept_op(","):
            items.append(self.parse_expression())
        return items

    def parse_expression(self):
        return self.parse_or()

    def parse_or(self):
        left = self.parse_and()
        while self.accept_keyword("OR"):
            left = BinaryOp("OR", left, self.parse_and())
        return left

    def parse_and(self):
        left = self.parse_not()
        while self.accept_keyword("AND"):
            left = BinaryOp("AND", left, self.parse_not())
        return left

    def parse_not(self):
        if self.accept_keyword("NOT"):
            return UnaryOp("NOT", self.parse_not())
        return self.parse_predicate()

    def parse_predicate(self):
        left = self.parse_additive()
        token = self.current()
        if token.kind == TK_OP and token.value in COMPARISON_OPERATORS:
            self.advance()
            op = token.value
            if op == "<>":
                op = "!="
            return BinaryOp(op, left, self.parse_additive())
        if self.accept_keyword("IS"):
            negated = self.accept_keyword("NOT")
            self.expect_keyword("NULL")
            return IsNull(left, negated)
        negated = False
        if token.is_keyword("NOT"):
            following = self.tokens[self.index + 1]
            if following.is_keyword("LIKE") or following.is_keyword("IN") or following.is_keyword("BETWEEN"):
                self.advance()
                negated = True
        if self.accept_keyword("LIKE"):
            return Like(left, self.parse_additive(), negated)
        if self.accept_keyword("IN"):
            self.expect_op("(")
            items = self.parse_expression_list()
            self.expect_op(")")
            return InList(left, items, negated)
        if self.accept_keyword("BETWEEN"):
            low = self.parse_additive()
            self.expect_keyword("AND")
            high = self.parse_additive()
            return Between(left, low, high, negated)
        return left

    def parse_additive(self):
        left = self.parse_multiplicative()
        while True:
            token = self.current()
            if token.is_op("+") or token.is_op("-") or token.is_op("||"):
                self.advance()
                left = BinaryOp(token.value, left, self.parse_multiplicative())
            else:
                return left

    def parse_multiplicative(self):
        left = self.parse_unary()
        while True:
            token = self.current()
            if token.is_op("*") or token.is_op("/") or token.is_op("%"):
                self.advance()
                left = BinaryOp(token.value, left, self.parse_unary())
            else:
                return left

    def parse_unary(self):
        if self.accept_op("-"):
            operand = self.parse_unary()
            if isinstance(operand, Literal) and is_plain_number(operand.value):
                return Literal(-operand.value)
            return UnaryOp("-", operand)
        if self.accept_op("+"):
            return self.parse_unary()
        return self.parse_primary()

    def parse_primary(self):
        token = self.current()
        if token.kind in (TK_INT, TK_REAL, TK_STRING):
            self.advance()
            return Literal(token.value)
        if token.kind == TK_KEYWORD:
            return self.parse_keyword_primary(token)
        if token.kind == TK_IDENT:
            self.advance()
            if self.accept_op("("):
                return self.parse_function_call(token.value)
            return ColumnRef(token.value)
        if self.accept_op("("):
            expr = self.parse_expression()
            self.expect_op(")")
            return expr
        raise self.error()

    def parse_keyword_primary(self, token):
        if self.accept_keyword("NULL"):
            return Literal(None)
        if self.accept_keyword("TRUE"):
            return Literal(True)
        if self.accept_keyword("FALSE"):
            return Literal(False)
        if token.is_keyword("CASE"):
            return self.parse_case()
        raise self.error()

    def parse_function_call(self, name):
        args = []
        if not self.accept_op(")"):
            args = self.parse_expression_list()
            self.expect_op(")")
        return FunctionCall(name.upper(), args)

    def parse_case(self):
        self.expect_keyword("CASE")
        subject = None
        if not self.current().is_keyword("WHEN"):
            subject = self.parse_expression()
        whens = []
        while self.accept_keyword("WHEN"):
            condition = self.parse_expression()
            self.expect_keyword("THEN")
            whens.append((condition, self.parse_expression()))
        if len(whens) == 0:
            raise self.error()
        default = None
        if self.accept_keyword("ELSE"):
            default = self.parse_expression()
        self.expect_keyword("END")
        return CaseExpr(subject, whens, default)


def is_plain_number(value):
    if isinstance(value, bool):
        return False
    return isinstance(value, int) or isinstance(value, float)


def parse_sql(source):
    return Parser(source).parse_statement()
