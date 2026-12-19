"""Exception types raised by the SQL engine.

Every error that should be reported to the user derives from SqlError and
carries a human readable message.
"""


class SqlError(Exception):
    def __init__(self, message):
        super().__init__(message)
        self.message = message


class SqlSyntaxError(SqlError):
    pass


class CatalogError(SqlError):
    pass


class ConstraintError(SqlError):
    pass


class SqlTypeError(SqlError):
    pass


class EvaluationError(SqlError):
    pass
