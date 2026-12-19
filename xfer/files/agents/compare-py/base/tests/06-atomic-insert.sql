-- A failing multi-row INSERT leaves the table untouched.
CREATE TABLE orders (id INT PRIMARY KEY, customer TEXT NOT NULL, total REAL);
INSERT INTO orders VALUES (1, 'acme', 99.5);
INSERT INTO orders VALUES (2, 'globex', 10), (3, NULL, 20), (4, 'initech', 30);
SELECT id, customer FROM orders ORDER BY id;
INSERT INTO orders VALUES (5, 'umbrella', 5), (6, 'hooli', 'lots');
INSERT INTO orders VALUES (7, 'stark', 1), (1, 'dup', 2);
INSERT INTO orders VALUES (8, 'wayne', 1 / 0), (9, 'oscorp', 2);
SELECT * FROM orders ORDER BY id;
INSERT INTO orders VALUES (2, 'globex', 10), (3, 'soylent', 20), (4, 'initech', 30);
SELECT * FROM orders ORDER BY id;
