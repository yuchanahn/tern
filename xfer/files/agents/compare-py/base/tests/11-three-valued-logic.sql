-- AND, OR and NOT with UNKNOWN (NULL) operands.
CREATE TABLE truth (id INT PRIMARY KEY, a INT, b INT);
INSERT INTO truth VALUES (1, 1, 1), (2, 1, 0), (3, 1, NULL), (4, 0, NULL), (5, NULL, NULL);
SELECT id, a = 1 AND b = 1 AS both_one, a = 1 OR b = 1 AS either_one, NOT (b = 1) AS not_b FROM truth ORDER BY id;
SELECT id FROM truth WHERE b = 1 OR b != 1 ORDER BY id;
SELECT id FROM truth WHERE NOT (a = 1 AND b = 0) ORDER BY id;
SELECT TRUE AND NULL AS tn, FALSE AND NULL AS fn, TRUE OR NULL AS t_or_n, FALSE OR NULL AS f_or_n;
SELECT NOT NULL AS not_null, NOT TRUE AS not_true, NOT FALSE AS not_false;
SELECT NULL = NULL AS eq, NULL != 1 AS ne, NULL < 1 AS lt;
SELECT 1 AND TRUE;
SELECT NOT 'yes';
SELECT id FROM truth WHERE a OR b;
SELECT TRUE = FALSE AS tf, TRUE > FALSE AS gt, TRUE = 1;
