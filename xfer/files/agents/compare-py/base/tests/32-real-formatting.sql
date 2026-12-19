-- REAL values print with up to six decimals, trailing zeros removed.
CREATE TABLE nums (id INT PRIMARY KEY, v REAL);
INSERT INTO nums VALUES (1, 2), (2, 0.5), (3, 1.0 / 3), (4, 2.0 / 3), (5, 123456.789), (6, -0.0000001);
INSERT INTO nums VALUES (7, 0.1 + 0.2), (8, 1e10), (9, -42.42), (10, 0.000001), (11, 0.0000005), (12, 100.10);
SELECT id, v FROM nums ORDER BY id;
SELECT id, v * 3 AS tripled FROM nums WHERE id <= 4 ORDER BY id;
SELECT 10 / 4 AS int_div, 10 / 4.0 AS real_div, 1.0 AS one_point_oh, -1.5 AS neg;
SELECT 'v=' || v AS text_form FROM nums WHERE id IN (1, 3, 6) ORDER BY id;
SELECT DISTINCT v * 0 AS zeros FROM nums;
SELECT 1e-7 * -1 AS tiny_negative, 2.5e2 AS sci;
