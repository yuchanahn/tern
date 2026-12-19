-- ORDER BY with multiple keys, directions and NULL placement.
CREATE TABLE runners (bib INT PRIMARY KEY, name TEXT, club TEXT, minutes REAL);
INSERT INTO runners VALUES (7, 'Ines', 'North', 41.5), (3, 'Joel', 'South', 39.25), (9, 'Kai', 'North', NULL);
INSERT INTO runners VALUES (1, 'Lena', NULL, 44.0), (5, 'Milo', 'South', 39.25), (2, 'Nora', 'North', 38.0);
SELECT bib, name, minutes FROM runners ORDER BY minutes;
SELECT bib, name, minutes FROM runners ORDER BY minutes DESC;
SELECT club, name FROM runners ORDER BY club ASC, name DESC;
SELECT name FROM runners ORDER BY club DESC, minutes, bib;
SELECT name, minutes FROM runners ORDER BY minutes, name DESC;
SELECT name FROM runners WHERE club = 'North' ORDER BY bib DESC;
SELECT bib, name FROM runners ORDER BY bib;
SELECT name FROM runners ORDER BY nonexistent;
SELECT name FROM runners ORDER BY CASE WHEN bib > 4 THEN name ELSE bib END;
