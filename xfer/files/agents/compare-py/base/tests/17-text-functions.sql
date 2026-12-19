-- UPPER, LOWER, LENGTH and SUBSTR.
CREATE TABLE words (id INT PRIMARY KEY, word TEXT);
INSERT INTO words VALUES (1, 'Database'), (2, 'sql'), (3, ''), (4, NULL), (5, 'MiXeD CaSe');
SELECT id, UPPER(word) AS up, LOWER(word) AS low, LENGTH(word) AS len FROM words ORDER BY id;
SELECT id, SUBSTR(word, 1, 4) AS head, SUBSTR(word, 3) AS tail FROM words ORDER BY id;
SELECT SUBSTR('abcdef', 0, 3) AS z, SUBSTR('abcdef', -1, 4) AS neg, SUBSTR('abcdef', 5, 10) AS over, SUBSTR('abcdef', 9) AS past;
SELECT SUBSTR('abcdef', 2, 0) AS none, SUBSTR('abc', NULL) AS n1, SUBSTR('abc', 1, NULL) AS n2;
SELECT word FROM words WHERE LENGTH(word) > 3 ORDER BY LENGTH(word) DESC;
SELECT upper(word) FROM words WHERE id = 2;
SELECT UPPER(42);
SELECT LENGTH(3.5);
SELECT SUBSTR('abc', '1');
SELECT SUBSTR('abc', 1, -1);
SELECT LOWER('A', 'B');
SELECT LENGTH();
