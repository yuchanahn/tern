-- UPDATE with expressions evaluated against the old row.
CREATE TABLE inventory (sku TEXT PRIMARY KEY, qty INT NOT NULL, price REAL, note TEXT);
INSERT INTO inventory VALUES ('A-1', 10, 4.0, NULL), ('B-2', 0, 12.5, 'reorder'), ('C-3', 25, 1.25, NULL);
UPDATE inventory SET qty = qty + 5 WHERE sku = 'B-2';
UPDATE inventory SET price = price * 1.1, note = 'repriced' WHERE price < 5;
SELECT * FROM inventory ORDER BY sku;
UPDATE inventory SET qty = price, price = qty WHERE sku = 'B-2';
SELECT * FROM inventory WHERE sku = 'B-2';
UPDATE inventory SET note = NULL;
UPDATE inventory SET qty = 0 WHERE qty > 1000;
UPDATE inventory SET missing = 1;
UPDATE nowhere SET qty = 1;
UPDATE inventory SET qty = 1, qty = 2;
UPDATE inventory SET qty = 'many' WHERE sku = 'A-1';
UPDATE inventory SET qty = qty - 1 WHERE note;
SELECT sku, qty, price, note FROM inventory ORDER BY sku;
UPDATE inventory SET sku = LOWER(sku) WHERE qty > 5;
SELECT sku FROM inventory ORDER BY sku;
