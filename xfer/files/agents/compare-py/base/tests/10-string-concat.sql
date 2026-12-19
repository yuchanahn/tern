-- The || operator concatenates values, formatting numbers as text.
CREATE TABLE people (id INT PRIMARY KEY, first TEXT, last TEXT, height REAL, active INT);
INSERT INTO people VALUES (1, 'Grace', 'Hopper', 1.68, 1), (2, 'Alan', 'Turing', 1.75, 0);
INSERT INTO people VALUES (3, 'Ada', NULL, NULL, NULL);
SELECT first || ' ' || last AS full_name FROM people ORDER BY id;
SELECT 'id-' || id AS tag, 'h=' || height AS h FROM people ORDER BY id;
SELECT 'x' || 2.50 || 'y' AS mix, 1 || 2 AS digits, '' || '' AS empty;
SELECT 'it''s ' || 'fine' AS quoted;
SELECT 'flag: ' || (id > 1) AS flag FROM people ORDER BY id;
SELECT first || NULL AS gone FROM people WHERE id = 1;
SELECT UPPER(first || last) AS shout FROM people WHERE last IS NOT NULL ORDER BY shout;
