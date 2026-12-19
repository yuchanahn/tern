-- How rows are grouped: by expression values, NULLs together, 1 and 1.0 alike.
CREATE TABLE people (id INT PRIMARY KEY, name TEXT, city TEXT, dept TEXT, age INT);
INSERT INTO people VALUES (1, 'Ann', 'Oslo', 'eng', 34), (2, 'bob', NULL, 'ops', 41), (3, 'Cy', 'Rome', 'Eng', 29), (4, 'Di', 'Oslo', 'eng', 38), (5, 'Ed', NULL, NULL, 52), (6, 'Flo', 'Rome', 'ops', 45);
SELECT city, COUNT(*) AS n FROM people GROUP BY city;
SELECT dept, city, COUNT(*) AS n FROM people GROUP BY dept, city;
SELECT UPPER(dept) AS d, COUNT(*) AS n FROM people GROUP BY Upper(Dept);
SELECT age / 10 AS decade, COUNT(*) AS n, MIN(name) AS someone FROM people GROUP BY age / 10;
SELECT LENGTH(name), COUNT(*) FROM people GROUP BY LENGTH(name) ORDER BY LENGTH(name);
SELECT COUNT(*) AS n FROM people GROUP BY CASE WHEN id <= 3 THEN 1 ELSE 1.0 END;
SELECT age > 40 AS senior, COUNT(*) AS n FROM people GROUP BY age > 40;
SELECT city, COUNT(*) AS n FROM people WHERE age < 50 GROUP BY city;
SELECT city FROM people GROUP BY city;
SELECT name, COUNT(*) FROM people GROUP BY city;
