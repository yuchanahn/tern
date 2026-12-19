-- BETWEEN is inclusive on both ends.
CREATE TABLE grades (student TEXT PRIMARY KEY, score INT, gpa REAL);
INSERT INTO grades VALUES ('amir', 91, 3.9), ('bea', 78, 3.1), ('cho', 85, 3.4), ('dov', 60, 2.0), ('eli', NULL, NULL);
SELECT student FROM grades WHERE score BETWEEN 78 AND 91 ORDER BY student;
SELECT student FROM grades WHERE score NOT BETWEEN 70 AND 90 ORDER BY student;
SELECT student FROM grades WHERE gpa BETWEEN 3 AND 3.5 ORDER BY student;
SELECT student FROM grades WHERE student BETWEEN 'b' AND 'd' ORDER BY student;
SELECT student, score BETWEEN 80 AND 100 AS honors FROM grades ORDER BY student;
SELECT 5 BETWEEN 1 AND 10 AS inside, 5 BETWEEN 10 AND 1 AS reversed, 1 BETWEEN 1 AND 1 AS edge;
SELECT 5 BETWEEN NULL AND 10 AS n1, 50 BETWEEN NULL AND 10 AS n2;
SELECT student FROM grades WHERE score BETWEEN 80 AND 90 AND gpa > 3 ORDER BY student;
SELECT student FROM grades WHERE score BETWEEN 'a' AND 'z';
SELECT student FROM grades WHERE score BETWEEN 1;
