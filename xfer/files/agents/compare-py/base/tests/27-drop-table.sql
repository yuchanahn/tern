-- DROP TABLE removes a table and its data.
CREATE TABLE temp_a (x INT);
CREATE TABLE temp_b (y TEXT);
INSERT INTO temp_a VALUES (1), (2);
CREATE TABLE temp_a (z REAL);
DROP TABLE temp_a;
SELECT * FROM temp_a;
DROP TABLE temp_a;
DROP TABLE IF EXISTS temp_a;
DROP TABLE IF EXISTS temp_b;
INSERT INTO temp_b VALUES ('gone');
CREATE TABLE temp_a (z REAL);
INSERT INTO temp_a VALUES (1);
SELECT * FROM temp_a;
DROP TABLE;
DROP temp_a;
