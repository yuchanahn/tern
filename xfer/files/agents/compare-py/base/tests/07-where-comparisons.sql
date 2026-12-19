-- Comparison operators in WHERE clauses.
CREATE TABLE cities (name TEXT PRIMARY KEY, country TEXT, population INT, area REAL);
INSERT INTO cities VALUES ('Oslo', 'NO', 709000, 454.0), ('Bergen', 'NO', 286000, 465.3);
INSERT INTO cities VALUES ('Lyon', 'FR', 522000, 47.87), ('Nice', 'FR', 342000, 71.92);
INSERT INTO cities VALUES ('Graz', 'AT', 291000, 127.6), ('Unknown', NULL, NULL, NULL);
SELECT name FROM cities WHERE population > 300000 ORDER BY name;
SELECT name FROM cities WHERE population >= 291000 AND population <= 342000 ORDER BY name;
SELECT name FROM cities WHERE country != 'NO' ORDER BY name;
SELECT name FROM cities WHERE country <> 'FR' ORDER BY name;
SELECT name FROM cities WHERE area < 100 ORDER BY name;
SELECT name FROM cities WHERE name < 'H' ORDER BY name;
SELECT name, population FROM cities WHERE population = 286000.0;
SELECT name FROM cities WHERE country = 'NO' OR area > 100 ORDER BY name;
SELECT name FROM cities WHERE population > 'big';
SELECT name FROM cities WHERE population;
SELECT name, population > 400000 AS big FROM cities ORDER BY name;
