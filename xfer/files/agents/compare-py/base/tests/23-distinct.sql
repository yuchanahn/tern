-- SELECT DISTINCT removes duplicate output rows.
CREATE TABLE visits (id INT PRIMARY KEY, page TEXT, browser TEXT, ms REAL);
INSERT INTO visits VALUES (1, '/home', 'firefox', 120.0), (2, '/home', 'chrome', 95.5), (3, '/about', 'firefox', 80.0);
INSERT INTO visits VALUES (4, '/home', 'firefox', 120.0), (5, NULL, 'safari', 60.0), (6, NULL, 'chrome', 60);
SELECT DISTINCT page FROM visits ORDER BY page;
SELECT DISTINCT page, browser FROM visits ORDER BY page, browser;
SELECT DISTINCT ms FROM visits ORDER BY ms DESC;
SELECT DISTINCT browser FROM visits ORDER BY browser LIMIT 2;
SELECT DISTINCT LENGTH(browser) AS len FROM visits ORDER BY len;
SELECT DISTINCT page IS NULL AS missing FROM visits ORDER BY missing;
SELECT DISTINCT 1 AS one FROM visits;
SELECT DISTINCT * FROM visits WHERE id > 4 ORDER BY id;
