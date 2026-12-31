create table if not exists log(
  row integer primary key,
  at real not null,
  cause integer not null,
  key text,
  by text,
  line integer,
  kind text not null,
  said text not null
) strict;
create unique index if not exists keys on log(key) where key is not null;
create index if not exists kinds on log(kind, row);
create table if not exists text(sha text primary key, text text not null) strict;
-- Texts that only an earlier life of the agent names, many as one, and where each stands in there.
create table if not exists pack(one integer primary key, said blob not null) strict;
create table if not exists packed(sha text primary key, pack integer not null, at integer not null, size integer not null) strict, without rowid;
create table if not exists stands(one integer primary key check(one = 1), said text not null) strict;
