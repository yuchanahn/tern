-- MIN and MAX on numbers and on text; mixing text and numbers fails.
CREATE TABLE parts (id INT PRIMARY KEY, kind TEXT, name TEXT, weight REAL, stock INT);
INSERT INTO parts VALUES (1, 'bolt', 'M8', 2.5, 40), (2, 'bolt', 'm6', 1.75, 0), (3, 'nut', 'Hex', NULL, 12), (4, 'nut', 'wing', 0.5, NULL), (5, 'gear', NULL, NULL, NULL), (6, 'bolt', 'M10', 4.0, 7);
SELECT kind, MIN(name) AS first_name, MAX(name) AS last_name, MIN(weight) AS light, MAX(stock) AS most FROM parts GROUP BY kind;
SELECT MIN(stock) AS lo, MAX(stock) AS hi, MIN(weight) AS wlo, MAX(weight) AS whi FROM parts;
SELECT MIN(CASE WHEN id = 1 THEN 3 ELSE 2.5 END) AS min_real, MAX(CASE WHEN id = 1 THEN 3 ELSE 2.5 END) AS max_int FROM parts WHERE id <= 2;
SELECT MAX(stock * 1.5) AS scaled, MIN(LENGTH(name)) AS shortest FROM parts;
SELECT MAX(name) AS m FROM parts WHERE kind = 'gear';
SELECT MIN(kind || '-' || name) AS label FROM parts WHERE name IS NOT NULL;
SELECT MIN(CASE WHEN id = 1 THEN stock ELSE name END) FROM parts WHERE id <= 2;
SELECT MAX(CASE WHEN id = 1 THEN weight ELSE name END) FROM parts WHERE id <= 2;
SELECT MAX(CASE WHEN id = 3 THEN name ELSE stock END) FROM parts WHERE id = 3 OR id = 6;
SELECT MIN(name, kind) FROM parts;
SELECT MAX() FROM parts;
