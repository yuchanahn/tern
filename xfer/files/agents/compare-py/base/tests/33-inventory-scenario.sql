-- A realistic session against a small warehouse database.
CREATE TABLE warehouse (sku INT PRIMARY KEY, name TEXT NOT NULL, category TEXT, qty INT NOT NULL, unit_cost REAL);
INSERT INTO warehouse VALUES
    (1001, 'Hex bolt M6', 'hardware', 1200, 0.08),
    (1002, 'Hex nut M6', 'hardware', 1500, 0.03),
    (2001, 'Cable tie 200mm', 'electrical', 300, 0.05),
    (2002, 'Wire 1.5mm (100m)', 'electrical', 12, 34.9),
    (3001, 'Safety gloves', 'ppe', 40, 4.75),
    (3002, 'Ear plugs', 'ppe', 0, 0.2),
    (4001, 'Mystery box', NULL, 1, NULL);
SELECT category, name, qty FROM warehouse WHERE qty > 0 ORDER BY category, qty DESC;
SELECT sku, name, ROUND(qty * unit_cost, 2) AS stock_value FROM warehouse ORDER BY stock_value DESC, sku;
SELECT name, CASE WHEN qty = 0 THEN 'OUT' WHEN qty < 50 THEN 'LOW' ELSE 'OK' END AS status FROM warehouse ORDER BY sku;
UPDATE warehouse SET qty = qty + 500 WHERE category = 'ppe' AND qty < 50;
SELECT sku, qty FROM warehouse WHERE category = 'ppe' ORDER BY sku;
DELETE FROM warehouse WHERE category IS NULL;
INSERT INTO warehouse (sku, name, qty) VALUES (5001, 'Duct tape', 60), (5002, 'Zip bag', NULL);
INSERT INTO warehouse (sku, name, qty, category) VALUES (5001, 'Duct tape', 60, 'misc');
SELECT COALESCE(category, '(none)') AS cat, UPPER(SUBSTR(name, 1, 3)) AS code, LENGTH(name) AS len FROM warehouse ORDER BY cat, code;
SELECT DISTINCT category FROM warehouse WHERE name LIKE '%M6' OR name LIKE 'Wire%' ORDER BY category;
SELECT name FROM warehouse WHERE sku BETWEEN 2000 AND 3999 AND sku NOT IN (2002, 3002) ORDER BY name;
SELECT name, qty FROM warehouse ORDER BY qty DESC LIMIT 3 OFFSET 1;
