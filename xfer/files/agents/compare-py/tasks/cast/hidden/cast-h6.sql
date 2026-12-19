-- TRIM, LTRIM and RTRIM remove only the space character.
CREATE TABLE notes (id INT PRIMARY KEY, body TEXT);
INSERT INTO notes VALUES (1, '   hello   '), (2, 'no-pad'), (3, '     '), (4, ''), (5, NULL), (6, ' two  words ');
SELECT id, '<' || TRIM(body) || '>' AS t, '<' || LTRIM(body) || '>' AS l, '<' || RTRIM(body) || '>' AS r FROM notes ORDER BY id;
SELECT id, LENGTH(TRIM(body)) AS len FROM notes ORDER BY id;
SELECT LENGTH(TRIM('	 x 	')) AS tabs_kept, TRIM('__x__') AS underscores, LENGTH(LTRIM('xx  ')) AS untouched;
SELECT id FROM notes WHERE TRIM(body) = '' ORDER BY id;
UPDATE notes SET body = TRIM(body);
SELECT id, '<' || body || '>' AS b FROM notes ORDER BY id;
SELECT trim('  mixed Case  ') AS lower_call;
SELECT TRIM(1.5);
SELECT LTRIM(TRUE);
SELECT RTRIM(7);
SELECT TRIM('a', 'b');
SELECT RTRIM();
