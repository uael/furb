//! The law of speed of the watch: a look reads each act once, so a large life keeps its thread. The
//! suite of the host proves each stall that the watch tells, through the daemon, but what no door
//! makes: the stall of a chain that can answer its notice beside an act that stays open, and the
//! acts that a later watch hears at an open.

use std::{iter, sync::Arc, time, time::Duration};

use furb::view::{Act, Kind, Maker, Phase, State};
use serde_json::{Value, json};
use tokio::time::Instant;

use super::Quiet;
use crate::event::Event;

fn act(kind: &str, id: &str, chain: &str, words: &[Value]) -> Act {
  Act {
    kind: Kind::from(kind),
    id: id.into(),
    by: "".into(),
    maker: Maker::Engine,
    on: chain.into(),
    chain: chain.into(),
    words: words.to_vec().into(),
    phase: Phase::Started,
    operator: false,
    asking: false,
    taken: Vec::new(),
    pause: None,
    run: None,
    word: None,
    began: 0,
    ended: None,
    spend: None,
    closer: None,
    state: State::Idle,
  }
}

/// An act that another act or an ear made.
fn made(by: &str, act: Act) -> Act {
  Act { by: by.into(), ..act }
}

/// A rung on a chain, with a word that waits for a command.
fn waiting(chain: &str) -> Act {
  act("rung", "rung9", chain, &[json!("x = 1"), json!("bash1"), json!("")])
}

fn heard(quiet: &mut Quiet, act: Act) {
  quiet.heard(&Event::Act(Arc::new(act)));
}

fn quiet() -> Quiet {
  Quiet::new(Duration::from_secs(60))
}

/// The watch of a life of `n` chains, each with a rung that has a word and a reply.
fn watched(n: usize) -> Quiet {
  let mut quiet = quiet();
  for one in 0..n {
    let chain = format!("chain{one}");
    heard(
      &mut quiet,
      act("rung", &format!("rung{one}"), &chain, &[json!("x"), json!(""), json!("")]),
    );
    heard(&mut quiet, act("reply", &format!("reply{one}"), &chain, &[]));
  }
  quiet
}

/// The time of one look of the watch for when its next stall comes.
fn look(quiet: &Quiet) -> Duration {
  let at = time::Instant::now();
  assert!(quiet.due().is_some());
  at.elapsed()
}

#[test]
fn the_watch_reads_its_acts_once_for_each_look_so_a_large_life_keeps_its_thread() {
  let (small, large) = (watched(500), watched(4000));
  let small = (0..5).map(|_| look(&small)).min().unwrap();
  // Eight times the acts cost about eight times the time; a pass over each act for each act cost
  // about sixty four times. A busy machine takes the core from a look, which then lasts longer, so
  // one look within the bound proves the law.
  let until = time::Instant::now() + Duration::from_secs(10);
  let mut looks = iter::repeat_with(|| look(&large)).take_while(|_| time::Instant::now() < until);
  let within = looks.any(|took| took < small * 24);
  assert!(within, "500 chains: {small:?}, and each look at 4000 chains took 24 times that");
}

/// One act as the life tells it after a fact, in a phase and a state.
fn told(quiet: &mut Quiet, mut one: Act, phase: Phase, state: State) {
  (one.phase, one.state) = (phase, state);
  heard(quiet, one);
}

// No door makes this stall: a reply that stays open blocks its chain, which then cannot answer the
// notice, and an open ends each act that its life does not hold. So the test feeds the watch the
// events of a chain that answers the notice beside an act that stays open.
#[test]
fn a_chain_that_answered_the_notice_of_its_stall_is_told_no_more_while_nothing_new_comes() {
  let mut quiet = quiet();
  told(&mut quiet, act("chain", "chain2", "chain2", &[]), Phase::Started, State::Delegates);
  told(&mut quiet, act("reply", "reply9", "chain2", &[]), Phase::Started, State::Idle);
  let first = Instant::now() + Duration::from_mins(10);
  let stalls: Vec<_> = quiet.stalled(first).into_iter().filter(|one| one.chain.is_some()).collect();
  let [stall] = stalls.as_slice() else { panic!("one stall of chain2: {}", stalls.len()) };
  let notice = stall.notice.clone();
  // The life takes the notice as a prompt on the chain, whose model answers it.
  let said = |quiet: &mut Quiet, fact: Value| quiet.heard(&Event::Fact(fact));
  said(&mut quiet, json!(["prompt", "prompt5", "watch", "chain2", "None", notice, ""]));
  let words = [json!("None"), json!(notice), json!("")];
  let prompt = made("watch", act("prompt", "prompt5", "chain2", &words));
  told(&mut quiet, prompt.clone(), Phase::Started, State::Idle);
  said(&mut quiet, json!(["rung", "rung7", "prompt5", "chain2", "", "", "claude-cli:opus/high"]));
  told(&mut quiet, act("chain", "chain2", "chain2", &[]), Phase::Started, State::Thinks);
  let rung = made("prompt5", act("rung", "rung7", "chain2", &[json!(""), json!(""), json!("")]));
  told(&mut quiet, rung.clone(), Phase::Started, State::Idle);
  said(&mut quiet, json!(["reply", "reply10", "rung7", "chain2", "claude-cli:opus/high"]));
  let reply = made("rung7", act("reply", "reply10", "chain2", &[]));
  told(&mut quiet, reply.clone(), Phase::Started, State::Idle);
  told(&mut quiet, reply, Phase::Done(json!([]).into()), State::Idle);
  told(&mut quiet, rung, Phase::Done(Value::Null.into()), State::Idle);
  told(&mut quiet, prompt, Phase::Done(Value::Null.into()), State::Idle);
  told(&mut quiet, act("chain", "chain2", "chain2", &[]), Phase::Started, State::Delegates);
  let later = first + Duration::from_mins(20);
  let again: Vec<_> = quiet.stalled(later).into_iter().filter(|one| one.chain.is_some()).collect();
  assert!(again.is_empty(), "{:?}", again.iter().map(|one| &one.notice).collect::<Vec<_>>());
}

#[test]
fn a_later_watch_tells_no_stall_whose_notice_an_earlier_watch_said() {
  let later = Instant::now() + Duration::from_mins(10);
  let mut alone = quiet();
  heard(&mut alone, act("chain", "chain2", "chain2", &[]));
  heard(&mut alone, waiting("chain2"));
  let stalls = alone.stalled(later);
  let [stall] = stalls.as_slice() else { panic!("one stall of chain2: {}", stalls.len()) };
  let words = [json!("None"), json!(stall.notice), json!("")];
  let notice = made("watch", act("prompt", "prompt5", "chain2", &words));
  for phase in [Phase::Started, Phase::Done(Value::Null.into())] {
    let mut next = quiet();
    heard(&mut next, act("chain", "chain2", "chain2", &[]));
    heard(&mut next, waiting("chain2"));
    told(&mut next, notice.clone(), phase, State::Idle);
    assert_eq!(next.stalled(later).len(), 0, "the notice stands, so no other one comes");
  }
}

#[test]
fn an_act_of_a_chain_that_jumped_stalls_the_chain_that_it_went_on_as() {
  let mut quiet = quiet();
  heard(&mut quiet, act("chain", "chain2", "chain2", &[]));
  heard(&mut quiet, waiting("chain2"));
  heard(&mut quiet, act("chain", "chain3", "chain3", &[]));
  let jump = act("jump", "jump1", "chain2", &[]);
  told(&mut quiet, jump, Phase::Done(json!("chain3").into()), State::Idle);
  // A later fact of the act names the chain that it was made on.
  heard(&mut quiet, waiting("chain2"));
  let stalls = quiet.stalled(Instant::now() + Duration::from_mins(10));
  let [stall] = stalls.as_slice() else { panic!("one stall of chain3: {}", stalls.len()) };
  assert_eq!(stall.chain.as_deref(), Some("chain3"));
  let named: Vec<_> = stall.acts.iter().map(|one| (one.act.as_str(), one.chain.as_str())).collect();
  assert_eq!(named, [("rung9", "chain3")]);
}

#[test]
fn each_bound_runs_from_the_end_of_an_open() {
  let mut quiet = quiet();
  heard(&mut quiet, act("chain", "chain2", "chain2", &[]));
  heard(&mut quiet, waiting("chain2"));
  let stands = Instant::now() + Duration::from_mins(10);
  assert!(quiet.due().is_some_and(|due| due < stands), "the bound passes while the life opens");
  quiet.stood(stands);
  assert_eq!(quiet.due(), Some(stands + Duration::from_secs(60)));
}
