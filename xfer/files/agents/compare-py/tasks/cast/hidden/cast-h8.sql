-- INSTR and REPEAT.
CREATE TABLE skills (name TEXT PRIMARY KEY, level INT, tags TEXT);
INSERT INTO skills VALUES ('sql', 3, 'db,query,db'), ('python', 5, 'lang'), ('tern', 0, NULL), ('go', -1, '');
SELECT name, INSTR(tags, 'db') AS first_db, INSTR(tags, ',') AS comma, REPEAT('*', level) AS stars FROM skills ORDER BY name;
SELECT INSTR('banana', 'an') AS a, INSTR('banana', 'nab') AS b, INSTR('Banana', 'b') AS c, INSTR('abc', 'abc') AS d;
SELECT INSTR('abc', '') AS e1, INSTR('', '') AS e2, INSTR('', 'a') AS e3, INSTR(NULL, 'a') AS n1, INSTR('a', NULL) AS n2;
SELECT '[' || REPEAT('ab', 2) || ']' AS r, REPEAT('', 5) AS blank, REPEAT('-', 0) AS zero, REPEAT('x', -5) AS neg, REPEAT(NULL, 2) AS n1, REPEAT('a', NULL) AS n2;
SELECT name FROM skills WHERE INSTR(tags, 'lang') = 1;
SELECT LENGTH(REPEAT('abc', 4)) AS len, instr('xyz', 'z') AS lower_call, repeat('=', 3) AS lower_repeat;
SELECT INSTR(5, 'a');
SELECT INSTR('a', 1.0);
SELECT REPEAT('a', '3');
SELECT REPEAT('a', TRUE);
SELECT REPEAT(5, 2);
SELECT REPEAT('a');
SELECT INSTR('a', 'b', 'c');
