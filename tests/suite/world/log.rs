//! What a reader takes of the log of a life, through `furb::world::logged`.

use std::{fs, process, sync::mpsc};

use crate::{
  opened::{closed, opening, yard},
  yard::Yard,
};
use furb::{
  ear::{ear, hear},
  image,
  life::Opening,
  value::entry,
  wire::outward,
  world::logged,
};

/// A record of its own for one test, which does not stand yet.
fn place(name: &str) -> Yard {
  Yard::new(format!("furb-log-{name}-{}", process::id())).within("record.jsonl")
}

#[test]
fn the_log_of_a_fork_names_each_fact_of_its_prefix_by_its_kind_its_name_and_its_speaker() {
  let at = yard("fork-log");
  let open = Opening { skills: Some(false), ..opening(&at, true) };
  let (put, heard) = mpsc::channel();
  let listen = |mut co| async move {
    loop {
      let fact = hear(&mut co).await;
      if fact.kind() == "prefix" {
        put.send(fact).unwrap();
      }
    }
  };
  let (mut life, _) = open.boot([("all", ear(listen))]).unwrap();
  // A module can hold the transcript itself, including the modules of each earlier fork.
  closed(&mut life, "note = 'a' * 32768\nsaved = transcript()\nclose(None)");
  let fork = "child = chain('child', source=ROOT)\nclose(await rung('close(len(note))', on=child))";
  assert_eq!(closed(&mut life, fork).as_ref().as_int(), Some(32768));
  drop(life);
  let all = heard.try_recv().unwrap();
  let mut expected = outward(all.object().as_ref());
  let facts = expected[3].as_array_mut().unwrap();
  let module = facts.iter().find(|f| f[0] == "module").unwrap();
  assert_eq!(module[3]["note"], "a".repeat(32768), "an ear hears the whole module");
  for one in facts {
    one.as_array_mut().unwrap().truncate(3);
  }
  let facts = logged(at.join("record.jsonl")).unwrap().unwrap();
  let prefix = facts.iter().find(|f| entry(&f.as_ref(), 0).unwrap().as_str() == Some("prefix"));
  assert_eq!(outward(prefix.unwrap().as_ref()), expected);
}

#[test]
fn no_ear_of_the_world_asks_for_the_globals_of_a_module_in_a_prefix() {
  // While it holds a parked act, even an ear that waits for one kind hears every fact.
  let at = yard("fork-ears");
  let (_, ears) = opening(&at, true).parts().unwrap();
  for (name, ear) in ears {
    assert!(!ear.globals(), "{name} asks for module globals");
  }
}

#[test]
fn a_life_that_keeps_its_record_writes_the_log_again_when_its_image_left_an_old_log() {
  let at = yard("fork-old-log");
  let open = || Opening { skills: Some(false), ..opening(&at, true) }.boot::<String>([]).unwrap().0;
  let record = at.join("record.jsonl");
  let log = at.join("record.jsonl.log");
  let mut first = open();
  closed(&mut first, "note = 17\nclose(None)");
  assert!(image::keep(&mut first, &record, &()).unwrap());
  drop(first);
  // An old image of a command has no part of the daemon to give its version.
  let lines = fs::read_to_string(&log).unwrap();
  let old = lines.replacen(r#","version":2"#, "", 1);
  assert_ne!(old, lines);
  fs::write(&log, old).unwrap();
  let mut second = open();
  let fork = "child = chain('child', source=ROOT)\nclose(await rung('close(note)', on=child))";
  assert_eq!(closed(&mut second, fork).as_ref().as_int(), Some(17));
  drop(second);
  assert!(logged(&record).unwrap().is_some(), "the log of the fork agrees");
}

#[test]
fn a_log_that_holds_the_globals_of_a_module_in_a_prefix_does_not_agree() {
  let at = place("old-prefix");
  fs::write(&at, "[[\"stand\",\"stand1\",\"operator\",\"chain1\"]]\n").unwrap();
  let log = format!("{}.log", at.display());
  let lines = r#"{"entries":1}
["stand","stand1","operator","chain1"]
["prefix","chain2","chain2",[["module","chain1","chain1",{"saved":[]}]]]
"#;
  fs::write(log, lines).unwrap();
  assert!(logged(&at).unwrap().is_none());
}

#[test]
fn a_log_agrees_when_it_counts_each_entry_of_its_record_and_a_torn_last_line_stays_out() {
  let at = place("logged");
  let log = format!("{}.log", at.display());
  let record =
    "[[\"stand\",\"stand1\",\"operator\",\"chain1\"]]\n[[\"done\",\"stand1\",\"provider\",1]]\n";
  fs::write(&at, record).unwrap();
  let lines = "{\"entries\":1}\n[\"stand\",\"stand1\",\"operator\",\"chain1\"]\n[\"rung\",\"rung1\",\"operator\",\"chain1\",\"x = 1\",\"\",\"\"]\n[\"keep\",\"\",2]\n[\"do";
  fs::write(&log, lines).unwrap();
  let facts = logged(&at).unwrap().expect("the log counts both entries");
  assert_eq!(facts.len(), 2);
  assert_eq!(
    facts[1].as_ref().py_repr(),
    "['rung', 'rung1', 'operator', 'chain1', 'x = 1', '', '']"
  );
  fs::write(
    &log,
    "{\"entries\":1}\n[\"stand\",\"stand1\",\"operator\",\"chain1\"]\n[\"keep\",\"\",3]\n",
  )
  .unwrap();
  assert!(logged(&at).unwrap().is_none(), "a log that skips an entry does not agree");
  fs::remove_file(&log).unwrap();
  assert!(logged(&at).unwrap().is_none(), "a record with no log has none");
}

#[test]
fn a_log_that_a_drifted_replay_left_short_of_an_act_of_its_record_does_not_agree() {
  let at = place("short");
  let log = format!("{}.log", at.display());
  let record = "[[\"stand\",\"stand1\",\"operator\",\"chain1\"]]\n[[\"bash\",\"bash1\",\"rung1\",\"chain1\",\"ls\",\"\",600]]\n";
  fs::write(&at, record).unwrap();
  fs::write(&log, "{\"entries\":2}\n[\"stand\",\"stand1\",\"operator\",\"chain1\"]\n").unwrap();
  assert!(logged(&at).unwrap().is_none(), "the log shows no bash1");
}
