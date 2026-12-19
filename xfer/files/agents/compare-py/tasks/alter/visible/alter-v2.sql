-- ALTER TABLE: add, drop and rename.
CREATE TABLE staff (id INT PRIMARY KEY, name TEXT NOT NULL, dept TEXT);
INSERT INTO staff VALUES (1, 'Ana', 'ops'), (2, 'Ben', NULL);
ALTER TABLE staff ADD COLUMN salary INT DEFAULT 1000;
ALTER TABLE staff ADD active INT;
SELECT * FROM staff ORDER BY id;
INSERT INTO staff (id, name) VALUES (3, 'Cy');
SELECT * FROM staff ORDER BY id;
ALTER TABLE staff ADD level INT NOT NULL;
ALTER TABLE staff DROP COLUMN dept;
ALTER TABLE staff DROP id;
ALTER TABLE staff RENAME COLUMN name TO full_name;
ALTER TABLE staff RENAME TO employees;
SELECT * FROM employees ORDER BY id;
SELECT * FROM staff;
ALTER TABLE employees RENAME salary TO active;
ALTER TABLE employees DROP missing;
