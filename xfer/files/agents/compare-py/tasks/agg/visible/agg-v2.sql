-- HAVING, ordering by aggregates, and grouping errors.
CREATE TABLE tickets (id INT PRIMARY KEY, team TEXT, status TEXT, hours INT);
INSERT INTO tickets VALUES (1, 'web', 'open', 5), (2, 'api', 'done', 8), (3, 'web', 'done', 2), (4, 'ops', 'open', NULL), (5, 'api', 'open', 3), (6, 'web', 'open', 6);
SELECT team, COUNT(*) AS n FROM tickets GROUP BY team HAVING COUNT(*) >= 2 ORDER BY team;
SELECT team, SUM(hours) AS total FROM tickets GROUP BY team ORDER BY MAX(hours) DESC;
SELECT team, status, COUNT(*) AS n FROM tickets GROUP BY team, status ORDER BY team, status;
SELECT status, SUM(hours) FROM tickets GROUP BY status HAVING SUM(hours) > 12;
SELECT team, hours FROM tickets GROUP BY team;
SELECT team FROM tickets WHERE COUNT(*) > 1;
SELECT SUM(status) FROM tickets;
SELECT AVG(hours, id) FROM tickets;
SELECT team, COUNT(*) FROM tickets GROUP BY team HAVING SUM(hours);
