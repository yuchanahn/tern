-- ORDER BY, DISTINCT and LIMIT after grouping; error reading order.
CREATE TABLE plays (id INT PRIMARY KEY, artist TEXT, album TEXT, secs INT);
INSERT INTO plays VALUES (1, 'Nina', 'Pastel', 200), (2, 'Otis', 'Blue', 180), (3, 'Nina', 'Pastel', 240), (4, 'Ruth', 'Red', 300), (5, 'Otis', 'Gold', 120), (6, 'Nina', 'Night', 90), (7, 'Ruth', 'Red', 60);
SELECT artist, COUNT(*) AS n, SUM(secs) AS total FROM plays GROUP BY artist ORDER BY total DESC;
SELECT artist, COUNT(*) AS n FROM plays GROUP BY artist ORDER BY MIN(secs), artist;
SELECT artist FROM plays GROUP BY artist ORDER BY COUNT(*) DESC, artist DESC LIMIT 2;
SELECT artist, album, COUNT(*) AS n FROM plays GROUP BY artist, album ORDER BY artist, n DESC, album;
SELECT DISTINCT COUNT(*) AS n FROM plays GROUP BY album ORDER BY n;
SELECT album, SUM(secs) AS total FROM plays GROUP BY album ORDER BY album LIMIT 2 OFFSET 1;
SELECT sum(secs), Max(Secs), AVG(secs) FROM plays WHERE artist = 'Otis';
SELECT artist, COUNT(*) FROM plays GROUP BY artist ORDER BY album;
SELECT secs + id, artist FROM plays GROUP BY artist HAVING SUM(secs) > album ORDER BY id;
SELECT COUNT(*) FROM plays GROUP BY artist HAVING MAX(secs) > id ORDER BY album;
SELECT artist, album FROM plays GROUP BY album;
