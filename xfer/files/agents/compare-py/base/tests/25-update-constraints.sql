-- UPDATE is atomic: a constraint failure on any row changes nothing.
CREATE TABLE seats (seat INT PRIMARY KEY, holder TEXT NOT NULL, row_label TEXT);
INSERT INTO seats VALUES (1, 'ann', 'A'), (2, 'bo', 'A'), (3, 'cy', 'B'), (4, 'di', 'B');
UPDATE seats SET seat = 2 WHERE seat = 1;
UPDATE seats SET seat = seat + 1;
SELECT * FROM seats ORDER BY seat;
UPDATE seats SET seat = seat + 10;
SELECT * FROM seats ORDER BY seat;
UPDATE seats SET holder = NULL WHERE row_label = 'B';
UPDATE seats SET seat = NULL WHERE seat = 12;
UPDATE seats SET seat = seat * 0 WHERE row_label = 'A';
UPDATE seats SET seat = 5 WHERE row_label = 'B';
SELECT seat, holder FROM seats ORDER BY seat;
UPDATE seats SET holder = holder || '!' WHERE seat / (seat - 13) > 0;
SELECT seat, holder FROM seats ORDER BY seat;
