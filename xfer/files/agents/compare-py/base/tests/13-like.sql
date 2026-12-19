-- LIKE patterns with % and _ wildcards (case-sensitive).
CREATE TABLE files (path TEXT PRIMARY KEY, size INT);
INSERT INTO files VALUES ('src/main.py', 1200), ('src/util.py', 300), ('README.md', 800);
INSERT INTO files VALUES ('docs/guide.md', 4500), ('src/test_main.py', 950), ('a_b.txt', 10), ('axb.txt', 11);
SELECT path FROM files WHERE path LIKE 'src/%' ORDER BY path;
SELECT path FROM files WHERE path LIKE '%.md' ORDER BY path;
SELECT path FROM files WHERE path NOT LIKE '%.py' ORDER BY path;
SELECT path FROM files WHERE path LIKE 'a_b.txt' ORDER BY path;
SELECT path FROM files WHERE path LIKE '%main%' ORDER BY path;
SELECT path FROM files WHERE path LIKE 'readme%';
SELECT 'abc' LIKE 'abc' AS exact, 'abc' LIKE 'a%c' AS mid, 'abc' LIKE '_b_' AS one, 'abc' LIKE '____' AS four;
SELECT '' LIKE '%' AS empty_any, '' LIKE '_' AS empty_one, '100%' LIKE '100%' AS percent;
SELECT NULL LIKE 'a%' AS n1, 'abc' LIKE NULL AS n2;
SELECT size FROM files WHERE size LIKE '1%';
SELECT path FROM files WHERE path LIKE '%' || 'util' || '%';
