-- CAST inside INSERT, UPDATE, WHERE and ORDER BY.
CREATE TABLE tickets (code TEXT PRIMARY KEY, priority INT, hours REAL);
INSERT INTO tickets VALUES ('10', CAST('3' AS INT), CAST('1.5' AS REAL)), ('9', CAST(' 1 ' AS INT), CAST(2 AS REAL)), ('100', 2, 0.25);
SELECT code, priority, hours FROM tickets ORDER BY code;
SELECT code FROM tickets ORDER BY CAST(code AS INT);
SELECT code FROM tickets ORDER BY CAST(code AS INT) DESC LIMIT 2;
UPDATE tickets SET priority = CAST(hours AS INT) WHERE CAST(code AS INT) >= 10;
SELECT code, priority FROM tickets ORDER BY code;
UPDATE tickets SET hours = CAST(code || '.5' AS REAL);
SELECT code, hours FROM tickets ORDER BY hours;
INSERT INTO tickets VALUES ('x', CAST('x' AS INT), 1.0);
UPDATE tickets SET priority = CAST(code || 'z' AS INT);
SELECT code, priority FROM tickets ORDER BY code;
SELECT CAST(code AS INT) + priority AS mix FROM tickets WHERE code = '9';
