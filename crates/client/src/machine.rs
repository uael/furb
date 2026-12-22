//! What each machine told a client: its login, its cards and the records that it lists, and the
//! order of the cards of every machine in one list.

use furb_wire::{
  FollowUp, Name, Part, ProtocolError, Standing,
  card::Skill,
  protocol::{Answer, Card, Files, Frame, Listed, Model, PROTOCOL, Present, Project, Role, Verb},
};
use std::collections::HashMap;

use serde::{Deserialize, Serialize};

use crate::{Client, Limited, Seen, outbox::FIRST};

/// What a client hears of a machine: a frame of its daemon, or why the connection ended.
pub type Heard = Result<Frame, String>;

/// A card among those of each machine: its machine, its record and its prompt.
pub type Key = (usize, String, String);

/// Where the connection to a machine stands: the client dials it, its daemon gave its cards, or
/// the connection ended, with why.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub enum Link {
  #[default]
  Dialing,
  Listed,
  Lost(String),
}

/// What one machine told the client, which a client may keep for its next first frame: the name
/// of the machine, the login of the operator there, its cards, and the second at which it last
/// told them.
#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct Told {
  pub name: String,
  #[serde(default)]
  pub login: String,
  /// The home folder of the user of the machine, from the welcome of its daemon.
  #[serde(default)]
  pub home: Option<String>,
  #[serde(default)]
  pub heard: u64,
  #[serde(default)]
  pub cards: Vec<Card>,
  #[serde(skip)]
  pub link: Link,
  /// The protocol of the daemon of the machine, from its welcome, or from its refusal of the hello
  /// of the client, which names it.
  #[serde(skip)]
  pub protocol: Option<u32>,
  /// The role of the login of the operator on the machine, from the welcome of its daemon and from
  /// each change of the access list: a login that only reads sees each session live and says
  /// nothing to it.
  #[serde(skip)]
  pub role: Option<Role>,
  /// The records of the machine, as it last listed them.
  #[serde(skip)]
  pub lives: Vec<Listed>,
  /// The models that the catalog of the machine offers, the default actor first, once it gave
  /// them.
  #[serde(skip)]
  pub models: Option<Vec<Model>>,
  /// Why the catalog of the machine gave no models when the client last asked it, until the client
  /// asks it again.
  #[serde(skip)]
  pub unlisted: Option<String>,
  /// The projects of the machine, the one used last first, as it last gave them.
  #[serde(skip)]
  pub projects: Vec<Project>,
  /// The files of each folder that a mention of the input looked in, as the machine last gave them.
  #[serde(skip)]
  pub files: HashMap<String, Files>,
  /// The skills of each life, or of the folder of a new session, as the machine last gave them.
  #[serde(skip)]
  pub skills: HashMap<String, Vec<Skill>>,
  /// The changes of the checkout of git of each folder that the client asked, by that folder.
  #[serde(skip)]
  pub changes: HashMap<String, Seen>,
  /// The accounts of the claude command line of each folder that the client asked, by that folder.
  #[serde(skip)]
  pub limited: HashMap<String, Limited>,
  /// The skills attached to each life that the client holds, which serve its views, by its record.
  #[serde(skip)]
  pub served: HashMap<String, Vec<String>>,
  /// Each operator whose window holds a life, by its record, as the machine last pushed it.
  #[serde(skip)]
  pub presence: HashMap<String, Vec<Present>>,
  /// The follow-ups that wait on each chain of each life, by its record, then by its chain, as
  /// the machine last pushed them.
  #[serde(skip)]
  pub queued: HashMap<String, HashMap<String, Vec<FollowUp>>>,
}

impl Told {
  /// The folder of the sessions with no project of the machine, once it gave its projects.
  pub fn detached(&self) -> Option<&str> {
    self.projects.iter().find(|one| one.detached).map(|one| one.folder.as_str())
  }
}

/// What a frame changed of what a machine told: its cards or its login, nothing that the list
/// shows, or the connection, which ended, with why.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Listing {
  Changed,
  Same,
  Lost(String),
}

impl Client {
  /// Why a machine takes no request now: the client dials it again until it answers.
  pub fn away(&self, at: usize) -> Option<String> {
    let told = self.machines.get(at)?;
    matches!(told.link, Link::Lost(_))
      .then(|| format!("{} is away, so nothing went. furb dials it until it answers.", told.name))
  }

  /// Why a machine takes no verb of the operator at this moment: the client dials it, for the first
  /// time or again. None while it lists its cards.
  pub fn unheard(&self, at: usize) -> Option<String> {
    let told = self.machines.get(at)?;
    match told.link {
      Link::Listed => None,
      Link::Lost(_) => self.away(at),
      Link::Dialing => Some(format!("{} did not answer yet, so nothing went.", told.name)),
    }
  }

  /// Whether the window only reads on a machine.
  pub fn only_reads(&self, at: usize) -> bool {
    self.reads_on(at).is_some()
  }

  /// The place where the window only reads, as a person reads it, when it only reads on a machine:
  /// the first machine is this computer.
  pub fn reads_on(&self, at: usize) -> Option<&str> {
    let told = self.machines.get(at).filter(|told| told.role == Some(Role::Read))?;
    Some(if at == 0 { "this computer" } else { told.name.as_str() })
  }

  /// What one frame of a machine, or the end of its connection, changed of what the machine told,
  /// at the second `now`. A machine whose connection ended hears nothing until its daemon welcomes
  /// the client again, so the first cause of a loss stays.
  pub fn listed(&mut self, at: usize, heard: Heard, now: u64) -> Listing {
    if let Ok(frame) = &heard {
      self.spoke(at, frame);
      self.staled(at, frame);
      if self.viewed(at, frame) {
        return Listing::Changed;
      }
      if self.queued(at, frame) {
        return Listing::Changed;
      }
    }
    let Some(told) = self.machines.get_mut(at) else { return Listing::Same };
    let welcome = matches!(heard, Ok(Frame::Reply { answer: Answer::Welcome { .. }, .. }));
    if matches!(told.link, Link::Lost(_)) && !welcome {
      return Listing::Same;
    }
    match heard {
      Ok(Frame::Reply { answer: Answer::Welcome { peer, home, .. }, .. }) => {
        (told.login, told.role, told.home) = (peer.operator, Some(peer.role), home);
        (told.link, told.unlisted) = (Link::Dialing, None);
      }
      Ok(Frame::Reply { answer: Answer::Cards(cards), .. }) => {
        (told.cards, told.heard, told.link) = (cards, now, Link::Listed);
      }
      Ok(Frame::Cards { life, changed, gone }) => {
        let calls = |one: &Card| one.thread.needs(&told.login) || one.thread.unread(&told.login);
        for new in changed.iter().filter(|new| calls(new)) {
          let was = told
            .cards
            .iter()
            .find(|one| one.life == life && one.thread.prompt == new.thread.prompt);
          if !was.is_some_and(calls) {
            self.called.insert((at, life.clone(), new.thread.prompt.to_string()), self.moved);
          }
        }
        let stays = |one: &Card| {
          let told = |prompt: &Name| *prompt == one.thread.prompt;
          one.life != life
            || !(gone.iter().any(told) || changed.iter().any(|new| told(&new.thread.prompt)))
        };
        told.cards.retain(stays);
        told.cards.extend(changed);
        told.heard = now;
      }
      Ok(Frame::Presence { life, operators }) => drop(told.presence.insert(life, operators)),
      Ok(Frame::Granted { role }) => told.role = Some(role),
      // A refusal of a request that the client forgot, as the page of a thread that the operator
      // left, says nothing of the connection, which stands.
      Ok(Frame::Refused { id: Some(id), .. }) if id >= FIRST => return Listing::Same,
      Ok(Frame::Refused { why, .. }) | Err(why) => {
        told.link = Link::Lost(why.clone());
        return Listing::Lost(why);
      }
      // A frame that the list does not show.
      Ok(_) => return Listing::Same,
    }
    for (_, key, card) in self.settled.iter_mut().filter(|one| one.1.0 == at) {
      let told = |one: &&Card| one.life == key.1 && *one.thread.prompt == *key.2;
      if let Some(now) = self.machines.get(at).and_then(|one| one.cards.iter().rfind(told)) {
        card.clone_from(now);
      }
    }
    Listing::Changed
  }

  /// The protocol of the daemon of a machine that a frame names: its welcome speaks the one of the
  /// client, and its refusal of a hello of another one names its own.
  fn spoke(&mut self, at: usize, frame: &Frame) {
    let spoken = match frame {
      Frame::Reply { answer: Answer::Welcome { .. }, .. } => PROTOCOL,
      Frame::Refused { error: ProtocolError::Protocol { ours, .. }, .. } => *ours,
      _ => return,
    };
    if let Some(told) = self.machines.get_mut(at) {
      told.protocol = Some(spoken);
    }
  }

  /// The card of a thread, as its machine last told it.
  pub fn card(&self, key: &Key) -> Option<&Card> {
    let told = |one: &&Card| one.life == key.1 && *one.thread.prompt == *key.2;
    self.machines.get(key.0)?.cards.iter().find(told)
  }

  /// The wake of the pause that holds a thread, with its machine: it names what the pause named,
  /// the prompt or its whole chain. None while no pause holds the thread.
  pub fn wake(&self, key: &Key) -> Option<(usize, Verb)> {
    let Standing::Paused { of, .. } = &self.card(key)?.thread.standing else { return None };
    Some((key.0, Verb::Wake { life: key.1.clone(), act: of.clone() }))
  }

  /// The list settled: each card of each machine at its place, and the card of a thread that the
  /// client started, which its machine did not tell yet. A card ranks by its part, then by its
  /// title, then by its machine. The threads that work and that rest stand under their project, in
  /// that order, and a project stands by its first card, so the one at work comes first.
  pub fn settle(&mut self, untold: Option<&(usize, Card)>) {
    let told = self.machines.iter().enumerate();
    let told = told.flat_map(|(at, told)| told.cards.iter().map(move |card| (at, card)));
    let cards = told.chain(untold.map(|(at, card)| (*at, card))).map(|(at, card)| {
      let login = self.machines.get(at).map_or("", |one| one.login.as_str());
      (card.place(login), &card.thread.title, at, card)
    });
    let mut cards: Vec<_> = cards.collect();
    cards.sort_by(|one, other| (&one.0, one.1, one.2).cmp(&(&other.0, other.1, other.2)));
    let under = |((part, ..), _, at, card): &((Part, u8, i64), _, usize, &Card)| {
      matches!(part, Part::Working | Part::Resting).then(|| (*at, card.project.clone()))
    };
    let mut projects = Vec::new();
    for project in cards.iter().filter_map(under) {
      if !projects.contains(&project) {
        projects.push(project);
      }
    }
    cards.sort_by_cached_key(|one| match one.0.0 {
      Part::NeedsYou => 0,
      Part::Resolved => usize::MAX,
      _ => 1 + projects.iter().position(|of| Some(of) == under(one).as_ref()).unwrap_or_default(),
    });
    let keyed = |((part, ..), _, at, card): ((Part, u8, i64), _, usize, &Card)| {
      (part, (at, card.life.clone(), card.thread.prompt.to_string()), card.clone())
    };
    self.settled = cards.into_iter().map(keyed).collect();
  }
}
