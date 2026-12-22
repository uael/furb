//! The fold of a record with no engine, against the fold of a live life whose engine finds what a
//! pause and a wake cover.

use serde_json::{Value, json};

use std::collections::HashMap;

use furb::{
  engine,
  view::{Fold, Maker, Name, Pause, RunState, State},
};

/// A paused prompt, a rung born under its pause, and a later wake, with what the engine of the live
/// life finds for each fact: the acts that it covers, and the pause that holds a new act.
fn facts() -> Vec<(Value, Vec<&'static str>, Option<Pause>)> {
  let paused =
    Pause { of: "prompt1".to_owned(), by: "operator".to_owned(), why: Some(json!("held")) };
  vec![
    (json!(["chain", "chain1", "operator", "", "root", ""]), vec![], None),
    (json!(["prompt", "prompt1", "operator", "chain1", "int", "count", ""]), vec![], None),
    (json!(["pause", "prompt1", "operator", "held"]), vec!["prompt1"], None),
    (json!(["rung", "rung1", "prompt1", "chain1", "x = 1", "", ""]), vec![], Some(paused)),
    (json!(["bash", "bash1", "chain1", "chain1", "ls", "", 120.0, null]), vec![], None),
    (json!(["wake", "prompt1", "operator"]), vec!["prompt1", "rung1"], None),
  ]
}

#[test]
fn a_record_folds_each_pause_and_wake_and_each_act_born_under_a_pause_as_its_live_life_did() {
  let (mut live, mut recorded) = (Fold::default(), Fold::default());
  for (fact, covered, born) in facts() {
    let covered: Vec<Name> = covered.into_iter().map(Name::from).collect();
    let lived = live.hear(&fact, &covered, born);
    let read = recorded.recorded(&fact);
    assert_eq!(read, lived, "after {fact}");
  }
  let paused = |fold: &Fold, pausing| fold.open(pausing);
  assert_eq!(paused(&recorded, false), Vec::<Name>::new(), "the wake let each act go");
  let mut held = Fold::default();
  for (fact, _, _) in facts().into_iter().take(4) {
    held.recorded(&fact);
  }
  assert_eq!(
    held.open(false),
    [Name::from("prompt1"), Name::from("rung1")],
    "the pause holds the prompt and the rung born under it"
  );
}

#[test]
fn a_chain_whose_last_command_the_end_of_its_life_cut_rests_and_one_whose_command_failed_fails() {
  let state = |why: &str| {
    let mut fold = Fold::default();
    let facts = [
      json!(["chain", "chain1", "operator", "", "root", ""]),
      json!(["bash", "bash1", "operator", "chain1", "sleep 60", "", 120.0, null]),
      json!(["started", "bash1", "bash"]),
      json!(["done", "bash1", "bash", {"is": "Refused", "args": [why]}]),
    ];
    let moved = facts.iter().map(|fact| fold.recorded(fact)).last().unwrap_or_default();
    let of = |id: &str| moved.iter().find(|act| *act.id == *id).map(|act| act.state);
    (of("bash1"), of("chain1"))
  };
  let cut = "bash1 was interrupted: the life that ran it ended before it did";
  assert_eq!(state(cut), (Some(State::Done), Some(State::Idle)));
  assert_eq!(state("bash1 cannot start"), (Some(State::Failed), Some(State::Failed)));
}

#[test]
fn a_chain_with_a_source_takes_each_message_of_the_operator_that_its_prefix_carries() {
  let mut fold = Fold::default();
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["prompt", "prompt1", "operator", "chain1", "str", "first", ""]),
    json!(["prompt", "prompt2", "rung1", "chain1", "str", "a worker", ""]),
    json!(["prompt", "prompt3", "operator/tui", "chain1", "str", "second", ""]),
    json!(["chain", "chain2", "operator", "chain1", "branch", "chain1"]),
    json!([
      "prefix",
      "chain2",
      "chain2",
      [
        ["prompt", "prompt1", "operator", "chain1", "str", "first", ""],
        ["started", "prompt1", "chain1"],
        ["prompt", "prompt2", "rung1", "chain1", "str", "a worker", ""],
        ["prompt", "prompt3", "operator/tui", "chain1", "str", "second", ""],
        ["prompt", "prompt1", "operator", "chain1", "str", "first", ""]
      ]
    ]),
  ];
  let mut last = Vec::new();
  for fact in &facts {
    last = fold.recorded(fact);
  }
  let chain = last.iter().find(|act| *act.id == *"chain2").expect("the prefix moves its chain");
  assert_eq!(chain.taken, ["prompt1", "prompt3"], "each message of the operator, once, in order");
  assert!(last.iter().all(|act| *act.id != *"chain1"), "the source takes nothing: {last:?}");
}

#[test]
fn a_chain_with_a_source_takes_the_messages_of_the_operator_that_its_fact_names_with_no_prefix() {
  let mut fold = Fold::default();
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["prompt", "prompt1", "operator", "chain1", "str", "first", ""]),
    json!(["rung", "rung1", "prompt1", "chain1", "x = 1", "", ""]),
    json!(["prompt", "prompt2", "rung1", "chain1", "str", "a worker", ""]),
    json!(["prompt", "prompt3", "operator", "chain1", "str", "second", ""]),
    json!([
      "chain",
      "chain2",
      "rung1",
      "chain1",
      "branch",
      "chain1",
      ["prompt1", "rung1", "prompt2"]
    ]),
  ];
  let mut last = Vec::new();
  for fact in &facts {
    last = fold.recorded(fact);
  }
  let chain = last.iter().find(|act| *act.id == *"chain2").expect("the chain");
  assert_eq!(
    chain.taken,
    ["prompt1"],
    "the messages of the operator that the chain carries, as a record holds them"
  );
}

/// The cost of an answer as a float of many digits, and the bits of the float that Python `float()`
/// reads from the same text: the shapes of the costs of the record of a conductor, whose last digit
/// the fast path of `serde_json` reads wrong.
const COSTS: [(&str, u64); 8] = [
  ("0.10028040000000005", 0x3fb9_abf9_ee6e_0748),
  ("0.025178000000000006", 0x3f99_c842_fa50_9398),
  ("0.028432999999999986", 0x3f9d_1d8a_5482_3850),
  ("0.11862220000000001", 0x3fbe_5e06_4594_5ec8),
  ("0.18088700000000002", 0x3fc7_274e_22a2_c238),
  ("0.23607699999999998", 0x3fce_37c5_692b_3cc4),
  ("0.056088600000000044", 0x3fac_b7a5_1d5b_5aa0),
  ("0.12446639999999987", 0x3fbf_dd07_ad73_6b28),
];

#[test]
fn a_record_folds_the_cost_of_each_answer_as_the_float_that_python_reads_from_its_text() {
  let mut fold = Fold::default();
  for (n, (cost, bits)) in (1..).zip(COSTS) {
    let record = [
      format!(r#"["chain","chain{n}","operator","","root",""]"#),
      format!(r#"["reply","reply{n}","operator","chain{n}","m/high"]"#),
      format!(r#"["done","reply{n}","journal",["assistant","",[10,2,0,0,{cost}],[]]]"#),
    ];
    let mut moved = Vec::new();
    for line in record {
      moved = fold.recorded(&serde_json::from_str::<Value>(&line).expect("a fact"));
    }
    let spend = moved.iter().find_map(|act| act.spend.clone()).expect("the answer moves its chain");
    assert_eq!(spend.dollars.to_bits(), bits, "the cost {cost}");
  }
}

#[test]
fn each_act_names_the_role_of_its_maker_live_and_from_its_record_alike() {
  let roster = json!([["claude-cli:opus", ["low", "high"], 200_000], ["operator", ["uael"], 0]]);
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["stand", "stand1", "chain1", "chain1"]),
    json!(["done", "stand1", "journal", [roster, "/tmp", "claude-cli:opus/high"]]),
    json!(["rung", "rung1", "chain1", "chain1", "", "", "claude-cli:opus/high"]),
    json!(["bash", "bash1", "rung1", "chain1", "ls", "", 120.0, null]),
    json!(["rung", "rung2", "operator/uael", "chain1", "x = 1", "", ""]),
    json!(["rung", "rung3", "operator", "chain1", "y = 2", "", ""]),
    json!(["rung", "rung4", "operator/tui", "chain1", "z = 3", "", ""]),
    json!(["rung", "rung5", "extensions", "chain1", "w = 4", "", ""]),
    json!(["rung", "rung6", "chain1", "chain1", "stand()", "", "claude-cli:opus/high"]),
  ];
  let (mut live, mut recorded) = (Fold::default(), Fold::default());
  let (mut lived, mut read) = (HashMap::new(), HashMap::new());
  for fact in &facts {
    lived.extend(live.hear(fact, &[], None).into_iter().map(|act| (act.id, act.maker)));
    read.extend(recorded.recorded(fact).into_iter().map(|act| (act.id, act.maker)));
  }
  let opus = Maker::Model { model: "claude-cli:opus".to_owned(), effort: Some("high".to_owned()) };
  let want = [
    ("rung1", opus.clone()),
    ("bash1", opus),
    ("rung2", Maker::Member { operator: "uael".to_owned() }),
    ("rung3", Maker::Operator),
    ("rung4", Maker::Operator),
    ("rung5", Maker::Skill),
    ("rung6", Maker::Engine),
    ("chain1", Maker::Operator),
  ];
  for (id, role) in want {
    assert_eq!(lived.get(id), Some(&role), "{id} live");
    assert_eq!(read.get(id), Some(&role), "{id} from the record");
  }
}

#[test]
fn an_actor_names_its_model_and_its_effort_unless_the_roster_holds_its_whole_name() {
  let model = |model: &str, effort: Option<&str>| Maker::Model {
    model: model.to_owned(),
    effort: effort.map(str::to_owned),
  };
  let roster = json!([["claude-cli:org/high", ["low"], 200_000]]);
  let mut fold = Fold::default();
  for fact in [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["stand", "stand1", "chain1", "chain1"]),
    json!(["done", "stand1", "journal", [roster, "/tmp", "claude-cli:org/high"]]),
  ] {
    fold.recorded(&fact);
  }
  // The id of a model of a local server holds a slash, and the one parse of the catalog reads it.
  for (at, (actor, maker)) in [
    ("claude-cli:org/plain", model("claude-cli:org/plain", None)),
    ("claude-cli:org/plain/high", model("claude-cli:org/plain", Some("high"))),
    ("claude-cli:org/high", model("claude-cli:org/high", None)),
    ("local:org/qwen3", model("local:org/qwen3", None)),
    ("local:org/qwen3/low", model("local:org/qwen3", Some("low"))),
    ("", Maker::Engine),
  ]
  .into_iter()
  .enumerate()
  {
    let rung = format!("rung{at}");
    let made = fold.recorded(&json!(["rung", rung, "chain1", "chain1", "", "", actor]));
    let made = made.into_iter().find(|act| *act.id == *rung).map(|act| act.maker);
    assert_eq!(made, Some(maker), "{actor}");
  }
}

#[test]
fn the_account_in_the_sixth_item_of_a_usage_of_an_older_record_stands_in_the_spend_of_its_chain() {
  let mut fold = Fold::default();
  let usage = json!([10, 2, 0, 0, 0.5, "b"]);
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["rung", "rung1", "chain1", "chain1", "", "", "claude-cli:opus"]),
    json!(["reply", "reply1", "rung1", "chain1", "claude-cli:opus"]),
    json!(["done", "reply1", "journal", ["assistant", "x = 1", usage, []]]),
  ];
  let mut spends = HashMap::new();
  for fact in &facts {
    for act in fold.recorded(fact) {
      spends.insert(act.id, act.spend);
    }
  }
  for id in ["chain1", "rung1"] {
    let spend = spends.get(id).cloned().flatten().expect("a spend");
    assert_eq!(spend.account.as_deref(), Some("b"), "{id}");
  }
}

#[test]
fn the_account_that_a_fact_names_stands_in_the_spend_of_its_rung_and_its_chain() {
  let mut fold = Fold::default();
  let usage = json!([10, 2, 0, 0, 0.5]);
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["rung", "rung1", "chain1", "chain1", "", "", "claude-cli:opus"]),
    json!(["reply", "reply1", "rung1", "chain1", "claude-cli:opus"]),
    json!(["account", "reply1", "claude-cli", "b"]),
    json!(["done", "reply1", "journal", ["assistant", "x = 1", usage, []]]),
  ];
  let mut spends = HashMap::new();
  for fact in &facts {
    for act in fold.recorded(fact) {
      spends.insert(act.id, act.spend);
    }
  }
  for id in ["chain1", "rung1"] {
    let spend = spends.get(id).cloned().flatten().expect("a spend");
    assert_eq!(spend.account.as_deref(), Some("b"), "{id}");
    assert!((spend.dollars - 0.5).abs() < 1e-9, "{id}");
  }
  // The next answer names no account, so the spend names none: it is the account of the last
  // answer.
  let more = [
    json!(["reply", "reply2", "rung1", "chain1", "codex:gpt"]),
    json!(["done", "reply2", "journal", ["assistant", "x = 2", [1, 1, 0, 0, 0.1], []]]),
  ];
  for fact in &more {
    for act in fold.recorded(fact) {
      spends.insert(act.id, act.spend);
    }
  }
  let last = spends.get("chain1").cloned().flatten().expect("a spend");
  assert_eq!(last.account, None);
}

#[test]
fn the_spend_counts_apart_the_dollars_of_a_reply_that_a_subscription_paid() {
  let mut fold = Fold::default();
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["rung", "rung1", "chain1", "chain1", "", "", "claude-cli:opus"]),
    json!(["reply", "reply1", "rung1", "chain1", "claude-cli:opus"]),
    json!(["subscription", "reply1", "claude-cli"]),
    json!(["done", "reply1", "journal", ["assistant", "x = 1", [10, 2, 0, 0, 0.5], []]]),
    json!(["reply", "reply2", "rung1", "chain1", "anthropic:opus"]),
    json!(["done", "reply2", "journal", ["assistant", "x = 2", [10, 2, 0, 0, 0.25], []]]),
  ];
  let mut spends = HashMap::new();
  for fact in &facts {
    for act in fold.recorded(fact) {
      spends.insert(act.id, act.spend);
    }
  }
  for id in ["chain1", "rung1"] {
    let spend = spends.get(id).cloned().flatten().expect("a spend");
    assert_eq!((spend.dollars, spend.unbilled), (0.75, 0.5), "{id}");
  }
}

#[test]
fn a_checkpoint_makes_each_act_that_it_carries_and_ends_each_act_that_it_ends() {
  let mut fold = Fold::default();
  let words = |all: Value| json!({"is": "tuple", "args": [all]});
  let data = json!({
    "schema": "2.0",
    "chains": [{"id": "chain1", "on": "", "label": "root", "source": ""}],
    "acts": [
      {"kind": "prompt", "id": "prompt1", "on": "chain1", "words": words(json!(["str", "go", ""])), "value": "went"},
      {"kind": "prompt", "id": "prompt2", "on": "chain1", "shape": "None", "message": "more", "to": "", "held": ""},
    ],
  });
  // The fold holds prompt1 with no end, as a record whose log does not agree with it tells it.
  fold.recorded(&json!(["chain", "chain1", "operator", "", "root", ""]));
  fold.recorded(&json!(["prompt", "prompt1", "operator", "chain1", "str", "go", ""]));
  let moved = fold.recorded(&json!(["checkpoint", "chain1", "store", data]));
  let of = |id: &str| moved.iter().find(|act| *act.id == *id).cloned().unwrap();
  let (went, more) = (of("prompt1"), of("prompt2"));
  assert_eq!((went.by.as_ref(), went.value()), ("operator", Some(&json!("went"))));
  assert_eq!((more.by.as_ref(), more.chain.as_ref(), more.done()), ("journal", "chain1", false));
  assert_eq!(more.words.iter().collect::<Vec<_>>(), [&json!("None"), &json!("more"), &json!("")]);
  assert!(
    moved.iter().all(|act| *act.id != *"chain1" || *act.by == *"operator"),
    "it makes no act it holds"
  );
}

#[test]
fn a_start_that_the_world_tells_after_the_done_of_an_act_leaves_it_done() {
  let mut fold = Fold::default();
  let refused = json!({"is": "Refused", "args": ["nothing takes reply"]});
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["prompt", "prompt1", "operator", "chain1", "str", "are the lives stopped?", ""]),
    json!(["reply", "reply1", "rung1", "chain1", "claude-cli:opus/high"]),
    json!(["done", "reply1", "", refused]),
  ];
  for fact in &facts {
    fold.recorded(fact);
  }
  assert_eq!(fold.recorded(&json!(["started", "reply1", "provider"])), Vec::new());
}

#[test]
fn a_checkpoint_makes_each_act_that_it_carries_by_the_maker_that_it_names() {
  let mut fold = Fold::default();
  let data = json!({
    "chains": [{"id": "chain1", "by": "operator", "on": "", "label": "root", "source": ""}],
    "acts": [
      {"kind": "prompt", "id": "prompt1", "by": "operator", "on": "chain1", "words": ["str", "go", ""], "value": "went"},
      {"kind": "prompt", "id": "prompt2", "by": "rung4", "on": "chain1", "shape": "None", "message": "more", "to": "", "held": ""},
    ],
  });
  let moved = fold.recorded(&json!(["checkpoint", "chain1", "store", data]));
  let by = |id: &str| moved.iter().find(|act| *act.id == *id).map(|act| act.by.to_string());
  assert_eq!(
    (by("chain1"), by("prompt1"), by("prompt2")),
    (Some("operator".to_owned()), Some("operator".to_owned()), Some("rung4".to_owned()))
  );
}

#[test]
fn a_rung_told_done_with_no_run_ran_its_word() {
  let mut fold = Fold::default();
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["prompt", "prompt1", "operator", "chain1", "str", "go", ""]),
    json!(["rung", "rung1", "prompt1", "chain1", "", "", "claude-cli:opus/high"]),
  ];
  for fact in &facts {
    fold.recorded(fact);
  }
  // A birth tells the rung again as done, and not the run of its word, which its record holds.
  let moved = fold.recorded(&json!(["done", "rung1", "journal", null]));
  let rung = moved.iter().find(|act| *act.id == *"rung1").unwrap();
  assert_eq!(rung.run, Some(RunState::Done));
}

#[test]
fn a_checkpoint_ends_each_run_of_a_word_and_a_run_that_it_cut_did_not_fail() {
  let mut fold = Fold::default();
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["prompt", "prompt1", "operator", "chain1", "str", "go", ""]),
    json!(["rung", "rung1", "prompt1", "chain1", "", "", "claude-cli:opus/high"]),
    json!(["run", "run1", "chain1", "chain1", "rung1", "close('went')", ""]),
    json!(["rung", "rung2", "prompt1", "chain1", "", "", "claude-cli:opus/high"]),
    json!(["run", "run2", "chain1", "chain1", "rung2", "await wait(60)", ""]),
  ];
  for fact in &facts {
    fold.recorded(fact);
  }
  let data = json!({"chains": [{"id": "chain1", "on": "", "label": "root", "source": "", "cut": ["run2"]}], "acts": []});
  let moved = fold.recorded(&json!(["checkpoint", "chain1", "store", data]));
  let run = |id: &str| moved.iter().find(|act| *act.id == *id).and_then(|act| act.run.clone());
  assert_eq!((run("rung1"), run("rung2")), (Some(RunState::Done), Some(RunState::Done)));
  let cut = moved.iter().find(|act| *act.id == *"run2").and_then(|act| act.value().cloned());
  let why = "run2 was interrupted: the life that ran it ended before it did";
  assert_eq!(cut, Some(json!({"is": "Refused", "args": [why]})));
}

#[test]
fn a_checkpoint_ends_each_act_that_it_does_not_carry_so_no_view_holds_it_open() {
  let mut fold = Fold::default();
  let facts = [
    json!(["chain", "chain1", "operator", "", "root", ""]),
    json!(["prompt", "prompt1", "operator", "chain1", "str", "go", ""]),
    json!(["rung", "rung1", "prompt1", "chain1", "", "", "claude-cli:opus/high"]),
    json!(["reply", "reply1", "rung1", "chain1", "claude-cli:opus/high"]),
    json!(["rung", "rung2", "chain1", "chain1", "visual_sweep()", "", ""]),
    json!(["wait", "wait1", "rung2", "chain1", 60]),
  ];
  for fact in &facts {
    fold.recorded(fact);
  }
  let open = json!({"kind": "prompt", "id": "prompt1", "on": "chain1", "shape": "str", "message": "go", "to": "", "held": ""});
  let data = json!({"chains": [{"id": "chain1", "on": "", "label": "root", "source": "", "cut": []}], "acts": [open]});
  let moved = fold.recorded(&json!(["checkpoint", "chain1", "store", data]));
  let of = |id: &str| moved.iter().find(|act| *act.id == *id);
  let ended = |id: &str| matches!(of(id), Some(act) if act.done());
  assert!(ended("reply1") && ended("rung1") && ended("rung2") && ended("wait1"), "{moved:?}");
  assert!(!ended("prompt1") && !ended("chain1"), "it ends no act that it carries");
  let why = "reply1 was interrupted: the life that ran it ended before it did";
  assert_eq!(
    of("reply1").and_then(|act| act.value().cloned()),
    Some(json!({"is": "Refused", "args": [why]}))
  );
  assert_eq!(of("rung2").and_then(|act| act.run.clone()), Some(RunState::Done));
}

#[test]
fn the_wire_names_the_operator_as_the_engine_does() {
  assert_eq!(furb_wire::OPERATOR, engine::OPERATOR);
}

#[test]
fn two_long_values_with_their_fields_in_another_order_each_keep_their_own() {
  // The acts share each long value that is the same, and a window shows its fields in their order.
  let long = "z".repeat(100);
  let mut fold = Fold::default();
  fold.recorded(&json!(["chain", "chain1", "operator", "", "root", ""]));
  for (n, value) in [json!({"a": long, "b": 1}), json!({"b": 1, "a": long})].iter().enumerate() {
    let id = format!("read{n}");
    fold.recorded(&json!(["read", id, "operator", "chain1", "a.txt"]));
    let moved = fold.recorded(&json!(["done", id, "world", value]));
    let told: Vec<String> = moved.iter().filter_map(|act| Some(act.value()?.to_string())).collect();
    assert_eq!(told, [value.to_string()]);
  }
}
