-- CAST to TEXT uses the printed form of each value.
CREATE TABLE measures (id INT PRIMARY KEY, amount REAL, count INT, label TEXT);
INSERT INTO measures VALUES (1, 2.5, 10, 'a'), (2, 2.0, -3, 'b'), (3, 100.25, 0, NULL), (4, NULL, NULL, 'd');
SELECT id, CAST(amount AS TEXT) AS amount_text, CAST(count AS TEXT) AS count_text, CAST(label AS TEXT) AS label_text FROM measures ORDER BY id;
SELECT CAST(1.0 / 3 AS TEXT) AS third, CAST(-1.5 AS TEXT) AS neg, CAST(0.1 + 0.2 AS TEXT) AS sum;
SELECT CAST(TRUE AS TEXT) AS t, CAST(FALSE AS Text) AS f, CAST(2 > 3 AS TEXT) AS cmp;
SELECT LENGTH(CAST(12345 AS TEXT)) AS digits, CAST(42 AS TEXT) || '!' AS shout, TYPEOF(CAST(42 AS TEXT)) AS t;
SELECT CAST(count AS TEXT) AS c FROM measures WHERE count IS NOT NULL ORDER BY CAST(count AS TEXT);
SELECT 'Total: ' || CAST(amount * 2 AS TEXT) AS line FROM measures WHERE id = 2;
SELECT CAST(CAST('  12 ' AS INT) AS TEXT) AS roundtrip, CAST(CAST(2.5 AS TEXT) AS REAL) AS back;
