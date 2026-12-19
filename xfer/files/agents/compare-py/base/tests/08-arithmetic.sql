-- Integer and real arithmetic, precedence and truncating division.
SELECT 1 + 2 * 3 AS a, (1 + 2) * 3 AS b, 10 - 4 - 3 AS c;
SELECT 7 / 2 AS q, -7 / 2 AS nq, 7 / -2 AS qn, -7 / -2 AS nn;
SELECT 7 % 3 AS m, -7 % 3 AS nm, 7 % -3 AS mn, 7.5 % 2 AS rm;
SELECT 7.0 / 2 AS r1, 7 / 2.0 AS r2, 1 / 3.0 AS third, 2.5 * 4 AS r3;
SELECT -(3 + 4) AS neg, - -5 AS dbl, +8 AS pos, 2 - -2 AS minus_neg;
CREATE TABLE line_items (id INT PRIMARY KEY, qty INT, unit_price REAL, discount INT);
INSERT INTO line_items VALUES (1, 3, 9.99, 10), (2, 10, 0.5, 0), (3, 1, 120.0, NULL);
SELECT id, qty * unit_price AS gross, qty * unit_price * (100 - discount) / 100 AS net FROM line_items ORDER BY id;
SELECT id, qty / 4 AS boxes, qty % 4 AS loose FROM line_items ORDER BY id;
SELECT 'a' + 1;
SELECT -'text';
SELECT TRUE * 2;
SELECT 1000000 * 1000000 AS big, 2 * 0.1 + 0.1 AS fp;
