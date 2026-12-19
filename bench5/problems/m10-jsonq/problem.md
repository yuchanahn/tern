# m10-jsonq

Read all of standard input; write to standard output.

Query a JSON document. Input: a JSON document (it may span several lines; object keys are unique within an object), then a line `---`, then one query per line.

A query is `$` followed by zero or more steps. Each step takes the current list of nodes (at first just the document) and gives a new list, keeping order:
- `.NAME` (NAME: letters, digits and `_`, not starting with a digit) or `["KEY"]` (any key as a JSON string literal; escapes `\"` and `\\` may appear): the value under that key, for each node that is an object with that key.
- `[N]` (N an integer, maybe negative): element N of each node that is an array; negative N counts from the end (`[-1]` is the last); out of range gives nothing.
- `.*` or `[*]`: all children of each node: an object's values in order, an array's elements.
- `..NAME`: for each node, visit it: if it is an object with key NAME, output that value; then visit each of its children in order (object values, array elements). This searches the node and everything below it.
- `[?KEY OP VALUE]`: all children of each node (as for `[*]`) that are objects having KEY (written as for `.NAME`) whose value compares true with VALUE. OP is one of `== != < <= > >=` with optional spaces around it; VALUE is a JSON number, string, `true`, `false` or `null`. `==` and `!=` compare as JSON values: numbers by value (`1` equals `1.0`), and a number never equals `true` or `false`; arrays and objects never equal VALUE. `< <= > >=` are true only when both sides are numbers or both are strings (strings compare by character codes), otherwise false.

Other nodes are skipped silently (for example `.a` on an array). For each query print the result list as JSON on one line, written like Python's `json.dumps(result, ensure_ascii=False)` (`, ` between items and `: ` after keys; strings with `\"`, `\\`, `\n` and the like escaped but other characters as they are). Numbers in the documents are integers or have a fractional part like `2.5`, without exponents. If the query does not follow this syntax, print `error`.

Example input:
```
{"store": {"book": [
  {"title": "Dune", "price": 9.5, "tags": ["sf"], "year": 1965},
  {"title": "Emma", "price": 4, "year": 1815, "used": true},
  {"title": "Ulysses", "price": 12.25, "isbn": null}
 ], "bike": {"color": "red", "price": 100}},
 "price": 1, "odd key": {"a\"b": [1, 2, 3]}}
---
$.store.book[0].title
$..price
$.store.book[?price < 10].title
$.store.book[-1]
$["odd key"]["a\"b"][*]
$.store.*.color
$.store.book[?used == 1]
$.store.book[?isbn == null].year
$.store.book[5]
$.store.[0]
```
Example output:
```
["Dune"]
[1, 9.5, 4, 12.25, 100]
["Dune", "Emma"]
[{"title": "Ulysses", "price": 12.25, "isbn": null}]
[1, 2, 3]
["red"]
[]
[]
[]
error
```
