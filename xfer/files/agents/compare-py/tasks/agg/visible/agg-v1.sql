-- Aggregates with and without GROUP BY.
CREATE TABLE sales (id INT PRIMARY KEY, region TEXT, product TEXT, qty INT, price REAL);
INSERT INTO sales VALUES (1, 'north', 'pen', 10, 1.5), (2, 'south', 'pen', 4, 1.5), (3, 'north', 'ink', 3, 4.0), (4, 'east', 'pad', NULL, 2.25), (5, 'south', 'ink', 7, NULL), (6, 'north', 'pad', 1, 2.0);
SELECT COUNT(*), COUNT(qty), SUM(qty), AVG(qty), MIN(price), MAX(price) FROM sales;
SELECT region, COUNT(*) AS orders, SUM(qty) AS units, AVG(price) AS avg_price FROM sales GROUP BY region;
SELECT product, MIN(qty) AS low, MAX(qty) AS high, MIN(region) AS first_region FROM sales GROUP BY product ORDER BY product;
SELECT region, SUM(qty) AS units FROM sales WHERE price > 1.5 GROUP BY region ORDER BY units DESC;
SELECT COUNT(*) AS n, SUM(qty) AS total, AVG(price) AS avg FROM sales WHERE qty > 100;
SELECT count(*), sum(qty) FROM sales WHERE region = 'north';
SELECT AVG(id) AS mid FROM sales WHERE id <= 2;
