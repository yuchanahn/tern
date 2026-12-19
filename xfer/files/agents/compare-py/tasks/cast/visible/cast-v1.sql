-- CAST between INT, REAL and TEXT on an imported price list.
CREATE TABLE imports (id INT PRIMARY KEY, raw_qty TEXT, raw_price TEXT, weight REAL);
INSERT INTO imports VALUES (1, ' 12 ', '4.50', 2.75), (2, '-3', '.5', 10.0), (3, '+7', '10', -1.2), (4, NULL, NULL, NULL);
SELECT id, CAST(raw_qty AS INT) AS qty, CAST(raw_price AS REAL) AS price FROM imports ORDER BY id;
SELECT id, CAST(raw_qty AS INT) * CAST(raw_price AS REAL) AS total FROM imports WHERE raw_qty IS NOT NULL ORDER BY id;
SELECT id, CAST(weight AS INT) AS whole, CAST(weight AS TEXT) AS label FROM imports ORDER BY id;
SELECT CAST(-2.7 AS INT), CAST(2.7 AS integer), CAST(TRUE AS INT), CAST(FALSE AS REAL);
SELECT CAST(5 AS TEXT) || ' units' AS msg, CAST(2.0 AS TEXT) AS two, CAST(FALSE AS TEXT) AS f;
SELECT CAST(NULL AS INT) AS n1, CAST(NULL AS TEXT) AS n2;
SELECT CAST('4.5' AS INT);
SELECT CAST('abc' AS REAL);
