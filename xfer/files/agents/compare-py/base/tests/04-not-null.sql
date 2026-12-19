-- NOT NULL columns reject NULLs on insert and update.
CREATE TABLE accounts (id INT PRIMARY KEY, owner TEXT NOT NULL, email TEXT, balance REAL NOT NULL);
INSERT INTO accounts VALUES (1, 'ana', 'ana@example.com', 10.0);
INSERT INTO accounts VALUES (2, NULL, 'x@example.com', 0.0);
INSERT INTO accounts (id, owner) VALUES (3, 'ben');
INSERT INTO accounts (id, owner, balance) VALUES (3, 'ben', 0);
UPDATE accounts SET balance = NULL WHERE id = 1;
UPDATE accounts SET email = NULL WHERE id = 1;
INSERT INTO accounts VALUES (NULL, 'cy', NULL, 1.0);
SELECT * FROM accounts ORDER BY id;
