-- `immediate` would keep the session of `source` from writing until this ends.
begin;
insert into main.log select * from source.log where row > (select coalesce(max(row), 0) from main.log);
insert into main.text select * from source.text where sha not in (select sha from main.text);
insert or replace into main.stands select * from source.stands;
commit;
