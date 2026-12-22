//! The views of the kits of a life: the skills that each machine says are attached to each life
//! that the client holds, the view of each that the client mounts for the life of the target of
//! its input, with the tree that its skill gave last, and what the operator does to a node, which
//! goes to that skill. The view of each other life ends, so a skill serves the views that show.

use std::{mem, process};

use furb_wire::{
  ProtocolError, Viewed,
  protocol::{Dispose, Effect, Frame, Gesture, Mount, Node, Shape, Slot, Tree, Verb, ViewEvent},
};
use serde_json::json;

use crate::{Aim, Asked, Client, Key};

/// A view that the client mounted: where it comes from, the skill that serves it, the viewer that
/// names it, and the tree that the skill gave last with its version and the slot that it names,
/// none until the skill gives one.
#[derive(Debug, Clone, PartialEq)]
pub struct View {
  pub origin: Origin,
  pub skill: String,
  pub viewer: String,
  pub slot: Slot,
  pub tree: Option<Node>,
  pub version: u64,
}

/// Where a view comes from: a skill that a machine serves to one of its lives, or the window part
/// of a kit of this machine, which the window starts and which follows no life, as
/// `furb::skill::parts` gives them.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Origin {
  Served { at: usize, life: String },
  Here,
}

impl View {
  /// The view that a word draws, by its prompt, which names it as a viewer names a mounted one.
  fn drawn(key: &Key, one: &Viewed) -> Self {
    let origin = Origin::Served { at: key.0, life: key.1.clone() };
    let (slot, tree) = (one.slot.clone(), Some(one.tree.clone()));
    Self { slot, tree, ..Self::mounted(origin, String::new(), one.prompt.clone()) }
  }

  /// A view as the client mounts it, before its skill gives a tree.
  fn mounted(origin: Origin, skill: String, viewer: String) -> Self {
    Self { origin, skill, viewer, slot: Slot::Footer, tree: None, version: 0 }
  }

  /// Whether a skill of the machine at `at` serves the view to the life `life`.
  fn serves(&self, at: usize, life: &str) -> bool {
    matches!(&self.origin, Origin::Served { at: by, life: to } if *by == at && to == life)
  }
}

/// A control of a view that the keys reach as a click does: a button, or an input with its value.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ViewControl {
  pub viewer: String,
  pub node: String,
  pub value: Option<String>,
}

/// The node of a view whose input the input of the client fills: its viewer and its id.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Filled {
  pub viewer: String,
  pub node: String,
}

impl Client {
  /// The views that show, each once its skill gave a tree, in the order that the client mounted
  /// them: each view of a window part of this machine and each one of the life of the target of
  /// the input; then each view that a word draws. A view that the operator closed shows no more.
  pub fn shown_views(&self) -> Vec<View> {
    let target = self.target_life();
    let mine = |one: &&View| {
      one.tree.is_some()
        && (one.origin == Origin::Here || target.is_some_and(|(at, life)| one.serves(at, life)))
    };
    let mounted = self.views.iter().filter(mine).cloned();
    let all = mounted.chain(self.drawn().map(|(key, one)| View::drawn(key, one)));
    all.filter(|one| !self.closed_views.contains(&one.viewer)).collect()
  }

  /// The view that shows in a slot that holds one: the last, which stands over each before it.
  pub fn view_in(&self, slot: &Slot) -> Option<View> {
    self.shown_views().into_iter().rfind(|one| one.slot == *slot)
  }

  /// The view that stands over the feed, whose controls the keys reach at once: an overlay, else a
  /// screen.
  pub fn view_over(&self) -> Option<View> {
    self.view_in(&Slot::Overlay).or_else(|| self.view_in(&Slot::Screen))
  }

  /// The view that stands over the feed closed, and its skill told so by the gesture `cancel` on
  /// the root of its tree: whether one stood there. It shows no more until its skill draws it in
  /// another slot or [`Client::aim_controls`] shows it again, so no kit holds the feed against
  /// the operator.
  pub fn close_view(&mut self) -> bool {
    let Some(View { viewer, tree: Some(tree), .. }) = self.view_over() else { return false };
    self.closed_views.insert(viewer.clone());
    self.aimed = None;
    self.gesture(ViewEvent { viewer, node: tree.id, kind: Gesture::Cancel, value: None });
    true
  }

  /// The views that the words of the session of the open thread draw, as prompts to the operator.
  fn drawn(&self) -> impl Iterator<Item = (&Key, &Viewed)> {
    let thread = self.thread.as_ref().map(|one| &one.thread);
    thread.into_iter().flat_map(|one| one.views.iter().map(|view| (&one.key, view)))
  }

  /// The controls that the keys reach, in the order that they draw: each button and each input
  /// that is not inert, of the view that stands over the feed, else of each view that shows.
  pub fn controls(&self) -> Vec<ViewControl> {
    let mut all = Vec::new();
    let over = self.view_over().map(|one| vec![one]);
    for view in over.unwrap_or_else(|| self.shown_views()) {
      let Some(tree) = &view.tree else { continue };
      each(tree, &mut |node| {
        let (viewer, id) = (view.viewer.clone(), node.id.clone());
        match &node.shape {
          Shape::Button { inert: false, .. } => {
            all.push(ViewControl { viewer, node: id, value: None });
          }
          Shape::Input { value, inert: false, .. } => {
            all.push(ViewControl { viewer, node: id, value: Some(value.clone()) });
          }
          _ => {}
        }
      });
    }
    all
  }

  /// The views that a machine served let go, once the connection to it ended: its daemon ends them
  /// with that connection, and tells the skills of each life again at the next one. The input that
  /// filled one keeps its text.
  pub fn unserved(&mut self, at: usize) {
    self.views.retain(|one| !matches!(one.origin, Origin::Served { at: by, .. } if by == at));
    self.filled.take_if(|one| !self.views.iter().any(|view| view.viewer == one.viewer));
    if let Some(told) = self.machines.get_mut(at) {
      told.served.clear();
    }
  }

  /// The viewer and the node that take a hold of the space bar: the first hold node that acts.
  pub fn hold_node(&self) -> Option<(String, String)> {
    let mut held = self.acting(|shape| matches!(shape, Shape::Hold { inert: false, .. }));
    held.next().map(|(viewer, node)| (viewer.to_owned(), node.id.clone()))
  }

  /// Each command node that acts, with its viewer, which a slash offers: of a name that two take,
  /// the first.
  pub fn view_commands(&self) -> impl Iterator<Item = (&str, &Node)> {
    self.acting(|shape| matches!(shape, Shape::Command { inert: false, .. }))
  }

  /// A message that names the command of a view by a slash, as a submit of the text after its
  /// name to that node alone: whether a command took it. A word of python and a command of the
  /// client name no command of a view.
  pub fn commanded(&mut self, text: &str) -> bool {
    let Some(rest) = text.strip_prefix('/').filter(|_| !self.draft.python) else { return false };
    let (name, value) = rest.split_once(char::is_whitespace).unwrap_or((rest, ""));
    if self.commands.iter().any(|one| one.name == name) {
      return false;
    }
    let named = |(_, node): &(&str, &Node)| matches!(&node.shape, Shape::Command { name: one, .. } if one == name);
    let Some((viewer, node)) = self.view_commands().find(named) else { return false };
    let (viewer, node) = (viewer.to_owned(), node.id.clone());
    let value = Some(value.trim().to_owned());
    self.gesture(ViewEvent { viewer, node, kind: Gesture::Submit, value });
    true
  }

  /// Each node that `wanted` takes, with its viewer, in a view that acts: a window part of this
  /// machine first, then a view that a skill serves to the life of the target. A view that a word
  /// draws answers its prompt at the first gesture, so it hears no hold and no command.
  fn acting(&self, wanted: impl Fn(&Shape) -> bool) -> impl Iterator<Item = (&str, &Node)> {
    let target = self.target_life();
    let parts = self.views.iter().filter(|one| one.origin == Origin::Here);
    let served = move |one: &&View| target.is_some_and(|(at, life)| one.serves(at, life));
    let views = parts.chain(self.views.iter().filter(served));
    let trees = views.filter_map(|view| Some((view.viewer.as_str(), view.tree.as_ref()?)));
    trees.flat_map(move |(viewer, tree)| {
      let mut found = Vec::new();
      each(tree, &mut |node| {
        if wanted(&node.shape) {
          found.push((viewer, node));
        }
      });
      found
    })
  }

  /// The control that the keys reach, while they reach one: the first of a view that stands over
  /// the feed until he moves, and none while the input of the client fills an input of a view.
  pub fn aimed_control(&self) -> Option<ViewControl> {
    let at = self.aimed.or_else(|| self.view_over().map(|_| 0));
    let at = at.filter(|_| self.filled.is_none())?;
    let mut controls = self.controls();
    let last = controls.len().checked_sub(1)?;
    Some(controls.swap_remove(at.min(last)))
  }

  /// The views that the operator closed shown again, or, with none, the keys turned to the first
  /// control of the views, or back to the input; whether a view shows again or they reach one.
  pub fn aim_controls(&mut self) -> bool {
    let shown = self.shown_views().len();
    self.closed_views.clear();
    if self.shown_views().len() > shown {
      self.aimed = None;
      return true;
    }
    self.aimed = if self.aimed.is_none() && !self.controls().is_empty() { Some(0) } else { None };
    self.aimed.is_some()
  }

  /// The keys moved to the control after, or before, the one that they reach, which stays at the
  /// first and at the last.
  pub fn step_control(&mut self, by: isize) {
    let last = self.controls().len().saturating_sub(1);
    self.aimed = Some(self.aimed.unwrap_or_default().saturating_add_signed(by).min(last));
  }

  /// What Enter does to the control that the keys reach: it presses a button, or turns the input
  /// of the client to an input, whose text Enter then gives it. The keys go back to the input, or
  /// stay where they are in a view that stands over the feed.
  pub fn use_control(&mut self) {
    let Some(ViewControl { viewer, node, value }) = self.aimed_control() else { return };
    self.aimed = self.aimed.filter(|_| self.view_over().is_some());
    match value {
      None => self.gesture(ViewEvent { viewer, node, kind: Gesture::Press, value: None }),
      Some(value) => self.fill(Some(Filled { viewer, node }), value),
    }
  }

  /// The life of the target of the input, on its machine: none for a new session.
  fn target_life(&self) -> Option<(usize, &str)> {
    match self.target() {
      Aim::Thread(key) => Some((key.0, &key.1)),
      Aim::Session(at, life) => Some((at, life)),
      Aim::New(..) => None,
    }
  }

  /// The verbs of the views that are due, each with its machine and what it asks: the mount of
  /// each skill of the life of the target that has no view, the end of each view of another life
  /// or of a skill that left, and what the operator did to a node.
  pub(crate) fn views_due(&mut self) -> Vec<(usize, Verb, Asked)> {
    // Most changes leave each view as it was and mount none, which costs no copy.
    if self.views.iter().all(|one| self.served_now(one, self.target_life()))
      && self.unmounted().is_none()
    {
      return mem::take(&mut self.gestures);
    }
    let target = self.target_life().map(|(at, life)| (at, life.to_owned()));
    let views = mem::take(&mut self.views);
    let (kept, gone): (Vec<View>, Vec<View>) = views.into_iter().partition(|one| {
      self.served_now(one, target.as_ref().map(|(at, life)| (*at, life.as_str())))
    });
    self.views = kept;
    // A view of a window part always stays, so each view that goes is one that a machine serves.
    let ended = |one: View| {
      let Origin::Served { at, .. } = one.origin else { return None };
      Some((at, Verb::ViewDispose(Dispose { viewer: one.viewer }), Asked::View))
    };
    let mut due: Vec<_> = gone.into_iter().filter_map(ended).collect();
    if let Some((at, life)) = target {
      let served = self.machines.get(at).and_then(|told| told.served.get(&life)).cloned();
      for skill in served.unwrap_or_default() {
        if self.views.iter().any(|one| one.serves(at, &life) && one.skill == skill) {
          continue;
        }
        let viewer = self.viewer();
        let mount = Mount { viewer: viewer.clone(), life: life.clone(), slot: Slot::Footer, skill };
        let origin = Origin::Served { at, life: life.clone() };
        self.views.push(View::mounted(origin, mount.skill.clone(), viewer));
        due.push((at, Verb::ViewMount(mount), Asked::View));
      }
    }
    due.append(&mut self.gestures);
    due
  }

  /// A skill that the life of the target serves and that no view of the client mounts.
  fn unmounted(&self) -> Option<&str> {
    let (at, life) = self.target_life()?;
    let served = self.machines.get(at)?.served.get(life)?;
    let mounted =
      |skill: &str| self.views.iter().any(|one| one.serves(at, life) && one.skill == skill);
    served.iter().map(String::as_str).find(|skill| !mounted(skill))
  }

  /// Whether a view stays: a view of a window part always, and a view that a machine serves while
  /// its life is the one of the target and its skill is still attached.
  fn served_now(&self, view: &View, target: Option<(usize, &str)>) -> bool {
    let Origin::Served { at: by, life: to } = &view.origin else { return true };
    let attached = self.machines.get(*by).and_then(|told| told.served.get(to));
    target.is_some_and(|(at, life)| view.serves(at, life))
      && attached.is_some_and(|skills| skills.contains(&view.skill))
  }

  /// A viewer that names one view of a daemon, among the views of each window of each machine, or
  /// one view of a window part.
  fn viewer(&mut self) -> String {
    self.next += 1;
    format!("{}.{}.{}", process::id(), self.now, self.next)
  }

  /// The view of the window part of a kit of this machine, mounted as the window starts the part:
  /// the frame that the window tells the part, which names its viewer and no life.
  pub fn mounted_here(&mut self, skill: String) -> Mount {
    let viewer = self.viewer();
    self.views.push(View::mounted(Origin::Here, skill.clone(), viewer.clone()));
    Mount { viewer, life: String::new(), slot: Slot::Footer, skill }
  }

  /// Why what the operator does to a view reaches no skill now: its machine takes no verb. None for
  /// the view of a window part, which stands on this machine.
  pub(crate) fn unheard_view(&self, viewer: &str) -> Option<String> {
    let drawn = self.drawn().find(|(_, one)| one.prompt == viewer).map(|(key, _)| key.0);
    let served = || match self.views.iter().find(|one| one.viewer == viewer)?.origin {
      Origin::Served { at, .. } => Some(at),
      Origin::Here => None,
    };
    self.unheard(drawn.or_else(served)?)
  }

  /// What the operator did to a node of a view, which goes to its skill, or which answers the
  /// prompt of a view that a word draws. A machine that takes nothing now gets nothing later, and
  /// the client says why, but for a view that he closes, which goes all the same.
  pub fn gesture(&mut self, event: ViewEvent) {
    if !matches!(event.kind, Gesture::Cancel)
      && let Some(why) = self.unheard_view(&event.viewer)
    {
      self.notice = Some(why);
      return;
    }
    let drawn =
      self.drawn().find(|(_, one)| one.prompt == event.viewer).map(|(key, _)| key.clone());
    if let Some((at, life, _)) = drawn {
      let gesture = json!({ "node": event.node, "value": event.value }).to_string();
      let verb = Verb::Answer { life, act: event.viewer, line: gesture };
      return self.gestures.push((at, verb, Asked::Answer));
    }
    let Some(view) = self.views.iter().find(|one| one.viewer == event.viewer) else { return };
    if let Origin::Served { at, .. } = view.origin {
      self.gestures.push((at, Verb::ViewEvent(event), Asked::View));
    } else {
      self.told_here.push((event.viewer.clone(), Frame::ViewEvent(event)));
    }
  }

  /// The ask of the turns of the chain of the open thread for the window part of a viewer, by the
  /// id of its request. Error: no thread is open, so no chain gives turns.
  pub fn turns_here(&self, viewer: String, id: u64) -> Result<(usize, Verb, Asked), String> {
    let Some(opened) = &self.thread else {
      return Err("No thread is open, so no chain gives its turns to a window part.".to_owned());
    };
    let (at, life, on) = opened.thread.key.clone();
    Ok((at, Verb::Turns { life, on: Some(on) }, Asked::Here(viewer, id)))
  }

  /// The answer of a machine to the ask of a window part, which the window tells the part under
  /// the id of its request. A refusal, or no answer, since the link ended, refuses the request.
  pub fn replied_here(&mut self, viewer: String, id: u64, heard: Option<Frame>) {
    let frame = match heard {
      Some(Frame::Reply { answer, .. }) => Frame::Reply { id, answer },
      Some(Frame::Refused { why, error, .. }) => Frame::Refused { id: Some(id), why, error },
      _ => Frame::refused(
        Some(id),
        ProtocolError::Refused { why: "The machine of the open thread gave no answer.".to_owned() },
      ),
    };
    self.told_here.push((viewer, frame));
  }

  /// The input of the client turned to fill an input node of a view, from the value that it holds
  /// now; or back to the target, with none. A draft of his stays his: the input turns to a view
  /// only while it is empty, and else says so.
  pub fn fill(&mut self, filled: Option<Filled>, value: String) {
    if filled.is_some() && !self.draft.text.trim().is_empty() {
      self.notice = Some("Send or clear your message first: then the input fills the view.".into());
      return;
    }
    if filled.is_some() {
      self.restore = Some(value);
    }
    self.filled = filled;
  }

  /// The text of the input given to the node that it fills, as a submit: whether it filled one.
  pub fn submit_fill(&mut self, text: &str) -> bool {
    let Some(Filled { viewer, node }) = self.filled.take() else { return false };
    self.gesture(ViewEvent { viewer, node, kind: Gesture::Submit, value: Some(text.to_owned()) });
    true
  }

  /// A frame of a machine about the views: the skills attached to a life, or a frame that
  /// [`Client::drew`] takes. Whether it was one.
  pub(crate) fn viewed(&mut self, at: usize, frame: &Frame) -> bool {
    let Frame::Served { life, skills } = frame else { return self.drew(frame) };
    if let Some(told) = self.machines.get_mut(at) {
      told.served.insert(life.clone(), skills.clone());
    }
    true
  }

  /// A frame of the skill of a view, which a machine or a window part says: the tree of the view,
  /// its end, or what the skill asks of the client. Whether it was one.
  pub fn drew(&mut self, frame: &Frame) -> bool {
    match frame {
      Frame::ViewTree(Tree { viewer, slot, version, tree }) => {
        let newer = |one: &&mut View| one.viewer == *viewer && one.version < *version;
        if let Some(view) = self.views.iter_mut().find(newer) {
          (view.version, view.tree) = (*version, Some(tree.clone()));
          if view.slot != *slot {
            view.slot = slot.clone();
            self.closed_views.remove(viewer);
            self.aimed = None;
          }
        }
      }
      Frame::ViewDispose(Dispose { viewer }) => {
        self.views.retain(|one| one.viewer != *viewer);
        self.closed_views.remove(viewer);
        if self.filled.as_ref().is_some_and(|one| one.viewer == *viewer) {
          self.filled = None;
        }
      }
      Frame::ViewEffect(told) => match &told.effect {
        Effect::Draft { text } => self.restore = Some(text.clone()),
        Effect::Notice { text } => self.notice = Some(text.clone()),
        Effect::Open { url } => match url.strip_prefix("settings://") {
          Some(kit) => self.configure = Some(kit.to_owned()),
          None => self.notice = Some(format!("The view asks to open {url}.")),
        },
        Effect::Spoken { .. } | Effect::Level { .. } => self.spoken.push(told.clone()),
      },
      _ => return false,
    }
    true
  }
}

/// Each node of a tree, in the order that it draws.
fn each<'a>(node: &'a Node, visit: &mut impl FnMut(&'a Node)) {
  visit(node);
  let nodes: Vec<&Node> = match &node.shape {
    Shape::Box { children: nodes, .. } | Shape::List { items: nodes } => nodes.iter().collect(),
    Shape::Table { rows, .. } => rows.iter().flatten().collect(),
    _ => Vec::new(),
  };
  for one in nodes {
    each(one, visit);
  }
}
