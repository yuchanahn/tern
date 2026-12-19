-- Column defaults in CREATE TABLE.
CREATE TABLE orders (id INT PRIMARY KEY, item TEXT NOT NULL, qty INT NOT NULL DEFAULT 1, status TEXT DEFAULT 'new' NOT NULL, discount REAL DEFAULT 0, note TEXT);
INSERT INTO orders (id, item) VALUES (1, 'lamp'), (2, 'desk');
INSERT INTO orders (id, item, qty, status) VALUES (3, 'chair', 4, 'paid');
INSERT INTO orders (id, item, note) VALUES (4, 'rug', 'gift');
SELECT * FROM orders ORDER BY id;
INSERT INTO orders (id, item, discount) VALUES (5, 'shelf', NULL);
SELECT id, discount FROM orders WHERE id = 5;
INSERT INTO orders (id) VALUES (6);
CREATE TABLE bad (n INT DEFAULT 'none');
SELECT * FROM bad;
CREATE TABLE counters (name TEXT PRIMARY KEY DEFAULT 'main', hits INT DEFAULT -1);
INSERT INTO counters (hits) VALUES (10);
INSERT INTO counters (hits) VALUES (20);
SELECT * FROM counters;
