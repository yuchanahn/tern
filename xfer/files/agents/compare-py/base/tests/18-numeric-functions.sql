-- ABS and ROUND (half away from zero).
CREATE TABLE readings (id INT PRIMARY KEY, delta INT, value REAL);
INSERT INTO readings VALUES (1, -5, -2.5), (2, 3, 2.345), (3, 0, 0.5), (4, NULL, -0.04), (5, -12, 1234.5678);
SELECT id, ABS(delta) AS ad, ABS(value) AS av FROM readings ORDER BY id;
SELECT id, ROUND(value) AS r0, ROUND(value, 1) AS r1, ROUND(value, 2) AS r2 FROM readings ORDER BY id;
SELECT ROUND(7) AS int_round, ROUND(7, 2) AS int_round2, ROUND(-1.5) AS neg_half, ROUND(2.5) AS pos_half;
SELECT ROUND(NULL) AS n1, ROUND(1.25, NULL) AS n2, ABS(NULL) AS n3;
SELECT ROUND(1.5, -1);
SELECT ROUND(1.5, 1.0);
SELECT ABS('x');
SELECT ROUND('2.5');
SELECT ROUND(1, 2, 3);
SELECT id FROM readings WHERE ABS(value) < 1 ORDER BY ABS(value);
SELECT ABS(-7) * 2 + ROUND(0.4) AS combo;
