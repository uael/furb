//! The threads of a chain, their asides, their runs of notes, their nest and their order, as the
//! crate folds them from the acts of a life.

use std::collections::HashMap;

use serde_json::{Value, json};

use furb::view::{Act, Fold, Held, Name, Reader, State, Streamed};
use furb::view::{
  Aside, Attention, NoteRun, Rows, ThreadNode, chain_asides, chain_notes, chain_threads,
  chain_tree, open,
};
use furb_wire::Began;
use std::{fs, hint::black_box, iter, slice, time::Instant};

/// The acts of the record of a conductor, a life of 23 chains made from scripted words, with after
/// it what a record of the owner holds and it lacks, scrubbed: a wake of the round, and a word of
/// the operator that tells the chain, with the acknowledgment of his rung.
fn conductor() -> Vec<Act> {
  let path = concat!(env!("CARGO_MANIFEST_DIR"), "/tests/conductor.jsonl");
  let Ok(record) = fs::read_to_string(path) else { panic!("no record at {path}") };
  let wake = "An ask of the ledger is missing, and no item carries it now.";
  let more = [
    json!(["prompt", "prompt9001", "quiet2602", "chain1", "None", wake, ""]),
    json!(["rung", "rung9001", "operator", "chain1", "prompt(None, 'Look at #295.')", "", ""]),
    json!(["prompt", "prompt9002", "rung9001", "chain1", "None", "Look at #295.", ""]),
    json!(["done", "rung9001", "chain1", null]),
    json!(["prompt", "prompt9003", "chain1", "chain1", "None", "rung9001 done", ""]),
  ];
  let facts = record.lines().filter_map(|line| serde_json::from_str::<Value>(line).ok());
  let mut fold = Fold::default();
  let mut acts: HashMap<String, Act> = HashMap::new();
  for fact in facts.filter(Value::is_array).chain(more) {
    for act in fold.hear(&fact, &[], None) {
      acts.insert(act.id.to_string(), act);
    }
  }
  let mut all: Vec<Act> = acts.into_values().collect();
  all.sort_by_key(|act| act.began);
  all
}

/// The acts that a list of facts makes, in the order that they began.
fn folded(facts: impl IntoIterator<Item = Value>) -> Vec<Act> {
  let mut fold = Fold::default();
  let mut acts: HashMap<String, Act> = HashMap::new();
  for fact in facts {
    for act in fold.hear(&fact, &[], None) {
      acts.insert(act.id.to_string(), act);
    }
  }
  let mut all: Vec<Act> = acts.into_values().collect();
  all.sort_by_key(|act| act.began);
  all
}

/// The tree of the threads of a chain, each thread as its depth, its prompt and its name.
fn tree(acts: &[Act], chain: &str) -> Vec<(usize, String, String)> {
  fn walk(nodes: &[ThreadNode], depth: usize, out: &mut Vec<(usize, String, String)>) {
    for node in nodes {
      out.push((depth, node.thread.prompt.to_string(), node.thread.title.clone()));
      walk(&node.agents, depth + 1, out);
    }
  }
  let rows: Rows<'_> = acts.iter().map(|act| (act.id.as_ref(), act)).collect();
  let all: Vec<&Act> = acts.iter().collect();
  let mut out = Vec::new();
  walk(&chain_tree(chain, &all, &rows), 0, &mut out);
  out
}

/// The threads of a chain, and its asides with what each is.
fn listed(acts: &[Act], chain: &str) -> (Vec<String>, Vec<(String, Aside)>) {
  let rows: Rows<'_> = acts.iter().map(|act| (act.id.as_ref(), act)).collect();
  let on: Vec<&Act> = acts.iter().filter(|act| *act.chain == *chain).collect();
  let threads = chain_threads(&on, &rows).into_iter().map(|one| one.prompt.to_string()).collect();
  let asides =
    chain_asides(&on, &rows).into_iter().map(|one| (one.prompt.to_string(), one.aside)).collect();
  (threads, asides)
}

fn names(ids: &[&str]) -> Vec<String> {
  ids.iter().map(|id| (*id).to_owned()).collect()
}

/// The names of acts as texts, as a test compares them.
fn texts(ids: &[Name]) -> Vec<String> {
  ids.iter().map(ToString::to_string).collect()
}

#[test]
fn a_notice_a_word_of_the_operator_a_wake_and_a_question_of_another_chain_are_no_threads() {
  let acts = conductor();
  // Before, main listed as the threads of chain1 each prompt of these, and of the asides below.
  let (threads, asides) = listed(&acts, "chain1");
  assert_eq!(threads, names(&["prompt1", "prompt29", "prompt34", "prompt95", "prompt97"]));
  let question = |from: &str| Aside::Question(from.into());
  let expected = [
    ("prompt43", Aside::Notice),
    ("prompt46", question("chain8")),
    ("prompt52", question("chain8")),
    ("prompt63", Aside::Notice),
    ("prompt83", Aside::Notice),
    ("prompt87", Aside::Notice),
    ("prompt92", question("chain9")),
    ("prompt93", question("chain10")),
    ("prompt9001", Aside::Wake),
    ("prompt9002", Aside::Rung),
    ("prompt9003", Aside::Rung),
  ];
  let expected: Vec<(String, Aside)> =
    expected.into_iter().map(|(id, aside)| (id.to_owned(), aside)).collect();
  assert_eq!(asides, expected);
  // Main listed prompt36 as a thread of chain7, and prompt47 and prompt64 as threads of chain2.
  assert_eq!(
    listed(&acts, "chain7"),
    (names(&["prompt31"]), vec![("prompt36".to_owned(), Aside::Notice)])
  );
  let (threads, asides) = listed(&acts, "chain2");
  assert_eq!(threads, names(&["prompt3"]));
  let notices = [("prompt47", Aside::Notice), ("prompt64", Aside::Notice)];
  assert_eq!(asides, notices.map(|(id, aside)| (id.to_owned(), aside)).to_vec());
}

/// The runs of notes of a chain, each with its prompts and its unread count.
fn runs(acts: &[Act], chain: &str, read: u64) -> Vec<(Vec<String>, usize)> {
  let rows: Rows<'_> = acts.iter().map(|act| (act.id.as_ref(), act)).collect();
  let on: Vec<&Act> = acts.iter().filter(|act| *act.chain == *chain).collect();
  let notes = chain_notes(&on, &rows, read);
  assert!(notes.iter().all(|run| run.count == run.prompts.len()), "{notes:?}");
  notes.into_iter().map(|NoteRun { prompts, unread, .. }| (texts(&prompts), unread)).collect()
}

#[test]
fn the_notes_that_follow_one_another_in_a_chain_stand_as_one_run_with_the_ones_not_yet_read() {
  let acts = conductor();
  // The two notices of chain2 follow one another, since the program of its thread stands between
  // them; the one notice of chain7 stands alone.
  let two = names(&["prompt47", "prompt64"]);
  assert_eq!(runs(&acts, "chain2", 0), [(two.clone(), 2)]);
  assert_eq!(runs(&acts, "chain7", 0), [(names(&["prompt36"]), 1)]);
  // A note that began after the place that was read counts as unread, and none else does.
  let began = |id: &str| acts.iter().find(|act| *act.id == *id).map(|act| act.began).unwrap();
  assert_eq!(runs(&acts, "chain2", began("prompt47")), [(two.clone(), 1)]);
  assert_eq!(runs(&acts, "chain2", u64::MAX), [(two, 0)]);
  // On chain1 the word of the operator that runs between the wake and the acknowledgment of that
  // word ends the first run, and the notices that its threads made stand in their programs.
  let (wake, rung) = (names(&["prompt9001"]), names(&["prompt9003"]));
  assert_eq!(runs(&acts, "chain1", 0), [(wake, 1), (rung, 1)]);
}

#[test]
fn each_worker_nests_under_the_thread_that_made_it_and_takes_the_label_of_its_chain() {
  let acts = conductor();
  let got = tree(&acts, "chain1");
  // Before, the tree of chain1 held its own threads alone, each at the top, and each was named
  // by the first line of its message: a worker showed the head of its brief.
  let shape: Vec<(usize, &str)> = got.iter().map(|(depth, id, _)| (*depth, id.as_str())).collect();
  let expected = [
    (0, "prompt1"),
    (1, "prompt3"),
    (1, "prompt4"),
    (1, "prompt5"),
    (1, "prompt6"),
    (1, "prompt12"),
    (1, "prompt31"),
    (1, "prompt59"),
    (2, "prompt94"),
    (1, "prompt79"),
    (1, "prompt86"),
    (0, "prompt29"),
    (0, "prompt34"),
    (1, "prompt35"),
    (0, "prompt95"),
    (0, "prompt97"),
  ];
  assert_eq!(shape, expected);
  let agents: Vec<(&str, &str)> = got
    .iter()
    .filter(|(depth, ..)| *depth > 0)
    .map(|(_, id, name)| (id.as_str(), name.as_str()))
    .collect();
  let labels = [
    ("prompt3", "lane/panels"),
    ("prompt4", "lane/labels"),
    ("prompt5", "lane/colors"),
    ("prompt6", "lane/checks"),
    ("prompt12", "w/fix-board"),
    ("prompt31", "lane/feed"),
    ("prompt59", "w/literal"),
    ("prompt94", "literal/parser"),
    ("prompt79", "w/wheels"),
    ("prompt86", "w/bench-replay"),
    ("prompt35", "untitled"),
  ];
  assert_eq!(agents, labels);
  // The record names no session, so the first thread of the operator keeps its first line.
  let message =
    acts.iter().find(|act| *act.id == *"prompt1").and_then(|act| act.words.get(1)?.as_str());
  assert_eq!(message.and_then(|one| one.lines().next()), Some(got[0].2.as_str()));
}

#[test]
fn a_worker_that_a_round_made_nests_under_the_thread_that_started_the_round() {
  // A slice of a real record, its messages scrubbed: the operator asks on prompt24, whose word
  // rung234 runs rung236, which conducts a round, conduct1, on the chain chain4 that it made,
  // and the round makes a chain and a prompt for each worker. Before, the walk up the makers
  // stopped at conduct1 and each worker stood at the top.
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["prompt", "prompt1", "operator", "chain1", "str", "Open the life that died.", ""]),
    json!(["name_session", "name_session1", "rung14", "chain1"]),
    json!(["done", "name_session1", "name_session1", "Resume the crashed Nov 5 session"]),
    json!(["prompt", "prompt24", "operator", "chain1", "str", "\nFix it for each life.", ""]),
    json!(["rung", "rung234", "prompt24", "chain1", "", "", "claude-cli:opus/high"]),
    json!(["rung", "rung236", "rung234", "chain1", "conduct()", "", ""]),
    json!(["chain", "chain4", "rung236", "chain1", "round", ""]),
    json!(["conduct", "conduct1", "rung236", "chain4"]),
    json!(["chain", "chain5", "conduct1", "chain4", "w/fix1296", ""]),
    json!(["prompt", "prompt98", "conduct1", "chain5", "tuple[int, str]", "You fix #1296.", ""]),
    json!(["chain", "chain6", "conduct1", "chain4", "promise/grant-cancelled-reply", ""]),
    json!(["prompt", "prompt100", "conduct1", "chain6", "tuple[int, str]", "An item.", ""]),
  ];
  let acts = folded(facts);
  let got: Vec<(usize, String, String)> = tree(&acts, "chain1");
  let expected = [
    (0, "prompt1", "Open the life that died."),
    (0, "prompt24", "Fix it for each life."),
    (1, "prompt98", "w/fix1296"),
    (1, "prompt100", "promise/grant-cancelled-reply"),
  ];
  let expected: Vec<(usize, String, String)> =
    expected.into_iter().map(|(depth, id, name)| (depth, id.to_owned(), name.to_owned())).collect();
  assert_eq!(got, expected);
  // The chain of a worker answers its own thread, nested in none, under the label of its chain.
  assert_eq!(tree(&acts, "chain5"), vec![(0, "prompt98".to_owned(), "w/fix1296".to_owned())]);
}

#[test]
fn a_thread_whose_message_names_an_image_is_titled_with_the_sign_and_the_name_of_the_image() {
  let image = format!("![shot.png](furb-image://{}.png)", "a".repeat(64));
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["prompt", "prompt1", "operator", "chain1", "str", format!("What is {image}?"), ""]),
  ];
  let acts = folded(facts);
  assert_eq!(
    tree(&acts, "chain1"),
    vec![(0, "prompt1".to_owned(), "What is ▣ shot.png?".to_owned())]
  );
}

#[test]
fn the_first_thread_of_a_named_session_is_titled_by_its_own_message() {
  // The name of the session stands on its own row: the thread keeps the first line of its message.
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["rename_session", "rename_session1", "rung1", "chain1"]),
    json!(["done", "rename_session1", "rename_session1", "Release 0.4"]),
    json!([
      "prompt",
      "prompt1",
      "operator",
      "chain1",
      "str",
      "Explore this project, run its checks and tell me what fails.",
      ""
    ]),
  ];
  let acts = folded(facts);
  assert_eq!(
    tree(&acts, "chain1"),
    vec![(
      0,
      "prompt1".to_owned(),
      "Explore this project, run its checks and tell me what fails.".to_owned()
    )]
  );
}

/// The meaning that a window reads of the facts of a record: each act heard as the fold of the
/// record gives it, pauses and wakes found as the engine finds them.
fn held(facts: impl IntoIterator<Item = Value>) -> Held {
  let mut fold = Fold::default();
  let mut held = Held::default();
  for fact in facts {
    for act in fold.recorded(&fact) {
      held.heard(&act);
    }
    held.noted(&fact, fold.clock());
  }
  held
}

/// A prompt of the operator on the root.
fn asked(id: &str) -> Value {
  json!(["prompt", id, "operator", "chain1", "str", format!("{id} says"), ""])
}

/// The prompts of a tree, each with its agents.
fn shape(nodes: &[ThreadNode]) -> Vec<(String, Vec<String>)> {
  nodes
    .iter()
    .map(|node| {
      let agents = node.agents.iter().map(|one| one.thread.prompt.to_string()).collect();
      (node.thread.prompt.to_string(), agents)
    })
    .collect()
}

#[test]
fn a_question_and_a_notice_that_a_thread_made_for_the_operator_stand_in_it_with_the_questions_that_wait()
 {
  let got = held([
    json!(["chain", "chain1", "operator", "", "root", ""]),
    asked("prompt1"),
    json!(["rung", "rung1", "prompt1", "chain1", "x = 1", "", ""]),
    json!(["prompt", "prompt2", "rung1", "chain1", "bool", "Keep it?", "operator"]),
    json!(["started", "prompt2", "console"]),
    json!(["prompt", "prompt3", "rung1", "chain1", "None", "It is 14 lines.", "operator"]),
  ])
  .threads("chain1", None, 0);
  let [node] = got.threads.as_slice() else { panic!("{got:?}") };
  assert_eq!(texts(&node.thread.asked), names(&["prompt2", "prompt3"]));
  assert_eq!(texts(&node.thread.asks), names(&["prompt2"]));
  assert_eq!(node.state, State::Asks);
  assert_eq!(got.attention, Attention { asks: 1, failed: 0, paused: 0, unread: 0 });
}

#[test]
fn an_acknowledgment_that_a_chain_makes_is_a_message_of_the_thread_of_the_act_that_it_names() {
  let got = held([
    json!(["chain", "chain1", "operator", "", "root", ""]),
    asked("prompt1"),
    json!(["rung", "rung1", "prompt1", "chain1", "x = 1", "", ""]),
    json!(["prompt", "prompt2", "rung1", "chain1", "str", "Work.", ""]),
    json!(["done", "prompt2", "rung1", "worked"]),
    json!(["prompt", "prompt3", "chain1", "chain1", "None", "prompt2 done", ""]),
  ])
  .threads("chain1", None, 0);
  let messages: Vec<(String, Vec<String>)> = iter::once(&got.threads[0])
    .chain(&got.threads[0].agents)
    .map(|node| (node.thread.prompt.to_string(), texts(&node.thread.messages)))
    .collect();
  assert_eq!(
    messages,
    vec![("prompt1".to_owned(), names(&["prompt3"])), ("prompt2".to_owned(), Vec::new())]
  );
}

#[test]
fn the_agents_of_a_thread_nest_under_it_and_a_question_in_an_agent_makes_each_thread_over_it_ask() {
  let mut facts = vec![
    json!(["chain", "chain1", "operator", "", "root", ""]),
    asked("prompt1"),
    json!(["rung", "rung1", "prompt1", "chain1", "hire()", "", ""]),
  ];
  let agents: Vec<String> = (2..10).map(|n| format!("prompt{n}")).collect();
  for id in &agents {
    facts.push(json!(["prompt", id, "rung1", "chain1", "str", "Work.", ""]));
  }
  facts.extend([
    json!(["rung", "rung2", "prompt9", "chain1", "hire()", "", ""]),
    json!(["prompt", "prompt20", "rung2", "chain1", "str", "Work.", ""]),
    json!(["rung", "rung3", "prompt20", "chain1", "ask()", "", ""]),
    json!(["prompt", "prompt21", "rung3", "chain1", "bool", "Keep it?", "operator"]),
    json!(["started", "prompt21", "console"]),
    asked("prompt30"),
  ]);
  let got = held(facts).threads("chain1", None, 0);
  let tops = &got.threads;
  assert_eq!(
    shape(tops),
    vec![("prompt1".to_owned(), agents), ("prompt30".to_owned(), Vec::new())]
  );
  let last = &tops[0].agents[7];
  assert_eq!(shape(slice::from_ref(last)), vec![("prompt9".to_owned(), names(&["prompt20"]))]);
  assert_eq!([tops[0].state, last.state, tops[1].state], [State::Asks, State::Asks, State::Runs]);
  // The question rolls into the node over it, and the thread over it keeps its own state and asks.
  assert_eq!((tops[0].thread.asks.len(), tops[0].thread.state), (0, State::Runs));
  // A question counts once, in the thread where it waits.
  assert_eq!(got.attention, Attention { asks: 1, failed: 0, paused: 0, unread: 0 });
}

#[test]
fn a_failure_or_a_pause_concerns_the_operator_only_in_a_thread_that_he_started() {
  let error = json!({"is": "Refused", "args": ["no"]});
  let attention = |by: &str, last: Value| {
    held([
      json!(["chain", "chain1", "operator", "", "root", ""]),
      asked("prompt1"),
      json!(["rung", "rung1", "operator", "chain1", "x = 1", "", ""]),
      json!(["rung", "rung2", "prompt1", "chain1", "hire()", "", ""]),
      json!(["prompt", "prompt2", by, "chain1", "str", "Work.", ""]),
      last,
    ])
    .threads("chain1", None, 0)
    .attention
  };
  let failed = json!(["done", "prompt2", "", error]);
  let paused = json!(["pause", "prompt2", "operator", "held"]);
  // A thread that a word of the operator made concerns him when it fails or a pause holds it.
  assert_eq!(
    attention("rung1", failed.clone()),
    Attention { asks: 0, failed: 1, paused: 0, unread: 0 }
  );
  assert_eq!(
    attention("rung1", paused.clone()),
    Attention { asks: 0, failed: 0, paused: 1, unread: 0 }
  );
  // An agent that a ladder hired does not: its failure rolls into the thread that hired it.
  assert_eq!(attention("rung2", failed), Attention::default());
  assert_eq!(attention("rung2", paused), Attention::default());
}

#[test]
fn the_rail_holds_the_closed_threads_first_and_the_open_ones_last_each_by_its_last_message() {
  let facts = vec![
    json!(["chain", "chain1", "operator", "", "root", ""]),
    asked("prompt1"),
    asked("prompt2"),
    asked("prompt3"),
    asked("prompt4"),
    asked("prompt6"),
    json!(["rung", "rung1", "prompt6", "chain1", "hire()", "", ""]),
    json!(["prompt", "prompt7", "rung1", "chain1", "str", "Work.", ""]),
    json!(["prompt", "prompt8", "rung1", "chain1", "str", "Work.", ""]),
    json!(["rung", "rung2", "prompt7", "chain1", "ask()", "", ""]),
    json!(["prompt", "prompt10", "rung2", "chain1", "bool", "Keep it?", "operator"]),
    json!(["started", "prompt10", "console"]),
    json!(["prompt", "prompt9", "operator", "prompt3", "str", "More.", ""]),
    json!(["prompt", "prompt5", "operator", "prompt1", "str", "More.", ""]),
    json!(["done", "prompt5", "", "ok"]),
    json!(["done", "prompt1", "", "ok"]),
    json!(["done", "prompt2", "", "ok"]),
    json!(["done", "prompt6", "", "ok"]),
    json!(["done", "prompt8", "", "ok"]),
  ];
  let life = held(facts);
  let rail = life.rail(&[], None);
  // prompt1 had its last message after prompt2; prompt6 is over, and stands open while a question
  // waits in its agent prompt7; prompt3 had its last message after prompt4.
  let tops: Vec<&str> = rail.iter().map(|node| node.thread.prompt.as_ref()).collect();
  assert_eq!(tops, ["prompt2", "prompt1", "prompt4", "prompt6", "prompt3"]);
  assert_eq!(rail.iter().map(open).collect::<Vec<_>>(), [false, false, true, true, true]);
  assert_eq!(shape(&rail[3..4]), vec![("prompt6".to_owned(), names(&["prompt8", "prompt7"]))]);
  // The rail leaves out each chain that it names, and stands as it stood at a moment.
  assert_eq!(life.rail(&names(&["chain1"]), None), Vec::<ThreadNode>::new());
  let moments = life.moments(None);
  let early = life.rail(&[], moments.get(2).copied());
  assert_eq!(
    early.iter().map(|node| node.thread.prompt.as_ref()).collect::<Vec<_>>(),
    ["prompt1", "prompt2"]
  );
}

#[test]
fn an_open_thread_thinks_while_a_model_writes_a_word_for_it_and_else_runs() {
  let states = |more: Vec<Value>| {
    let mut facts = vec![
      json!(["chain", "chain1", "operator", "", "root", ""]),
      asked("prompt1"),
      json!(["rung", "rung1", "prompt1", "chain1", "", "", "claude"]),
    ];
    facts.extend(more);
    let acts = folded(facts);
    let rows: Rows<'_> = acts.iter().map(|act| (act.id.as_ref(), act)).collect();
    let on: Vec<&Act> = acts.iter().filter(|act| *act.chain == *"chain1").collect();
    chain_threads(&on, &rows).into_iter().map(|one| one.state).collect::<Vec<_>>()
  };
  // A model that writes the word of the rung of the thread thinks, as the session does.
  assert_eq!(
    states(vec![json!(["reply", "reply1", "rung1", "chain1", "claude"])]),
    [State::Thinks]
  );
  // A command that the word runs runs.
  let bash = json!(["bash", "bash1", "rung1", "chain1", "sleep 9", "", 120.0, null]);
  assert_eq!(states(vec![bash]), [State::Runs]);
}

#[test]
fn a_stall_that_the_watch_tells_and_the_naming_of_the_session_are_notices_and_no_threads() {
  // The facts of a record of the QA, scrubbed: the watch of the daemon tells a stall as a prompt
  // of None that it speaks itself, and the naming skill asks a name on a chain of its own.
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["rung", "rung12", "chain1", "chain1", "name_session()", "", ""]),
    json!(["name_session", "name_session1", "rung12", "chain1"]),
    json!(["prompt", "prompt1", "operator/uael", "chain1", "str", "Reply with pong.", ""]),
    json!(["chain", "chain2", "name_session1", "chain1", "naming", ""]),
    json!(["prompt", "prompt2", "name_session1", "chain2", "str", "Give a name.", ""]),
    json!(["prompt", "prompt5", "watch", "chain1", "None", "The chain chain1 had no change.", ""]),
    // A prompt of None that the operator sends on the chain, with no thread over it, is a thread
    // of his: a model answers it.
    json!(["prompt", "prompt6", "operator/uael", "chain1", "None", "Look at the logs.", ""]),
  ];
  let acts = folded(facts.clone());
  let (threads, asides) = listed(&acts, "chain1");
  assert_eq!(threads, names(&["prompt1", "prompt6"]));
  assert_eq!(asides, vec![("prompt5".to_owned(), Aside::Notice)]);
  assert_eq!(listed(&acts, "chain2"), (vec![], vec![("prompt2".to_owned(), Aside::Notice)]));
  let rail: Vec<String> =
    shape(&held(facts).rail(&[], None)).into_iter().map(|one| one.0).collect();
  assert!(rail.iter().all(|one| one == "prompt1" || one == "prompt6"), "{rail:?}");
  // A worker of a round that a word of the operator started on the root stays a thread of its
  // chain: only the act that names the session asks a notice.
  let round = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["rung", "rung3", "operator/uael", "chain1", "conduct()", "", ""]),
    json!(["chain", "chain4", "rung3", "chain1", "round", ""]),
    json!(["conduct", "conduct1", "rung3", "chain4"]),
    json!(["chain", "chain5", "conduct1", "chain4", "w/item", ""]),
    json!(["prompt", "prompt9", "conduct1", "chain5", "str", "You fix an item.", ""]),
  ];
  assert_eq!(listed(&folded(round), "chain5").0, names(&["prompt9"]));
}

#[test]
fn acts_told_out_of_order_still_read_in_the_order_they_began() {
  // A window that makes acts of its own may tell one that began before the last, and a read of
  // now still gives the threads in the order that the acts began, as when they are told in order.
  let acts = folded([
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["prompt", "prompt1", "operator", "chain1", "str", "First message.", ""]),
    json!(["prompt", "prompt2", "operator", "chain1", "str", "Second message.", ""]),
  ]);
  let mut told = Held::default();
  for act in &acts {
    told.heard(act);
  }
  let mut reversed = Held::default();
  for act in acts.iter().rev() {
    reversed.heard(act);
  }
  let one = serde_json::to_value(told.threads("chain1", None, 0)).unwrap();
  let other = serde_json::to_value(reversed.threads("chain1", None, 0)).unwrap();
  assert_eq!(one, other);
}

#[test]
fn a_read_of_a_life_told_out_of_order_takes_no_copy_of_its_acts() {
  // A life of the daemon holds some hundred thousand acts, and its host was told some of them out
  // of order: each read of its threads, its desk and its cards orders them, and a copy of each act
  // there held gigabytes for a moment. So the read of a life told out of order costs what the
  // read of the same life told in order costs, whatever its acts weigh. Each time is the least of
  // several runs, measured in this one run.
  let word = format!("x = '{}'", "x".repeat(1 << 17));
  let rungs =
    (1..=250).map(|n| json!(["rung", format!("rung{n}"), "operator", "chain2", word, "", ""]));
  let chains = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["prompt", "prompt1", "operator", "chain1", "str", "Fix the setup.", ""]),
    json!(["chain", "chain2", "operator", "", "worker", ""]),
  ];
  let acts = folded(chains.into_iter().chain(rungs));
  let mut told = Held::default();
  for act in &acts {
    told.heard(act);
  }
  let mut reversed = Held::default();
  for act in acts.iter().rev() {
    reversed.heard(act);
  }
  let least = |held: &Held| {
    let times = (0..7).map(|_| {
      let at = Instant::now();
      black_box((
        held.threads("chain1", None, 0),
        held.desk(&[]),
        held.cards(&Streamed::default()),
      ));
      at.elapsed()
    });
    times.min().unwrap_or_default()
  };
  let (ordered, unordered) = (least(&told), least(&reversed));
  assert!(unordered < ordered * 3, "{unordered:?} out of order against {ordered:?} in order");
}

#[test]
fn a_rung_of_the_operator_forks_a_worker_that_is_no_thread_and_no_unread_note() {
  // A command of a window runs its word as a rung of the operator on the chain, and the word can
  // fork a chain that asks a model: the prompt on that chain is the work of an agent, and no
  // conversation.
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["prompt", "prompt1", "operator", "chain1", "str", "Fix the setup.", ""]),
    json!(["rung", "rung5", "operator", "chain1", "w = prompt(list, on=chain('worker'))", "", ""]),
    json!(["chain", "chain2", "rung5", "chain1", "worker", ""]),
    json!(["prompt", "prompt2", "rung5", "chain2", "list[str]", "Choose what stays.", ""]),
  ];
  let acts = folded(facts);
  assert_eq!(listed(&acts, "chain2").0, Vec::<String>::new());
  assert_eq!(listed(&acts, "chain2").1, vec![("prompt2".to_owned(), Aside::Agent)]);
  assert_eq!(runs(&acts, "chain2", 0), Vec::<(Vec<String>, usize)>::new());
  assert_eq!(tree(&acts, "chain1"), vec![(0, "prompt1".to_owned(), "Fix the setup.".to_owned())]);
}

#[test]
fn a_question_to_the_operator_in_the_work_of_an_agent_is_a_thread_of_its_own_that_asks() {
  // An agent that a rung of the operator forked is no thread, so a question that its word asks the
  // operator stands as a thread of its own, at the top of the threads of the root.
  let got = held([
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["prompt", "prompt1", "operator", "chain1", "str", "Fix the setup.", ""]),
    json!(["rung", "rung5", "operator", "chain1", "w = prompt(str, on=chain('logo'))", "", ""]),
    json!(["chain", "chain2", "rung5", "chain1", "logo", ""]),
    json!(["prompt", "prompt2", "rung5", "chain2", "str", "Draw a logo.", ""]),
    json!(["rung", "rung6", "prompt2", "chain2", "ask()", "", ""]),
    json!(["prompt", "prompt3", "rung6", "chain2", "str", "Which mark?", "operator"]),
    json!(["started", "prompt3", "console"]),
  ])
  .threads("chain1", None, 0);
  assert_eq!(
    shape(&got.threads),
    vec![("prompt1".to_owned(), Vec::new()), ("prompt3".to_owned(), Vec::new())]
  );
  assert_eq!(got.threads[1].state, State::Asks);
  assert_eq!(got.attention, Attention { asks: 1, failed: 0, paused: 0, unread: 0 });
}

#[test]
fn a_thread_that_ended_unseen_concerns_the_operator_only_when_he_started_it() {
  let unread = |by: &str, seen: bool| {
    let mut facts = vec![
      json!(["chain", "chain1", "operator", "", "root", ""]),
      asked("prompt1"),
      json!(["rung", "rung1", "operator", "chain1", "x = 1", "", ""]),
      json!(["rung", "rung2", "prompt1", "chain1", "hire()", "", ""]),
      json!(["prompt", "prompt2", by, "chain1", "str", "Work.", ""]),
      json!(["done", "prompt2", "", "ok"]),
    ];
    if seen {
      facts.push(json!(["seen", "chain1", "operator"]));
    }
    held(facts).threads("chain1", None, 0).attention.unread
  };
  // A thread that a word of the operator made, ended after his seen, is unread until he sees it.
  assert_eq!(unread("rung1", false), 1);
  assert_eq!(unread("rung1", true), 0);
  // An agent that a ladder hired never marks the row.
  assert_eq!(unread("rung2", false), 0);
}

#[test]
fn the_seen_of_one_operator_does_not_clear_the_unread_mark_of_another() {
  let facts = vec![
    json!(["chain", "chain1", "operator", "", "root", ""]),
    asked("prompt1"),
    json!(["rung", "rung1", "operator", "chain1", "x = 1", "", ""]),
    json!(["prompt", "prompt2", "rung1", "chain1", "str", "Work.", ""]),
    json!(["done", "prompt2", "", "ok"]),
    json!(["seen", "chain1", "operator/ann"]),
  ];
  let got = held(facts);
  let unread = |operator: &str| {
    got.threads_as("chain1", None, Reader { site: operator, read: 0 }).attention.unread
  };
  // Ann read the chain, so it is no unread mark of hers, and Bob has not read it, so it stays his.
  assert_eq!(unread("operator/ann"), 0);
  assert_eq!(unread("operator/bob"), 1);
  // The same facts give the same marks on each read: the roll-up holds no order of a map.
  for _ in 0..20 {
    assert_eq!(unread("operator/ann"), 0);
    assert_eq!(unread("operator/bob"), 1);
  }
}

#[test]
fn each_chain_stands_in_time_with_its_label_its_state_its_moments_and_who_asked_each_thread() {
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["prompt", "prompt1", "operator", "chain1", "str", "Fix the setup.", ""]),
    json!(["rung", "rung5", "operator", "chain1", "w = prompt(list, on=chain('worker'))", "", ""]),
    json!(["chain", "chain2", "rung5", "chain1", " worker ", ""]),
    json!(["prompt", "prompt2", "rung5", "chain2", "list[str]", "Choose what stays.", ""]),
    json!(["prompt", "prompt3", "operator", "prompt1", "str", "More.", ""]),
    json!(["done", "prompt1", "", "ok"]),
  ];
  let life = held(facts);
  let tracks = life.tracks();
  let began = |id: &str| life.shared(id).map_or(0, |act| act.began);
  let named: Vec<(&str, &str)> =
    tracks.iter().map(|one| (one.chain.as_ref(), one.label.as_str())).collect();
  assert_eq!(named, [("chain1", "root"), ("chain2", "worker")]);
  // A message to a thread starts no thread of its own. A prompt that the word of the root asked
  // names the root, which a window draws as a link between the two tracks.
  let ended = life.shared("prompt1").and_then(|act| act.ended);
  assert!(ended.is_some());
  let first = Began {
    prompt: "prompt1".into(),
    at: began("prompt1"),
    by: None,
    ended,
    says: "Fix the setup.".to_owned(),
  };
  let asked = Began {
    prompt: "prompt2".into(),
    at: began("prompt2"),
    by: Some("chain1".into()),
    ended: None,
    says: "Choose what stays.".to_owned(),
  };
  let threads: Vec<Vec<Began>> = tracks.iter().map(|one| one.threads.clone()).collect();
  assert_eq!(threads, [vec![first], vec![asked]]);
  assert_eq!(tracks[1].moments, [began("prompt2")]);
  assert_eq!((tracks[0].state, tracks[1].state), (State::Delegates, State::Runs));
}

#[test]
fn a_thread_ends_as_its_last_message_ended_and_a_message_that_he_took_back_says_nothing_of_it() {
  let cancelled = json!({"is": "CancelledError", "args": []});
  let state = |after: &[Value]| {
    let facts = [
      json!(["chain", "chain1", "operator", "", "root", ""]),
      asked("prompt1"),
      json!(["cancel", "prompt1", "operator", null]),
      json!(["done", "prompt1", "operator", cancelled.clone()]),
    ];
    let got = held(facts.into_iter().chain(after.iter().cloned())).threads("chain1", None, 0);
    got.threads[0].state
  };
  let more = json!(["prompt", "prompt2", "operator", "prompt1", "str", "Then rebase.", ""]);
  // A stop ends the thread.
  assert_eq!(state(&[]), State::Cancelled);
  // A message that the model closed after the stop ends it as done.
  assert_eq!(state(&[more.clone(), json!(["done", "prompt2", "rung1", "rebased"])]), State::Done);
  // A message that he took back leaves the thread as the stop left it.
  let back = [more, json!(["cancel", "prompt2", "operator", null])];
  let back = [&back[..], &[json!(["done", "prompt2", "operator", cancelled.clone()])]].concat();
  assert_eq!(state(&back), State::Cancelled);
}
