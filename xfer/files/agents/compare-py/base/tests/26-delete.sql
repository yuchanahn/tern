-- DELETE with and without WHERE.
CREATE TABLE sessions (token TEXT PRIMARY KEY, user_id INT, expires INT, revoked INT);
INSERT INTO sessions VALUES ('t1', 1, 100, 0), ('t2', 1, 200, 1), ('t3', 2, 50, 0), ('t4', 3, NULL, 0), ('t5', 2, 300, NULL);
DELETE FROM sessions WHERE revoked = 1;
SELECT token FROM sessions ORDER BY token;
DELETE FROM sessions WHERE expires < 120;
SELECT token, expires FROM sessions ORDER BY token;
DELETE FROM sessions WHERE user_id = 42;
DELETE FROM sessions WHERE expires > 'soon';
DELETE FROM sessions WHERE ghost = 1;
DELETE FROM nowhere;
DELETE sessions;
INSERT INTO sessions VALUES ('t1', 9, 900, 0);
SELECT token, user_id FROM sessions ORDER BY token;
DELETE FROM sessions;
SELECT * FROM sessions;
INSERT INTO sessions VALUES ('t1', 9, 900, 0);
SELECT token FROM sessions;
