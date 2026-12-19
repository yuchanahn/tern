-- COUNT(*) counts rows, COUNT(e) counts non-NULL values of e.
CREATE TABLE visits (id INT PRIMARY KEY, page TEXT, user_name TEXT, ms INT);
INSERT INTO visits VALUES (1, '/home', 'ann', 120), (2, '/home', NULL, 80), (3, '/docs', 'bob', NULL), (4, '/home', 'ann', 95), (5, '/docs', NULL, NULL), (6, '/blog', 'cy', 300);
SELECT page, COUNT(*) AS hits, COUNT(user_name) AS known, COUNT(ms) AS timed FROM visits GROUP BY page;
SELECT COUNT(ms > 100) AS compared, COUNT(CASE WHEN ms > 100 THEN 1 END) AS slow, COUNT(1) AS ones, COUNT(NULL) AS nothing FROM visits;
SELECT page, COUNT(ms) AS timed FROM visits WHERE ms IS NULL GROUP BY page;
SELECT COUNT(*) FROM visits WHERE page = '/none';
SELECT COUNT(user_name) AS c FROM visits WHERE user_name IS NULL;
SELECT Count(*), count(page) FROM visits WHERE id > 3;
SELECT COUNT(*) + 1 AS plus_one, COUNT(*) * 10 AS times_ten FROM visits;
SELECT COUNT() FROM visits;
SELECT COUNT(page, ms) FROM visits;
