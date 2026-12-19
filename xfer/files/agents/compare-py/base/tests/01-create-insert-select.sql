-- Basic table lifecycle: create, insert, select everything back.
CREATE TABLE employees (id INT PRIMARY KEY, name TEXT NOT NULL, dept TEXT, salary REAL);
INSERT INTO employees VALUES (1, 'Alice', 'Engineering', 120000.0);
INSERT INTO employees VALUES (2, 'Bob', 'Sales', 65000), (3, 'Carol', 'Engineering', 98500.5);
INSERT INTO employees VALUES (4, 'Dave', NULL, NULL);
SELECT * FROM employees;
SELECT name, dept FROM employees;
SELECT id, salary FROM employees WHERE dept = 'Engineering';
SELECT name FROM employees WHERE id = 99;
CREATE TABLE empty_table (a INT);
SELECT * FROM empty_table;
