-- PRIMARY KEY values must be unique and not NULL.
CREATE TABLE products (sku INT PRIMARY KEY, title TEXT);
INSERT INTO products VALUES (100, 'Lamp'), (101, 'Desk');
INSERT INTO products VALUES (100, 'Duplicate lamp');
INSERT INTO products VALUES (102, 'Chair'), (102, 'Chair again');
INSERT INTO products (title) VALUES ('No key');
INSERT INTO products VALUES (103.0, 'Real key');
SELECT * FROM products ORDER BY sku;
CREATE TABLE codes (code TEXT PRIMARY KEY, note TEXT);
INSERT INTO codes VALUES ('A', 'first'), ('a', 'case differs');
INSERT INTO codes VALUES ('A', 'clash');
SELECT code, note FROM codes ORDER BY code;
CREATE TABLE broken (a INT PRIMARY KEY, b INT PRIMARY KEY);
CREATE TABLE dupcols (a INT, b TEXT, a REAL);
SELECT * FROM broken;
