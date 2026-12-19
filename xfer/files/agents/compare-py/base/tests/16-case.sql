-- Searched and simple CASE expressions.
CREATE TABLE tickets (id INT PRIMARY KEY, priority INT, state TEXT, hours REAL);
INSERT INTO tickets VALUES (1, 1, 'open', 2.5), (2, 3, 'closed', 8.0), (3, 2, 'open', NULL), (4, NULL, 'blocked', 1.0);
SELECT id, CASE WHEN priority = 1 THEN 'urgent' WHEN priority = 2 THEN 'normal' ELSE 'low' END AS level FROM tickets ORDER BY id;
SELECT id, CASE state WHEN 'open' THEN 'O' WHEN 'closed' THEN 'C' END AS code FROM tickets ORDER BY id;
SELECT id, CASE WHEN hours IS NULL THEN 0 ELSE hours END AS billed FROM tickets ORDER BY id;
SELECT id FROM tickets WHERE CASE WHEN state = 'open' THEN priority < 2 ELSE FALSE END;
SELECT id, CASE WHEN priority > 1 THEN 'later' END AS bucket FROM tickets ORDER BY CASE WHEN priority IS NULL THEN 99 ELSE priority END;
SELECT CASE WHEN 1 THEN 'x' END;
SELECT CASE 1 WHEN 1 THEN 'one' WHEN 2 THEN 'two' ELSE 'many' END AS c1, CASE NULL WHEN NULL THEN 'match' ELSE 'no match' END AS c2;
SELECT CASE WHEN TRUE THEN 'a' ELSE 1 / 0 END AS lazy;
SELECT CASE END;
SELECT CASE WHEN TRUE THEN 1;
