"""Script driver: splits the input into statements and runs each one."""

import sys

from minidb.errors import SqlError
from minidb.parser import parse_sql
from minidb.executor import Executor


def split_statements(script):
    """Split a script on semicolons that are outside strings and comments."""
    statements = []
    current = []
    in_string = False
    in_comment = False
    i = 0
    while i < len(script):
        ch = script[i]
        if in_comment:
            if ch == "\n":
                in_comment = False
            current.append(ch)
        elif in_string:
            if ch == "'":
                in_string = False
            current.append(ch)
        elif ch == "'":
            in_string = True
            current.append(ch)
        elif ch == "-" and script[i + 1:i + 2] == "-":
            in_comment = True
            current.append(ch)
        elif ch == ";":
            statements.append("".join(current))
            current = []
        else:
            current.append(ch)
        i += 1
    statements.append("".join(current))
    return [text for text in statements if has_content(text)]


def has_content(text):
    """True when the text holds something other than blanks and comments."""
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped != "" and not stripped.startswith("--"):
            return True
    return False


def run_statement(executor, text):
    try:
        statement = parse_sql(text)
        return executor.execute(statement).lines()
    except SqlError as error:
        return ["ERROR: " + error.message]


def run_script(script):
    executor = Executor()
    output = []
    for text in split_statements(script):
        for line in run_statement(executor, text):
            output.append(line)
    return output


def main():
    script = sys.stdin.read()
    for line in run_script(script):
        print(line)
