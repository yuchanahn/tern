"""Tables, columns and the catalog that holds them."""

from minidb.errors import CatalogError, ConstraintError
from minidb.values import coerce_to_column, distinct_key
from minidb.formatter import format_value


class Column:
    def __init__(self, name, type_name, not_null, primary_key):
        self.name = name
        self.type_name = type_name
        self.not_null = not_null or primary_key
        self.primary_key = primary_key


class Table:
    def __init__(self, name, columns):
        self.name = name
        self.columns = columns
        self.rows = []
        self.key_position = -1
        for i in range(len(columns)):
            if columns[i].primary_key:
                self.key_position = i

    def column_names(self):
        return [column.name for column in self.columns]

    def column_position(self, name):
        for i in range(len(self.columns)):
            if self.columns[i].name == name:
                return i
        raise CatalogError("no such column: " + name)

    def normalize_row(self, values):
        """Coerce values to the column types and check NOT NULL."""
        result = []
        for i in range(len(self.columns)):
            column = self.columns[i]
            value = coerce_to_column(values[i], column.type_name, column.name)
            if value is None and column.not_null:
                raise ConstraintError("NOT NULL constraint failed: " + self.name + "." + column.name)
            result.append(value)
        return result

    def check_unique_keys(self, rows):
        if self.key_position < 0:
            return
        seen = set()
        for row in rows:
            value = row[self.key_position]
            key = distinct_key(value)
            if key in seen:
                raise ConstraintError("duplicate primary key in " + self.name + ": "
                                      + format_value(value))
            seen.add(key)

    def insert_rows(self, rows):
        """Insert all rows or none of them."""
        prepared = [self.normalize_row(row) for row in rows]
        self.check_unique_keys(self.rows + prepared)
        for row in prepared:
            self.rows.append(row)
        return len(prepared)

    def update_rows(self, changes):
        """Apply (position, new_values) pairs atomically."""
        new_rows = list(self.rows)
        for position, values in changes:
            new_rows[position] = self.normalize_row(values)
        self.check_unique_keys(new_rows)
        self.rows = new_rows
        return len(changes)

    def delete_rows(self, positions):
        doomed = set(positions)
        self.rows = [self.rows[i] for i in range(len(self.rows)) if i not in doomed]
        return len(doomed)


class Catalog:
    def __init__(self):
        self.tables = {}

    def has_table(self, name):
        return name in self.tables

    def get_table(self, name):
        if name not in self.tables:
            raise CatalogError("no such table: " + name)
        return self.tables[name]

    def create_table(self, name, columns):
        if name in self.tables:
            raise CatalogError("table already exists: " + name)
        check_column_definitions(name, columns)
        self.tables[name] = Table(name, columns)

    def drop_table(self, name):
        self.get_table(name)
        del self.tables[name]


def check_column_definitions(table_name, columns):
    names = set()
    key_count = 0
    for column in columns:
        if column.name in names:
            raise CatalogError("duplicate column name: " + column.name)
        names.add(column.name)
        if column.primary_key:
            key_count += 1
    if key_count > 1:
        raise CatalogError("table " + table_name + " has more than one primary key")
