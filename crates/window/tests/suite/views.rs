//! The views that a word draws for the operator, on a real daemon: a prompt to him whose message
//! is a tree of elements, which the window draws in its slot, and whose answer is what a person or
//! a model did to one of its nodes.

#![cfg(test)]

use furb_host::protocol::Verb;
use furb_window::open;

use crate::{
  cards::{app, options, row, shows},
  daemon::{ANSWERS, DRAWS, Daemon, PATIENCE},
  input::told,
  thread::clicked,
};
#[cfg(unix)]
use crate::{input::sent, voice::parted};

/// The word that draws a view of a text and a button, on a chain of its own, as `v`.
const VIEW: &str = r#"import json
side = chain('views')
def drawn(said):
  text = {"id": "said", "node": "text", "runs": [{"text": said}]}
  clear = {"id": "clear", "node": "button", "label": "Clear"}
  tree = {"id": "todo", "node": "box", "axis": "column", "gap": 0, "border": True, "children": [text, clear]}
  return json.dumps({"view": 1, "slot": "footer", "tree": tree})
v = prompt(str, drawn("buy milk"), to=OPERATOR, on=side)"#;

#[test]
fn a_view_draws_in_the_footer_and_a_click_or_a_close_of_a_model_answers_its_prompt_alike() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("views.jsonl"), true);
  peer.said(&life, "keep my list");
  let run = |word: &str| Verb::Run { life: life.clone(), word: word.to_owned(), on: None };
  peer.ask(run(VIEW));
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  app.click(80, row(&app, "keep my list"));
  shows(&app, "buy milk");
  // A click answers the prompt of the view with the node that it pressed, which the word reads.
  clicked(&app, "Clear", 0, 0);
  let gone = app.wait_until(PATIENCE, || !app.text().contains("buy milk"));
  assert!(gone, "{}", app.text());
  peer.ask(run(
    "w = prompt(str, drawn('pressed ' + json.loads(peek(v))['node']), to=OPERATOR, on=side)",
  ));
  shows(&app, "pressed clear");
  // A model closes the prompt of a view with the same gesture, as the word of a model writes it.
  peer.ask(run(r#"close('{"node": "clear", "value": null}', w)"#));
  let gone = app.wait_until(PATIENCE, || !app.text().contains("pressed clear"));
  assert!(gone, "{}", app.text());
  peer
    .ask(run("prompt(str, drawn('closed ' + json.loads(peek(w))['node']), to=OPERATOR, on=side)"));
  shows(&app, "closed clear");
}

#[test]
fn a_view_that_the_word_of_a_thread_draws_is_no_question_of_that_thread() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("drawn.jsonl"), true);
  let prompt = Verb::Prompt {
    life,
    shape: "None".to_owned(),
    message: format!("keep a list {DRAWS}"),
    to: None,
    on: None,
  };
  peer.ask(prompt);
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  app.click(80, row(&app, "keep a list"));
  let shown = shows(&app, "buy milk");
  // The view stands in the footer, under the thread, and the thread asks nothing: no form of a
  // question, which names the model that asks, and no state of a question on its card.
  let (thread, view) = (shown.find("keep a list").unwrap(), shown.rfind("buy milk").unwrap());
  assert!(thread < view, "{shown}");
  assert!(!shown.contains("opus/high asks") && !shown.contains("⏎ answer"), "{shown}");
  let card = peer.card(|card| card.thread.title.contains("keep a list"));
  assert_ne!(serde_json::json!(card.thread.standing)["is"], "asks");
}

#[test]
fn a_message_after_a_pause_opens_a_new_life_whose_thread_and_view_go_on() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("paused.jsonl"), true);
  peer.said(&life, "keep my list");
  peer.ask(Verb::Run { life: life.clone(), word: VIEW.to_owned(), on: None });
  peer.left(&life);
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  app.click(80, row(&app, "keep my list"));
  shows(&app, "buy milk");
  app.press("ctrl+x");
  app.press("s");
  shows(&app, "Pause it");
  app.type_text("pause");
  app.press("enter");
  let ended = app.wait_until(PATIENCE, || !app.text().trim_start().starts_with('●'));
  assert!(ended, "{}", app.text());
  // The message opens a new life on the record, whose thread tells the answer of its model, and
  // the view of the record stands again.
  app.type_text(&format!("what is left {ANSWERS}"));
  app.press("enter");
  let shown = shows(&app, "The open takes");
  assert!(shown.trim_start().starts_with('●') && shown.contains("buy milk"), "{shown}");
}

#[test]
fn the_keys_reach_each_control_of_a_view_as_a_click_does() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("keys.jsonl"), true);
  peer.said(&life, "keep my list");
  peer.ask(Verb::Run { life: life.clone(), word: VIEW.to_owned(), on: None });
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  app.click(80, row(&app, "keep my list"));
  shows(&app, "buy milk");
  // The leader and V give the keys to the first control, and the row under the view says them.
  app.press("ctrl+x");
  app.press("v");
  shows(&app, "use · ");
  // Escape gives the keys back to the input, and Enter then uses the control that they reach.
  app.press("escape");
  let back = app.wait_until(PATIENCE, || !app.text().contains("use · "));
  assert!(back, "{}", app.text());
  app.press("ctrl+x");
  app.press("v");
  shows(&app, "use · ");
  app.press("enter");
  let gone = app.wait_until(PATIENCE, || !app.text().contains("buy milk"));
  assert!(gone, "{}", app.text());
  let run = |word: &str| Verb::Run { life: life.clone(), word: word.to_owned(), on: None };
  peer
    .ask(run("prompt(str, drawn('pressed ' + json.loads(peek(v))['node']), to=OPERATOR, on=side)"));
  shows(&app, "pressed clear");
}

/// The word that draws a view of a list with the button of its task and an input, as `v`.
const LISTED: &str = r#"import json
side = chain('views')
said = {"id": "said", "node": "text", "runs": [{"text": "buy milk"}]}
task = {"id": "task0", "node": "button", "label": "milk"}
add = {"id": "add", "node": "input", "value": "", "hint": "a task"}
tree = {"id": "todo", "node": "box", "axis": "column", "gap": 0, "border": True, "children": [said, task, add]}
v = prompt(str, json.dumps({"view": 1, "slot": "footer", "tree": tree}), to=OPERATOR, on=side)"#;

#[test]
fn a_message_of_the_main_input_goes_to_its_thread_and_never_to_a_view_in_the_footer() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("listed.jsonl"), true);
  peer.said(&life, "keep my list");
  peer.ask(Verb::Run { life: life.clone(), word: LISTED.to_owned(), on: None });
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  app.click(80, row(&app, "keep my list"));
  shows(&app, "buy milk");
  // Two messages of the main input reach the thread, and the view, which takes the keys only on
  // purpose, stands unanswered.
  for said in ["what is left", "and after that"] {
    app.type_text(said);
    app.press("enter");
    let reached =
      app.wait_until(PATIENCE, || told(&daemon, &sessions).iter().any(|one| one == said));
    assert!(
      reached,
      "{said:?} never reached the thread: {:?}\n{}",
      told(&daemon, &sessions),
      app.text()
    );
  }
  // With the keys on the controls of the view, his words and his Enter still go to the thread.
  app.press("ctrl+x");
  app.press("v");
  shows(&app, "back to the input");
  app.type_text("one more");
  app.press("enter");
  let reached =
    app.wait_until(PATIENCE, || told(&daemon, &sessions).iter().any(|one| one == "one more"));
  assert!(reached, "{:?}\n{}", told(&daemon, &sessions), app.text());
  // A click on the input of the view while he writes keeps his draft in the input.
  app.type_text("my draft");
  clicked(&app, "a task", 0, 0);
  shows(&app, "Send or clear your message first");
  assert!(app.text().contains("┃ my draft"), "{}", app.text());
  assert!(app.text().contains("buy milk"), "{}", app.text());
}

/// A window part of a kit that draws its view in the slot that each of its buttons names, that goes
/// back to the footer when the operator closes its overlay, and that lets him close its screen.
#[cfg(unix)]
const SLOTS: &str = r#"#!/bin/sh
n=0
button() { printf '{"id":"%s","node":"button","label":"%s"}' "$1" "$2"; }
draw() {
  n=$((n+1)) at=$1
  said="{\"id\":\"said\",\"node\":\"text\",\"runs\":[{\"text\":\"$2\"}]}"
  parts="$said,$(button over 'Put over'),$(button side 'Put aside'),$(button whole 'Put whole')"
  tree="{\"id\":\"root\",\"node\":\"box\",\"axis\":\"column\",\"gap\":0,\"border\":false,\"children\":[$parts]}"
  echo "{\"id\":$n,\"verb\":\"view.tree\",\"viewer\":\"$viewer\",\"slot\":{\"slot\":\"$at\"},\"version\":$n,\"tree\":$tree}"
}
while read -r line; do
  case $line in
    *'"frame":"view.mount"'*)
      viewer=$(printf '%s' "$line" | sed 's/.*"viewer":"\([^"]*\)".*/\1/')
      draw footer 'it stands in the footer' ;;
    *'"node":"over"'*) draw overlay 'it stands over the feed' ;;
    *'"node":"side"'*) draw sidebar 'it stands in the sidebar' ;;
    *'"node":"whole"'*) draw screen 'it stands for the feed' ;;
    *'"node":"root","kind":"cancel"'*) test $at = screen || draw footer 'it went back' ;;
  esac
done
"#;

/// The column where a text of the window starts.
#[cfg(unix)]
fn column(shown: &str, text: &str) -> usize {
  let found = shown.lines().find_map(|line| line.split_once(text));
  found.unwrap_or_else(|| panic!("no {text:?} in:\n{shown}")).0.chars().count()
}

#[cfg(unix)]
#[test]
fn a_kit_moves_its_view_by_the_slot_of_each_tree_and_he_closes_the_one_over_the_feed() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  parted(&app, &mut daemon, SLOTS);
  shows(&app, "it stands in the footer");
  sent(&app, &format!("keep my list {ANSWERS}"));
  shows(&app, "The open takes");
  // An overlay covers the end of the feed, and the keys reach its controls at once: down then
  // Enter use its second button, with no key that turns them to it first.
  clicked(&app, "Put over", 0, 0);
  let shown = shows(&app, "it stands over the feed");
  assert!(shown.contains("use · "), "{shown}");
  app.press("down");
  app.press("enter");
  // The sidebar holds the view at the right of the feed, and a click there presses its button.
  let shown = shows(&app, "it stands in the sidebar");
  assert!(column(&shown, "it stands in the sidebar") > column(&shown, "The open takes"), "{shown}");
  assert!(!shown.contains("it stands over the feed"), "{shown}");
  clicked(&app, "Put over", 0, 0);
  shows(&app, "it stands over the feed");
  // Escape gives the skill a cancel of the root of its tree, and the skill says where it goes.
  app.press("escape");
  let shown = shows(&app, "it went back");
  assert!(shown.contains("The open takes"), "{shown}");
  // A screen stands in place of the feed until he goes back, whatever its skill does then.
  clicked(&app, "Put whole", 0, 0);
  let shown = shows(&app, "it stands for the feed");
  assert!(!shown.contains("The open takes"), "{shown}");
  app.press("escape");
  let shown = shows(&app, "The open takes");
  assert!(!shown.contains("it stands for the feed"), "{shown}");
  // The key of the views shows again the view that he closed.
  app.press("ctrl+x");
  app.press("v");
  shows(&app, "it stands for the feed");
}
