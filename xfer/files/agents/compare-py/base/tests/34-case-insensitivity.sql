-- Keywords and identifiers are case-insensitive; identifiers are stored lowercase.
create table Staff (ID int primary key, FullName text not null, Team TEXT);
Insert Into STAFF (id, FULLNAME, team) Values (1, 'Quinn', 'Ops'), (2, 'Rae', 'dev');
SELECT * FROM staff;
select fullname AS Name, TEAM from STAFF where Team = 'Ops';
SELECT Id FROM Staff WHERE team = 'DEV';
SELECT ID, upper(Team) AS T FROM staff ORDER BY t DESC;
UPDATE staff SET Team = 'Dev' WHERE ID = 2;
Select FullName, Team From Staff Order By FULLNAME Desc;
CREATE TABLE STAFF (x INT);
drop table sTaFf;
select * from staff;
select null is null as Answer, True and false AS conj;
