-- CAST to REAL: numbers, booleans, text forms and errors.
CREATE TABLE readings (id INT PRIMARY KEY, value TEXT);
INSERT INTO readings VALUES (1, '1.'), (2, '.5'), (3, '-2.25'), (4, ' +0.125 '), (5, '  3  '), (6, NULL), (7, '-.75');
SELECT id, CAST(value AS REAL) AS v, TYPEOF(CAST(value AS REAL)) AS t FROM readings ORDER BY id;
SELECT CAST(3 AS REAL) AS i, CAST(-4 AS real) AS neg, CAST(2.5 AS REAL) AS r, CAST(TRUE AS REAL) AS t, CAST(FALSE AS REAL) AS f;
SELECT CAST(7 AS REAL) / 2 AS half, 7 / 2 AS int_div;
SELECT CAST('.' AS REAL);
SELECT CAST('' AS REAL);
SELECT CAST('1.2.3' AS REAL);
SELECT CAST('1e3' AS REAL);
SELECT CAST('+' AS REAL);
SELECT CAST(' 2,5 ' AS REAL);
SELECT CAST('abc' AS REAL);
SELECT id FROM readings WHERE CAST(value AS REAL) < 0 ORDER BY id;
