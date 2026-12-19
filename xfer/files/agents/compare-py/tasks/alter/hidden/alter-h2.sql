-- INSERT fills omitted columns with their defaults, then checks constraints.
CREATE TABLE tasks (id INT PRIMARY KEY, title TEXT NOT NULL, priority INT NOT NULL DEFAULT 3, owner TEXT DEFAULT 'unassigned', estimate REAL, done INT DEFAULT 0);
INSERT INTO tasks (title, id) VALUES ('write spec', 1), ('review', 2);
INSERT INTO tasks (id, title, owner, done) VALUES (3, 'deploy', NULL, 1);
INSERT INTO tasks VALUES (4, 'test', 1, 'kim', 2.5, 0);
SELECT * FROM tasks ORDER BY id;
INSERT INTO tasks (id, title, priority) VALUES (5, 'urgent', NULL);
INSERT INTO tasks (id) VALUES (6);
INSERT INTO tasks (title) VALUES ('no id');
UPDATE tasks SET owner = NULL WHERE id = 1;
SELECT id, owner, done FROM tasks ORDER BY id;
CREATE TABLE slots (slot INT PRIMARY KEY DEFAULT 0, label TEXT);
INSERT INTO slots (label) VALUES ('a'), ('b');
SELECT * FROM slots;
INSERT INTO slots (label) VALUES ('first');
INSERT INTO slots (label) VALUES ('second');
INSERT INTO slots VALUES (1, 'explicit');
SELECT * FROM slots ORDER BY slot;
