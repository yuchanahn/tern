-- REPLACE replaces every non-overlapping occurrence from the left.
CREATE TABLE paths (id INT PRIMARY KEY, path TEXT);
INSERT INTO paths VALUES (1, '/usr/local/bin'), (2, 'C:\tmp\a.txt'), (3, NULL), (4, 'aaaa');
SELECT id, REPLACE(path, '/', '\') AS win FROM paths ORDER BY id;
SELECT REPLACE('aaaa', 'aa', 'b') AS even, REPLACE('aaa', 'aa', 'b') AS odd, REPLACE('abab', 'ab', 'abab') AS grow;
SELECT REPLACE('hello', '', 'x') AS empty_from, REPLACE('a-b-c', '-', '') AS empty_to, REPLACE('Hello', 'h', 'J') AS case_kept;
SELECT REPLACE(NULL, 'a', 'b') AS n1, REPLACE('abc', NULL, 'b') AS n2, REPLACE('abc', 'a', NULL) AS n3;
SELECT REPLACE('abc', 'zz', 'y') AS missing, REPLACE('', 'a', 'b') AS blank;
UPDATE paths SET path = REPLACE(path, 'a', 'A') WHERE id >= 2;
SELECT id, path FROM paths ORDER BY id;
SELECT replace('x.y.z', '.', '::') AS lower_name;
SELECT REPLACE('abc', 1, 'x');
SELECT REPLACE(12, '1', '2');
SELECT REPLACE('abc', 'a', 2.5);
SELECT REPLACE('abc', 'a');
SELECT REPLACE('a', 'b', 'c', 'd');
