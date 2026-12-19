"""Execution of parsed statements against the catalog."""

from minidb.errors import SqlError, CatalogError
from minidb.nodes import CreateTable, DropTable, Insert, Select, Update, Delete, ColumnRef
from minidb.values import compare_for_sort, row_key
from minidb.formatter import render_table
from minidb.evaluator import RowScope, Evaluator, validate_expression
from minidb.storage import Column, Catalog


class StatusResult:
    def __init__(self, text):
        self.text = text

    def lines(self):
        return [self.text]


class RowsResult:
    def __init__(self, headers, rows):
        self.headers = headers
        self.rows = rows

    def lines(self):
        return render_table(self.headers, self.rows)


class SortEntry:
    def __init__(self, output, keys):
        self.output = output
        self.keys = keys


class RowSorter:
    """Stable merge sort of SortEntry objects by their key lists."""

    def __init__(self, descending):
        self.descending = descending

    def compare(self, left, right):
        for i in range(len(self.descending)):
            order = compare_for_sort(left.keys[i], right.keys[i])
            if order != 0:
                if self.descending[i]:
                    return -order
                return order
        return 0

    def sort(self, entries):
        if len(entries) <= 1:
            return entries
        middle = len(entries) // 2
        left = self.sort(entries[:middle])
        right = self.sort(entries[middle:])
        merged = []
        i = 0
        j = 0
        while i < len(left) and j < len(right):
            if self.compare(right[j], left[i]) < 0:
                merged.append(right[j])
                j += 1
            else:
                merged.append(left[i])
                i += 1
        merged.extend(left[i:])
        merged.extend(right[j:])
        return merged


class Executor:
    def __init__(self):
        self.catalog = Catalog()

    def execute(self, statement):
        if isinstance(statement, Select):
            return self.execute_select(statement)
        if isinstance(statement, Insert):
            return self.execute_insert(statement)
        if isinstance(statement, Update):
            return self.execute_update(statement)
        if isinstance(statement, Delete):
            return self.execute_delete(statement)
        if isinstance(statement, CreateTable):
            return self.execute_create(statement)
        if isinstance(statement, DropTable):
            return self.execute_drop(statement)
        raise SqlError("unsupported statement")

    # -- DDL -----------------------------------------------------------

    def execute_create(self, statement):
        columns = []
        for definition in statement.columns:
            columns.append(Column(definition.name, definition.type_name,
                                  definition.not_null, definition.primary_key))
        self.catalog.create_table(statement.table, columns)
        return StatusResult("OK")

    def execute_drop(self, statement):
        if statement.if_exists and not self.catalog.has_table(statement.table):
            return StatusResult("OK")
        self.catalog.drop_table(statement.table)
        return StatusResult("OK")

    # -- DML -----------------------------------------------------------

    def execute_insert(self, statement):
        table = self.catalog.get_table(statement.table)
        positions = self.insert_positions(table, statement.columns)
        evaluator = Evaluator(RowScope([]))
        new_rows = []
        for number, expressions in enumerate(statement.rows, 1):
            if len(expressions) != len(positions):
                raise SqlError("row " + str(number) + " has " + str(len(expressions))
                               + " values but " + str(len(positions)) + " columns were given")
            values = [None] * len(table.columns)
            for i in range(len(expressions)):
                validate_expression(expressions[i], evaluator.scope)
                values[positions[i]] = evaluator.evaluate(expressions[i], [])
            new_rows.append(values)
        count = table.insert_rows(new_rows)
        return StatusResult("OK " + str(count))

    def insert_positions(self, table, names):
        if names is None:
            return list(range(len(table.columns)))
        positions = []
        for name in names:
            position = table.column_position(name)
            if position in positions:
                raise SqlError("column listed twice in INSERT: " + name)
            positions.append(position)
        return positions

    def matching_positions(self, table, where):
        scope = RowScope(table.column_names())
        evaluator = Evaluator(scope)
        if where is None:
            return list(range(len(table.rows)))
        validate_expression(where, scope)
        positions = []
        for i in range(len(table.rows)):
            if evaluator.is_true(where, table.rows[i], "WHERE"):
                positions.append(i)
        return positions

    def execute_update(self, statement):
        table = self.catalog.get_table(statement.table)
        scope = RowScope(table.column_names())
        evaluator = Evaluator(scope)
        targets = []
        for assignment in statement.assignments:
            position = table.column_position(assignment.column)
            if position in targets:
                raise SqlError("column assigned twice in UPDATE: " + assignment.column)
            validate_expression(assignment.expr, scope)
            targets.append(position)
        changes = []
        for position in self.matching_positions(table, statement.where):
            old_row = table.rows[position]
            new_row = list(old_row)
            for i in range(len(targets)):
                new_row[targets[i]] = evaluator.evaluate(statement.assignments[i].expr, old_row)
            changes.append((position, new_row))
        count = table.update_rows(changes)
        return StatusResult("OK " + str(count))

    def execute_delete(self, statement):
        table = self.catalog.get_table(statement.table)
        count = table.delete_rows(self.matching_positions(table, statement.where))
        return StatusResult("OK " + str(count))

    # -- queries -------------------------------------------------------

    def execute_select(self, statement):
        if statement.table is None:
            column_names = []
            source_rows = [[]]
        else:
            table = self.catalog.get_table(statement.table)
            column_names = table.column_names()
            source_rows = table.rows
        scope = RowScope(column_names)
        evaluator = Evaluator(scope)
        headers, expressions, aliases = expand_select_list(statement.items, column_names)
        for expr in expressions:
            validate_expression(expr, scope)
        if statement.where is not None:
            validate_expression(statement.where, scope)
        order_plan = plan_order_by(statement.order_by, aliases, scope)

        entries = []
        for row in source_rows:
            if statement.where is not None and not evaluator.is_true(statement.where, row, "WHERE"):
                continue
            output = [evaluator.evaluate(expr, row) for expr in expressions]
            keys = []
            for alias_position, expr in order_plan:
                if alias_position >= 0:
                    keys.append(output[alias_position])
                else:
                    keys.append(evaluator.evaluate(expr, row))
            entries.append(SortEntry(output, keys))

        if len(order_plan) > 0:
            sorter = RowSorter([item.descending for item in statement.order_by])
            entries = sorter.sort(entries)
        rows = [entry.output for entry in entries]
        if statement.distinct:
            rows = remove_duplicates(rows)
        rows = apply_limit(rows, statement.limit, statement.offset)
        return RowsResult(headers, rows)


def expand_select_list(items, column_names):
    headers = []
    expressions = []
    aliases = []
    for item in items:
        if item.expr is None:
            if len(column_names) == 0:
                raise CatalogError("SELECT * requires a FROM clause")
            for name in column_names:
                headers.append(name)
                expressions.append(ColumnRef(name))
                aliases.append(None)
        else:
            if item.alias is not None:
                headers.append(item.alias)
            else:
                headers.append(item.text)
            expressions.append(item.expr)
            aliases.append(item.alias)
    return headers, expressions, aliases


def plan_order_by(order_by, aliases, scope):
    """Resolve each ORDER BY item to an output alias or a validated expression."""
    plan = []
    for item in order_by:
        position = -1
        if isinstance(item.expr, ColumnRef) and item.expr.name in aliases:
            position = aliases.index(item.expr.name)
        else:
            validate_expression(item.expr, scope)
        plan.append((position, item.expr))
    return plan


def remove_duplicates(rows):
    seen = set()
    unique = []
    for row in rows:
        key = row_key(row)
        if key not in seen:
            seen.add(key)
            unique.append(row)
    return unique


def apply_limit(rows, limit, offset):
    start = 0
    if offset is not None:
        start = offset
    if limit is None:
        return rows[start:]
    return rows[start:start + limit]
