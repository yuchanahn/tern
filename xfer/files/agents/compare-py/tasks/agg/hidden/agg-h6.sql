-- HAVING filters groups and must be BOOLEAN or NULL.
CREATE TABLE orders (id INT PRIMARY KEY, customer TEXT, amount REAL, items INT);
INSERT INTO orders VALUES (1, 'kim', 30.0, 2), (2, 'lee', 12.5, 1), (3, 'kim', 45.0, 3), (4, 'max', NULL, NULL), (5, 'lee', 7.5, 1), (6, 'kim', 5.0, 1);
SELECT customer, SUM(amount) AS spent FROM orders GROUP BY customer HAVING SUM(amount) > 15;
SELECT customer, COUNT(*) AS n FROM orders GROUP BY customer HAVING AVG(items) < 2 ORDER BY customer;
SELECT customer FROM orders GROUP BY customer HAVING MAX(amount) > 1000 OR MAX(amount) IS NULL;
SELECT customer, MAX(items) AS most FROM orders GROUP BY customer HAVING MIN(amount) > 6;
SELECT customer FROM orders WHERE items > 1 GROUP BY customer HAVING COUNT(*) = 2;
SELECT customer, COUNT(*) AS n FROM orders GROUP BY customer HAVING NULL;
SELECT customer FROM orders GROUP BY customer HAVING COUNT(*);
SELECT customer FROM orders GROUP BY customer HAVING MIN(customer);
SELECT customer FROM orders GROUP BY customer HAVING amount > 10;
SELECT customer FROM orders GROUP BY customer HAVING SUM(amount) > items;
