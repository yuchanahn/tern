-- Comments, odd whitespace and lexical errors.
CREATE TABLE log (id INT PRIMARY KEY, msg TEXT); -- trailing comment
-- a comment with a ; semicolon and a 'quote
INSERT INTO log VALUES (1, 'semi;colon'), (2, '--not a comment'), (3, 'it''s ''quoted''');
SELECT
    id,   -- the key
    msg
FROM log
ORDER BY id;
SELECT 1 @ 2;
SELECT "double" FROM log;
SELECT 12abc;
SELECT .5 AS half, 1e3 AS thousand, 2.5E-1 AS quarter, 3. AS three;
SELECT msg FROM log WHERE id = 2;;;
SELECT 'after' AS still_running;
SELECT 'unterminated FROM log;
