-- Errors for unknown tables, columns and functions.
CREATE TABLE books (isbn TEXT PRIMARY KEY, title TEXT, pages INT);
INSERT INTO books VALUES ('978-0', 'SICP', 657);
SELECT * FROM magazines;
SELECT author FROM books;
SELECT title FROM books WHERE author = 'x';
SELECT title FROM books ORDER BY author;
SELECT REVERSE(title) FROM books;
SELECT title FROM books WHERE NOW() > 1;
INSERT INTO magazines VALUES (1);
DROP TABLE magazines;
SELECT pages + missing FROM books;
SELECT missing FROM empty_lookup;
CREATE TABLE empty_lookup (k INT);
SELECT missing FROM empty_lookup;
SELECT UNKNOWN_FN(k) FROM empty_lookup;
SELECT ROUND() FROM empty_lookup;
SELECT title, pages FROM books;
