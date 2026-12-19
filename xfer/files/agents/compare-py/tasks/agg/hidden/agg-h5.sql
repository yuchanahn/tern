-- Without GROUP BY: one group of all rows that pass WHERE.
CREATE TABLE readings (id INT PRIMARY KEY, sensor TEXT, value REAL);
CREATE TABLE empty_log (id INT PRIMARY KEY, value INT);
INSERT INTO readings VALUES (1, 's1', 20.5), (2, 's2', 21.0), (3, 's1', NULL), (4, 's3', 19.25);
SELECT COUNT(*) AS n, COUNT(value) AS nv, MIN(value) AS lo, MAX(value) AS hi, AVG(value) AS mean FROM readings;
SELECT COUNT(*) AS n, SUM(value) AS total, MIN(sensor) AS s FROM readings WHERE value > 100;
SELECT COUNT(*) AS n, MAX(value) AS m, SUM(value) AS s FROM empty_log;
SELECT 'all' AS label, COUNT(*) AS n FROM readings;
SELECT 'grouped' AS tag FROM readings HAVING 1 = 1;
SELECT 'none' AS tag FROM readings HAVING 1 = 0;
SELECT COUNT(*) AS n FROM readings HAVING COUNT(*) > 10;
SELECT MAX(value) - MIN(value) AS spread FROM readings HAVING MAX(value) > 20;
SELECT COUNT(*) FROM readings LIMIT 1 OFFSET 1;
SELECT sensor, MAX(value) FROM readings;
SELECT *, COUNT(*) FROM readings;
SELECT id FROM readings HAVING TRUE;
SELECT COUNT(*) FROM readings ORDER BY sensor;
