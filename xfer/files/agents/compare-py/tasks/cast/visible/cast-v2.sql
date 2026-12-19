-- TYPEOF and the new text functions.
CREATE TABLE contacts (id INT PRIMARY KEY, name TEXT, email TEXT, score REAL);
INSERT INTO contacts VALUES (1, '  Ada Lovelace ', 'ada@example.com', 9.5), (2, 'Grace Hopper', 'grace@navy.mil', NULL), (3, NULL, 'anon@example.com', 3.0);
SELECT id, TYPEOF(name) AS t_name, TYPEOF(score) AS t_score, TYPEOF(id) AS t_id, TYPEOF(id > 1) AS t_cmp FROM contacts ORDER BY id;
SELECT id, '[' || TRIM(name) || ']' AS both, '[' || LTRIM(name) || ']' AS lft, '[' || RTRIM(name) || ']' AS rgt FROM contacts ORDER BY id;
SELECT id, INSTR(email, '@') AS at, SUBSTR(email, INSTR(email, '@') + 1) AS domain FROM contacts ORDER BY id;
SELECT id, REPLACE(email, 'example.com', 'example.org') AS moved FROM contacts ORDER BY id;
SELECT REPEAT('ab', 3) AS r3, REPEAT('x', 0) AS r0, REPEAT('-', -2) AS rneg, INSTR('banana', 'na') AS i1, INSTR('banana', 'x') AS i0;
SELECT name FROM contacts WHERE INSTR(LOWER(name), 'grace') > 0;
SELECT TRIM(42);
SELECT REPEAT('x', 2.5);
SELECT INSTR('abc');
