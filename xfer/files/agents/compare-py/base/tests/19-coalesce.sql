-- COALESCE returns its first non-NULL argument.
CREATE TABLE profiles (id INT PRIMARY KEY, nickname TEXT, full_name TEXT, score INT);
INSERT INTO profiles VALUES (1, 'zed', 'Zed Shaw', 10), (2, NULL, 'Mary Major', NULL), (3, NULL, NULL, 5);
SELECT id, COALESCE(nickname, full_name, 'anonymous') AS display FROM profiles ORDER BY id;
SELECT id, COALESCE(score, 0) + 1 AS bumped FROM profiles ORDER BY id;
SELECT COALESCE(NULL, NULL) AS all_null, COALESCE(7) AS single, COALESCE(NULL, 2.5, 3) AS first_real;
SELECT COALESCE();
SELECT id FROM profiles WHERE COALESCE(nickname, '') = '' ORDER BY id;
UPDATE profiles SET score = COALESCE(score, 0) * 2;
SELECT id, score FROM profiles ORDER BY id;
SELECT coalesce(nickname, id) AS mixed FROM profiles ORDER BY id;
