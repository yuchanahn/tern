-- Division and modulo by zero are errors, but NULL short-circuits.
CREATE TABLE ratios (id INT PRIMARY KEY, num INT, den INT);
INSERT INTO ratios VALUES (1, 10, 2), (2, 5, 0), (3, 7, NULL);
SELECT id, num / den AS r FROM ratios WHERE id = 1;
SELECT id, num / den AS r FROM ratios;
SELECT id, num % den FROM ratios WHERE den = 0;
SELECT id, num / den AS r FROM ratios WHERE den IS NULL;
SELECT 1.5 / 0;
SELECT 1 / 0.0;
SELECT 5 % 0;
SELECT NULL / 0 AS n;
UPDATE ratios SET num = num / den;
SELECT * FROM ratios ORDER BY id;
DELETE FROM ratios WHERE num / den > 1;
SELECT COUNT FROM ratios;
