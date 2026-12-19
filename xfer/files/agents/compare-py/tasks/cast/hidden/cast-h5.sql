-- TYPEOF for every kind of value.
CREATE TABLE things (id INT PRIMARY KEY, name TEXT, price REAL, qty INT);
INSERT INTO things VALUES (1, 'pen', 1.25, 10), (2, NULL, NULL, NULL), (3, 'cup', 4.0, 0);
SELECT id, TYPEOF(name) AS n, TYPEOF(price) AS p, TYPEOF(qty) AS q FROM things ORDER BY id;
SELECT TYPEOF(1) AS a, TYPEOF(1.5) AS b, TYPEOF('x') AS c, TYPEOF(TRUE) AS d, TYPEOF(NULL) AS e;
SELECT TYPEOF(qty * price) AS mixed, TYPEOF(qty / 2) AS int_div, TYPEOF(name || 's') AS cat, TYPEOF(qty IS NULL) AS isnull FROM things WHERE id = 1;
SELECT TYPEOF(TYPEOF(1)) AS t, typeof(qty) AS lower_name FROM things WHERE id = 3;
SELECT id FROM things WHERE TYPEOF(name) = 'NULL';
SELECT TYPEOF(CASE WHEN qty > 5 THEN 'many' ELSE qty END) AS t FROM things ORDER BY id;
SELECT TYPEOF(NULL = 1) AS t1, TYPEOF(COALESCE(price, 0)) AS t2 FROM things WHERE id = 2;
SELECT TYPEOF();
SELECT TYPEOF(1, 2);
