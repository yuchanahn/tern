-- INSERT with an explicit column list; missing columns become NULL.
CREATE TABLE contacts (id INT PRIMARY KEY, first TEXT, last TEXT, phone TEXT, age INT);
INSERT INTO contacts (id, first) VALUES (1, 'Ann');
INSERT INTO contacts (last, id, first) VALUES ('Smith', 2, 'John'), ('Doe', 3, 'Jane');
INSERT INTO contacts (id, age, phone) VALUES (4, 41, '555-0100');
SELECT * FROM contacts ORDER BY id;
INSERT INTO contacts (id, nickname) VALUES (5, 'Bo');
INSERT INTO contacts (id, first, id) VALUES (6, 'X', 7);
INSERT INTO contacts (id, first) VALUES (8);
INSERT INTO contacts (id, first) VALUES (9, 'Ok'), (10, 'Too', 'Many');
INSERT INTO contacts VALUES (11, 'Short');
SELECT id, first FROM contacts ORDER BY id;
