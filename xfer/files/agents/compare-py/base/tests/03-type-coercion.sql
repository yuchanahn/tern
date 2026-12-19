-- Values are coerced to the column type where that is lossless.
CREATE TABLE measurements (id INT PRIMARY KEY, reading REAL, count INT, label TEXT);
INSERT INTO measurements VALUES (1, 5, 3.0, 'int into real');
INSERT INTO measurements VALUES (2, 2.25, 7, 'plain');
SELECT * FROM measurements ORDER BY id;
INSERT INTO measurements VALUES (3, 1.0, 2.5, 'fraction into int');
INSERT INTO measurements VALUES (4, 1.0, 'ten', 'text into int');
INSERT INTO measurements VALUES (5, 'high', 1, 'text into real');
INSERT INTO measurements VALUES (6, 1.0, 1, 42);
INSERT INTO measurements VALUES (7, TRUE, 1, 'bool into real');
INSERT INTO measurements VALUES (8, 1.5 * 2, 10 / 4, 'computed');
SELECT id, reading, count, label FROM measurements ORDER BY id;
UPDATE measurements SET count = reading WHERE id = 8;
UPDATE measurements SET count = 0.5 WHERE id = 8;
SELECT id, count FROM measurements WHERE id = 8;
