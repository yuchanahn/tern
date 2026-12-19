from minidb.errors import SqlSyntaxError

KEYWORDS = {
    "SELECT", "DISTINCT", "FROM", "WHERE", "ORDER", "BY", "ASC", "DESC",
    "LIMIT", "OFFSET", "AS", "INSERT", "INTO", "VALUES", "UPDATE", "SET",
    "DELETE", "CREATE", "TABLE", "DROP", "IF", "EXISTS", "NOT", "NULL",
    "PRIMARY", "KEY", "AND", "OR", "IS", "LIKE", "IN", "BETWEEN", "CASE",
    "WHEN", "THEN", "ELSE", "END", "TRUE", "FALSE",
}

TWO_CHAR_OPERATORS = {"<=", ">=", "<>", "!=", "||"}
ONE_CHAR_OPERATORS = set("(),*+-/%=<>")

TK_KEYWORD = "keyword"
TK_IDENT = "ident"
TK_INT = "int"
TK_REAL = "real"
TK_STRING = "string"
TK_OP = "op"
TK_EOF = "eof"


class Token:
    def __init__(self, kind, value, start, end):
        self.kind = kind
        self.value = value
        self.start = start
        self.end = end

    def is_keyword(self, word):
        return self.kind == TK_KEYWORD and self.value == word

    def is_op(self, symbol):
        return self.kind == TK_OP and self.value == symbol


class Lexer:
    """Turns the text of a single statement into a list of tokens."""

    def __init__(self, source):
        self.source = source
        self.pos = 0
        self.tokens = []

    def tokenize(self):
        while True:
            self.skip_whitespace_and_comments()
            if self.pos >= len(self.source):
                break
            self.read_token()
        end = len(self.source)
        self.tokens.append(Token(TK_EOF, "", end, end))
        return self.tokens

    def peek_char(self, offset=0):
        index = self.pos + offset
        if index < len(self.source):
            return self.source[index]
        return ""

    def skip_whitespace_and_comments(self):
        while self.pos < len(self.source):
            ch = self.source[self.pos]
            if ch.isspace():
                self.pos += 1
            elif ch == "-" and self.peek_char(1) == "-":
                while self.pos < len(self.source) and self.source[self.pos] != "\n":
                    self.pos += 1
            else:
                break

    def read_token(self):
        ch = self.source[self.pos]
        if ch.isalpha() or ch == "_":
            self.read_word()
        elif ch.isdigit() or (ch == "." and self.peek_char(1).isdigit()):
            self.read_number()
        elif ch == "'":
            self.read_string()
        else:
            self.read_operator()

    def read_word(self):
        start = self.pos
        while self.pos < len(self.source):
            ch = self.source[self.pos]
            if ch.isalnum() or ch == "_":
                self.pos += 1
            else:
                break
        word = self.source[start:self.pos]
        upper = word.upper()
        if upper in KEYWORDS:
            self.tokens.append(Token(TK_KEYWORD, upper, start, self.pos))
        else:
            self.tokens.append(Token(TK_IDENT, word.lower(), start, self.pos))

    def read_digits(self):
        while self.pos < len(self.source) and self.source[self.pos].isdigit():
            self.pos += 1

    def read_number(self):
        start = self.pos
        is_real = False
        self.read_digits()
        if self.peek_char() == ".":
            is_real = True
            self.pos += 1
            self.read_digits()
        if self.peek_char() in ("e", "E"):
            mark = self.pos
            self.pos += 1
            if self.peek_char() in ("+", "-"):
                self.pos += 1
            if self.peek_char().isdigit():
                is_real = True
                self.read_digits()
            else:
                self.pos = mark
        text = self.source[start:self.pos]
        if self.peek_char().isalpha() or self.peek_char() == "_":
            while self.peek_char().isalnum() or self.peek_char() == "_":
                self.pos += 1
            raise SqlSyntaxError("malformed number: " + self.source[start:self.pos])
        if is_real:
            self.tokens.append(Token(TK_REAL, float(text), start, self.pos))
        else:
            self.tokens.append(Token(TK_INT, int(text), start, self.pos))

    def read_string(self):
        start = self.pos
        self.pos += 1
        parts = []
        while True:
            if self.pos >= len(self.source):
                raise SqlSyntaxError("unterminated string literal")
            ch = self.source[self.pos]
            if ch == "'":
                if self.peek_char(1) == "'":
                    parts.append("'")
                    self.pos += 2
                    continue
                self.pos += 1
                break
            parts.append(ch)
            self.pos += 1
        self.tokens.append(Token(TK_STRING, "".join(parts), start, self.pos))

    def read_operator(self):
        start = self.pos
        pair = self.source[self.pos:self.pos + 2]
        if pair in TWO_CHAR_OPERATORS:
            self.pos += 2
            self.tokens.append(Token(TK_OP, pair, start, self.pos))
            return
        ch = self.source[self.pos]
        if ch in ONE_CHAR_OPERATORS:
            self.pos += 1
            self.tokens.append(Token(TK_OP, ch, start, self.pos))
            return
        raise SqlSyntaxError("unexpected character: '" + ch + "'")


def tokenize(source):
    return Lexer(source).tokenize()
