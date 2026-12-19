-- LIMIT and OFFSET applied after sorting.
CREATE TABLE events (id INT PRIMARY KEY, name TEXT, day INT);
INSERT INTO events VALUES (1, 'kickoff', 3), (2, 'review', 9), (3, 'launch', 15), (4, 'retro', 16), (5, 'planning', 1), (6, 'demo', 12);
SELECT name, day FROM events ORDER BY day LIMIT 3;
SELECT name, day FROM events ORDER BY day LIMIT 2 OFFSET 2;
SELECT name FROM events ORDER BY day DESC LIMIT 1;
SELECT name FROM events ORDER BY id LIMIT 0;
SELECT name FROM events ORDER BY id LIMIT 10 OFFSET 4;
SELECT name FROM events ORDER BY id LIMIT 3 OFFSET 10;
SELECT name FROM events WHERE day > 5 ORDER BY name LIMIT 2;
SELECT name FROM events LIMIT -1;
SELECT name FROM events LIMIT 'two';
SELECT name FROM events LIMIT 2 OFFSET;
SELECT name FROM events OFFSET 2;
