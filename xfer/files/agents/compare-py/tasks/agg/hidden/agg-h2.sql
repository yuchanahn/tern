-- SUM keeps INT only when every value is INT; AVG is always REAL.
CREATE TABLE ledger (id INT PRIMARY KEY, account TEXT, cents INT, rate REAL, memo TEXT, posted INT);
INSERT INTO ledger VALUES (1, 'a', 100, 0.5, 'x', 1), (2, 'a', 250, 1.5, 'y', 0), (3, 'b', -40, NULL, NULL, 1), (4, 'b', NULL, 2.0, 'z', NULL), (5, 'c', NULL, NULL, NULL, NULL), (6, 'a', 7, 1.0, 'w', 1);
SELECT account, SUM(cents) AS s, AVG(cents) AS a, SUM(rate) AS sr, AVG(rate) AS ar FROM ledger GROUP BY account;
SELECT SUM(cents * rate) AS weighted, SUM(cents + 0.5) AS shifted, SUM(cents / 2) AS halves FROM ledger WHERE account = 'a';
SELECT AVG(2) AS const_avg, SUM(2) AS const_sum FROM ledger WHERE id <= 3;
SELECT AVG(cents) AS third FROM ledger WHERE id IN (1, 3, 6);
SELECT SUM(rate) AS whole FROM ledger WHERE id IN (2, 6);
SELECT SUM(CASE WHEN id = 1 THEN 2 ELSE 2.5 END) AS mixed FROM ledger WHERE id <= 2;
SELECT SUM(cents) AS none_sum, AVG(cents) AS none_avg FROM ledger WHERE account = 'c';
SELECT SUM(memo) FROM ledger;
SELECT AVG(memo) FROM ledger WHERE account = 'a';
SELECT SUM(posted = 1) FROM ledger;
SELECT AVG(id < 3) FROM ledger;
SELECT AVG() FROM ledger;
SELECT SUM(cents, rate) FROM ledger;
