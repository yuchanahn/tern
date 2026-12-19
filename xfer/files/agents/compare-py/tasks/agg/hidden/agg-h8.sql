-- Where aggregates are not allowed.
CREATE TABLE stock (sku INT PRIMARY KEY, store TEXT, qty INT);
INSERT INTO stock VALUES (1, 'a', 10), (2, 'a', 3), (3, 'b', 8), (4, 'c', 0);
SELECT store FROM stock WHERE qty > AVG(qty);
SELECT COUNT(*) FROM stock WHERE MAX(qty) > 1;
UPDATE stock SET qty = 0 WHERE qty < AVG(qty);
DELETE FROM stock WHERE COUNT(*) > 1;
UPDATE stock SET qty = MAX(qty) WHERE sku = 1;
UPDATE stock SET qty = qty + SUM(qty);
SELECT store, COUNT(*) FROM stock GROUP BY store, COUNT(*);
SELECT COUNT(*) FROM stock GROUP BY SUM(qty);
SELECT MAX(COUNT(*)) FROM stock;
SELECT store, SUM(1 + AVG(qty)) FROM stock GROUP BY store;
SELECT store FROM stock GROUP BY store HAVING MAX(MIN(qty)) > 1;
SELECT * FROM stock ORDER BY sku;
UPDATE stock SET qty = qty + 1 WHERE store = 'a';
DELETE FROM stock WHERE qty = 0;
SELECT store, SUM(qty) AS total, COUNT(*) AS skus FROM stock GROUP BY store ORDER BY total DESC;
