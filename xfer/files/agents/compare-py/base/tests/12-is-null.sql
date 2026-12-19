-- IS NULL and IS NOT NULL never return UNKNOWN.
CREATE TABLE tasks (id INT PRIMARY KEY, title TEXT NOT NULL, assignee TEXT, due INT);
INSERT INTO tasks VALUES (1, 'Write spec', 'kim', 20240110), (2, 'Review', NULL, 20240112);
INSERT INTO tasks VALUES (3, 'Deploy', 'lee', NULL), (4, 'Retro', NULL, NULL);
SELECT id, title FROM tasks WHERE assignee IS NULL ORDER BY id;
SELECT id, title FROM tasks WHERE assignee IS NOT NULL ORDER BY id;
SELECT id, assignee IS NULL AS unassigned, due IS NOT NULL AS scheduled FROM tasks ORDER BY id;
SELECT id FROM tasks WHERE assignee IS NULL AND due IS NULL;
SELECT id FROM tasks WHERE NOT assignee IS NULL ORDER BY id DESC;
SELECT NULL IS NULL AS a, 0 IS NULL AS b, '' IS NOT NULL AS c;
SELECT id FROM tasks WHERE assignee = NULL;
SELECT id FROM tasks WHERE assignee IS NULLX;
