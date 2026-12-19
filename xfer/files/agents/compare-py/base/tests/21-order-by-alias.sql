-- ORDER BY may name an output alias or use any expression.
CREATE TABLE sales (id INT PRIMARY KEY, region TEXT, units INT, price REAL);
INSERT INTO sales VALUES (1, 'east', 10, 2.5), (2, 'west', 4, 10.0), (3, 'east', 7, 3.0), (4, 'south', 20, 1.0), (5, 'west', 1, 99.0);
SELECT id, units * price AS revenue FROM sales ORDER BY revenue DESC;
SELECT id, region AS r FROM sales ORDER BY r, id DESC;
SELECT id FROM sales ORDER BY units * price;
SELECT id, units FROM sales ORDER BY -units;
SELECT id, LENGTH(region) AS len FROM sales ORDER BY len DESC, region, id;
SELECT region AS units, units AS n FROM sales ORDER BY units;
SELECT id FROM sales ORDER BY price % 2, id;
SELECT id, UPPER(region) FROM sales ORDER BY UPPER(region) DESC, id;
SELECT id AS ident FROM sales ORDER BY ident + 1;
