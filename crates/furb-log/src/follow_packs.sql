-- What was packed in the source since goes packed into the copy too, behind all that is new.
insert into main.packed select * from source.packed where pack > (select coalesce(max(one), 0) from main.pack) and sha not in (select sha from main.packed);
insert into main.pack select * from source.pack where one > (select coalesce(max(one), 0) from main.pack);
delete from main.text where sha in (select sha from main.packed) and sha not in (select sha from source.text);
update main.log set said = new.said from source.log as new where new.row = log.row and new.kind = 'begin' and length(new.said) < length(log.said);
