-- IN and NOT IN with literal lists, including NULL semantics.
CREATE TABLE shipments (id INT PRIMARY KEY, carrier TEXT, status TEXT, weight REAL);
INSERT INTO shipments VALUES (1, 'UPS', 'delivered', 2.5), (2, 'FedEx', 'in transit', 10.0);
INSERT INTO shipments VALUES (3, 'DHL', 'lost', 0.75), (4, 'UPS', 'in transit', 3.0), (5, NULL, 'pending', NULL);
SELECT id FROM shipments WHERE carrier IN ('UPS', 'DHL') ORDER BY id;
SELECT id FROM shipments WHERE status NOT IN ('delivered', 'lost') ORDER BY id;
SELECT id FROM shipments WHERE id IN (1, 3, 5, 7) ORDER BY id;
SELECT id FROM shipments WHERE weight IN (3, 10) ORDER BY id;
SELECT id, carrier IN ('UPS') AS is_ups FROM shipments ORDER BY id;
SELECT 1 IN (1, NULL) AS hit, 2 IN (1, NULL) AS miss, 2 NOT IN (1, NULL) AS not_miss, NULL IN (1) AS null_in;
SELECT id FROM shipments WHERE id NOT IN (1, NULL);
SELECT id FROM shipments WHERE id IN ('1');
SELECT id FROM shipments WHERE id IN ();
SELECT id FROM shipments WHERE id IN (2 * 2, 10 / 5) ORDER BY id;
