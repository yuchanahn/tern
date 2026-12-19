-- ADD COLUMN errors leave the table unchanged.
CREATE TABLE vendors (id INT PRIMARY KEY, name TEXT);
INSERT INTO vendors VALUES (1, 'Acme');
ALTER TABLE vendors ADD vid INT PRIMARY KEY;
ALTER TABLE vendors ADD COLUMN vid INT NOT NULL DEFAULT 1 PRIMARY KEY;
ALTER TABLE vendors ADD rating INT NOT NULL;
ALTER TABLE vendors ADD COLUMN rating INT NOT NULL DEFAULT NULL;
ALTER TABLE vendors ADD name TEXT;
ALTER TABLE vendors ADD COLUMN NAME REAL DEFAULT 1.5;
ALTER TABLE suppliers ADD rating INT;
SELECT * FROM vendors;
INSERT INTO vendors VALUES (2, 'Bolt');
SELECT * FROM vendors ORDER BY id;
DELETE FROM vendors;
ALTER TABLE vendors ADD rating INT NOT NULL;
INSERT INTO vendors (id, name) VALUES (3, 'Core');
INSERT INTO vendors VALUES (3, 'Core', 5);
SELECT * FROM vendors;
