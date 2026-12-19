-- ADD COLUMN: existing rows get the default, new inserts use it too.
CREATE TABLE books (isbn TEXT PRIMARY KEY, title TEXT);
INSERT INTO books VALUES ('111', 'Dune'), ('222', 'Emma');
ALTER TABLE books ADD COLUMN pages INT;
ALTER TABLE books ADD copies INT DEFAULT 1 NOT NULL;
ALTER TABLE books ADD COLUMN shelf TEXT NOT NULL DEFAULT 'A1';
SELECT * FROM books ORDER BY isbn;
INSERT INTO books (isbn, title) VALUES ('333', 'Ulysses');
INSERT INTO books VALUES ('444', 'Beloved', 324, 2, 'B2');
INSERT INTO books VALUES ('555', 'Short');
SELECT isbn, pages, copies, shelf FROM books ORDER BY isbn;
INSERT INTO books (isbn, copies) VALUES ('666', NULL);
UPDATE books SET copies = copies + 1 WHERE shelf = 'A1';
SELECT isbn, copies FROM books WHERE copies > 1 ORDER BY copies DESC, isbn;
CREATE TABLE fresh (id INT PRIMARY KEY);
ALTER TABLE fresh ADD code TEXT NOT NULL;
INSERT INTO fresh (id) VALUES (1);
INSERT INTO fresh VALUES (1, 'x');
SELECT * FROM fresh;
