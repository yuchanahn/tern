-- CAST to INT: every source type, sign and space handling, errors.
CREATE TABLE raw (id INT PRIMARY KEY, txt TEXT, num REAL);
INSERT INTO raw VALUES (1, '42', 3.99), (2, '  -17  ', -3.99), (3, '+8', 0.5), (4, '007', -0.5), (5, NULL, NULL);
SELECT id, CAST(txt AS INT) AS from_text, CAST(num AS INT) AS from_real FROM raw ORDER BY id;
SELECT CAST(15 AS INT) AS same, CAST(TRUE AS INT) AS t, CAST(FALSE AS INTEGER) AS f, CAST(1 < 2 AS int) AS cmp;
SELECT CAST(100.0 AS INT) + 1 AS bumped, CAST(-9.99 AS INT) AS neg, CAST(7 / 2.0 AS INT) AS half;
SELECT TYPEOF(CAST('5' AS INT)) AS t1, TYPEOF(CAST(5.5 AS INT)) AS t2;
SELECT CAST('4.5' AS INT);
SELECT CAST(' 4.5 ' AS INT);
SELECT CAST('12abc' AS INT);
SELECT CAST('1e3' AS INT);
SELECT CAST('- 7' AS INT);
SELECT CAST('1 2' AS INT);
SELECT CAST('ten' AS INT);
SELECT id FROM raw WHERE CAST(txt AS INT) > 10 ORDER BY id;
