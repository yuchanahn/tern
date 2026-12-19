-- SELECT without FROM evaluates expressions once.
SELECT 1 AS one, 'two' AS two, 3.0 AS three, NULL AS nothing, TRUE AS yes, FALSE AS no;
SELECT 2 + 3 * 4;
SELECT UPPER('mixed') || LOWER('CASE') AS s, LENGTH('héllo') AS n;
SELECT 1 AS x WHERE 1 = 2;
SELECT 1 AS x WHERE 1 = 1;
SELECT 'a' AS letter ORDER BY letter LIMIT 1;
SELECT *;
SELECT x;
SELECT 1 WHERE NULL;
SELECT DISTINCT 5 AS five;
