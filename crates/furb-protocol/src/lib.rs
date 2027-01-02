//! What a face and the daemon say to each other, and who may do what.
//!
//! One *daemon* serves all sessions of a person on a machine, through one socket. A *session* is one agent: one past, one log, one name,
//! one state. A *project* is a folder that holds sessions together. A *face* is whoever connects there: a terminal, a phone, or `furb say`.
//!
//! Each side writes one JSON object to a line. A face says a [`Line`], and the daemon says [`Told`]. The daemon answers each line once by
//! its key, with [`Told::Kept`], [`Told::Given`] or [`Told::Refused`]. All else comes by itself.
//!
//! A face that lost its link opens the session again after the last row that it has, reads what it missed before the state, and says again
//! each line that has no answer. A line counts once.
//!
//! A row is one thing that happened, and [`Did`] is what: somebody spoke, a call began, a program went on, a call ended. All rows of a
//! session stand in one line of numbers. A call is named by its kind and its row, as `bash12` or `reply40`, and each later row about it
//! bears that name. [`Row::cause`] joins what came of one event: a stop, and the end of each thing that ended with it.

use furb_machine::{At as _, files::room};
pub use furb_machine::{Fault, Result};

use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::{collections::{BTreeMap, BTreeSet}, env, fmt::{self, Display, Formatter}, fs::{self, File}, hash::{BuildHasher as _, RandomState}, io::{self, BufRead as _, BufReader, Read as _, Write as _}, iter, net::Shutdown, os::{fd::OwnedFd, unix::net::UnixStream}, path::{self, Path, PathBuf}, process::{self, Child, Output, Stdio}, sync::mpsc::{self, RecvTimeoutError, Sender}, thread::{self, JoinHandle}, time::{Duration, Instant}};

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Line {
  /// A name that the face makes for this line, by [`key`]. Said again, also hours later, it counts once, and the answer names it.
  pub key: String,
  /// The session that it is about, by its id or its name, or as `ID@MACHINE`, which waits for a machine that has not answered yet. It is empty
  /// where none is meant.
  #[serde(default, rename = "in")]
  pub session: String,
  /// The session whose agent says it, for `furb say` in a command of an agent. It has the rights of that agent.
  #[serde(default)]
  pub by: String,
  /// The folder from which a person says it, so that a name means a session of the project there.
  pub from: Option<PathBuf>,
  #[serde(flatten)]
  pub what: What,
}

/// What a face wants, and what [`Told::Given`] holds for it. [`What::takes`] says the right to each.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(tag = "do", rename_all = "snake_case")]
pub enum What {
  /// Follows a session: its state, the rows after `after` or else the last `most` and those before them back to where the first of their programs began,
  /// then all that comes. A face can follow several.
  Open {
    after: Option<i64>,
    #[serde(default)]
    most: usize,
  },
  /// It follows that session no longer, which then can rest.
  Close,
  /// The first line of a link: from here on it is another person, with his rights, his drafts and his name, and
  /// never the owner again. So a door that lets others in, as to a phone, passes on what he says as it is. After [`Told::Kept`] comes a
  /// second [`Told::Hello`], for him, and what came before is for no other eyes.
  As {
    who: String,
  },
  /// Gives a [`Page`] of the rows before one.
  Past {
    before: i64,
    most: usize,
    /// A row that has to be among them, however many that takes, for a jump to what [`What::Find`] gave.
    until: Option<i64>,
  },
  /// Gives a list of [`Spoken`], the newest first: what this person said in the project of the session.
  Sent {
    most: usize,
  },
  /// Brings the files of who asks to a session on another machine, as they stand, and gives their commit.
  Send,
  /// Gives the commit of all that stands in the folder of a session, and as `base` the one that its files came from.
  Commit,
  /// Does to a question or a program what a call of its maker does, by the key of the line that brought it, whatever name either has by
  /// now. It ends all that is done for that question alone. A key of which nothing is left changes nothing.
  Hold {
    of: String,
    /// `stop`, `pause` or `resume`.
    how: String,
  },
  /// Gives a [`Row`] with nothing left out.
  Whole {
    row: i64,
  },
  /// Gives a [`Page`] of the last rows before one that hold these words.
  Find {
    /// The words, in any case.
    text: String,
    before: Option<i64>,
    most: usize,
  },
  /// Gives a list of [`Part`]: all that the model read at its last request, in this order. The first, `furb`, holds the instructions
  /// and the engine. Right after a cut it is what stayed, with what each past begins with, since the next request sends that.
  Context {
    /// The number of the one part whose text is wanted. Without it each part comes with its size alone.
    part: Option<usize>,
    /// The row at which they are wanted, such as one of [`State::cuts`] for what stood before it. Without it those of now.
    upto: Option<i64>,
  },
  /// Says something to the agent. Words that begin with another one of its project, as `@judge stop that`, are for that one.
  Say {
    text: String,
    /// What they are about, as `src/log.rs:12` or `bash12`.
    #[serde(default)]
    about: String,
    /// Whether who says it looked for the names at its begin already, and says it to each.
    #[serde(default)]
    apart: bool,
  },
  /// Asks the agent, and gives its answer once it comes. A refusal is [`Told::Refused`].
  Ask {
    text: String,
    /// The type of the answer, as Python writes it: `str`, `bool`, `list[str]`.
    #[serde(rename = "type")]
    kind: String,
  },
  /// Answers a question that the agent asked of people.
  Answer {
    name: String,
    #[serde(default)]
    value: Value,
    /// Why nobody answers it, in place of a value.
    #[serde(default)]
    refused: String,
  },
  /// Runs a program in the agent, with no model between, and gives what it printed. One that raises or is stopped is refused with that. Each command that reaches an agent is one: `stop("bash12")`, `me.cwd = "src"`.
  Run {
    code: String,
    /// What a press of his does by it, in the words of that press.
    #[serde(default)]
    did: String,
    /// It goes on once the link that began it closes, and nobody gets what it prints.
    #[serde(default)]
    stays: bool,
  },
  /// Begins a session, and gives its [`Stands`].
  Begin {
    /// The folder in which it works, which says its project. With an empty one it gets a place of its own for its files, named `no-folder`.
    #[serde(default)]
    folder: PathBuf,
    /// Its name, or an empty one for a name that it gets by itself.
    #[serde(default)]
    name: String,
    /// Its model, or an empty one for that of the settings.
    #[serde(default)]
    model: String,
    /// The session of which it is a copy, with the row up to which it knows the past, or null for all of it.
    copy: Option<(String, Option<i64>)>,
    /// The files with which it begins on another machine, in a worktree of its own. The daemon of who asks says it.
    #[serde(default)]
    origin: Option<Origin>,
    /// Whether it gets a new folder of that repository for itself, on a branch of its own from the commit of `folder`. Without git it works in `folder`.
    #[serde(default)]
    tree: bool,
  },
  /// Takes the agent back to before a row. Its later rows stay readable, and the same with the row that this gives undoes it.
  Back {
    row: i64,
  },
  /// Gives the session another name. Its id stays.
  Name {
    name: String,
  },
  /// Ends the session: what runs in it stops, and it leaves the list of those that are open. A word to it opens it again.
  End {
    /// The command line that says it, with its folder and the programs above it, the nearest first.
    #[serde(default)]
    through: String,
  },
  /// Ends the session and puts its files into the trash of the system. With a `row`, only while nobody said or ran anything there behind it.
  Remove {
    #[serde(default)]
    row: Option<i64>,
  },
  /// Lists the [`Stands`] of a project, or of all without a folder. From here on each that changes comes by [`Told::Sessions`].
  Sessions {
    /// Any folder of that project.
    folder: Option<PathBuf>,
    #[serde(default)]
    ended: bool,
  },
  /// Gives at most 100 paths that a word can mean, the best first, each folder with a slash at its end.
  Paths {
    word: String,
    #[serde(default)]
    folders: bool,
  },
  /// Gives a file of any kind up to 4 MiB as [`Bytes`], as an image.
  Bytes {
    /// Its path, from the folder of the session.
    path: String,
    /// The SHA-256 of what the face has of it. When that still holds, the answer has no data.
    #[serde(default)]
    known: String,
  },
  /// Gives [`Settings`], for the session or, without one, for the person.
  Settings,
  /// Changes a setting in one of the four files, and gives the [`Setting`] as it is then. `trust` in the place of the project says
  /// yes to what its repository brings, as it stands now: before that nothing of it counts.
  Set {
    /// Its key, as `model` or `kits.git.on`.
    name: String,
    /// Its value, or null to take the line away.
    value: Value,
    place: Scope,
  },
  /// Gives the models that the providers have, as a list of [`Model`]. With a name only the names behind which that one leads to its model,
  /// itself first.
  Models {
    #[serde(default)]
    name: String,
  },
  /// Signs in at a provider, and gives in words how that ended. What he has to do meanwhile comes by [`Told::Signs`].
  Login {
    /// The service, as `codex` or `openrouter`, or one that a kit brings.
    service: String,
    /// The account, as the settings name it, or an empty one for the first there.
    #[serde(default)]
    name: String,
  },
  /// Begins a program of a kit on the machine of the session, for a window that runs on another one. It lasts as long as the link: each line that
  /// it writes comes by [`Told::Line`], [`What::Types`] gives it one, and its end is the answer, a refusal with the last line of its stderr.
  Program {
    kit: String,
    /// The name of a file of Python in the folder of the kit.
    file: String,
    #[serde(default)]
    words: Vec<String>,
  },
  /// Answers what a sign-in asks, or gives a program a line. It can be a key, so nobody keeps it, and behind a lost link it is not said again.
  Types {
    /// The key of the line that began it.
    of: String,
    /// What he typed, or an empty one, which shuts the stdin of the program.
    text: String,
  },
  /// Gives the list of each [`Person`] who has a right here.
  People,
  /// Changes what somebody may do.
  Allow {
    who: String,
    may: Option<May>,
    /// Whether it counts in the project of the session alone, or in each one.
    #[serde(default)]
    project: bool,
  },
  /// Calls a function of the `look.py` of a kit, with no agent and no row, and gives the JSON that it returns. It has 10 seconds.
  Look {
    kit: String,
    name: String,
    #[serde(default)]
    words: Vec<Value>,
  },
  /// Keeps something for this person, as a draft, what he pinned or a question that he put off. His other faces hear it by [`Told::Notes`].
  Note {
    /// Its name, as `draft.<session>`.
    name: String,
    value: Value,
  },
  /// Ends the daemon. The next face begins the newest one. What runs goes on.
  Restart,
  /// The face is there, and a person looks at it. Without a line for 35 seconds he counts as gone.
  Here,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Told {
  /// The first line of each link.
  Hello(Hello),
  /// How a session stands, whole at each change, after its rows.
  State(Box<State>),
  Rows(Page),
  /// More of what a call writes, while no row holds it.
  Grows {
    #[serde(rename = "in")]
    session: String,
    name: String,
    thinks: bool,
    /// How many bytes of it came before this text. When that is less than a face has, what it has is replaced from there, and when it is
    /// more, a command wrote faster than a face can read, and what came between stands in its end alone.
    from: u64,
    text: String,
  },
  /// Those sessions of the list that changed.
  Sessions(Vec<Stands>),
  /// The session with this id was removed, and leaves the list.
  Removed(String),
  /// What this person keeps, by name: all of it after [`Told::Hello`], then what changes. Null is what he forgot.
  Notes(BTreeMap<String, Value>),
  Settings(Box<Settings>),
  /// Who has a right here, after [`Told::Hello`] and at each change.
  People(Vec<Person>),
  /// The accounts of the providers, after [`Told::Hello`] and at each change.
  Accounts(Vec<Account>),
  /// What a program of this face wrote: JSON as it stands, and else a text.
  Line {
    /// The key of [`What::Program`].
    key: String,
    line: Value,
  },
  /// What a sign-in of this face wants next. [`What::Types`] answers what it asks.
  Signs {
    key: String,
    /// A page to open for the person, or an empty text.
    open: String,
    says: String,
    /// What he has to type, or an empty text.
    asks: String,
  },
  /// Each kit that is on, after [`Told::Hello`], and then each one that changed.
  /// Not as `kits`, or an open window of 0.5.0 loads what only a newer one can run.
  #[serde(rename = "kit_list")]
  Kits(Vec<Kit>),
  /// A newer build stands on the disk, by this name. [`What::Restart`] takes it.
  Newer(String),
  /// All that is wrong now with furb, and in the projects of the sessions that this face follows. The owner gets it whole after
  /// [`Told::Hello`] and at each change, so it is empty once all is right.
  Faults(Vec<Wrong>),
  /// One line for people on what happened once and belongs to no session, as that a call could not be stopped.
  Notice(String),
  /// The line holds, and no kill loses it.
  Kept {
    key: String,
    /// The row at which the session holds it, or 0.
    row: i64,
  },
  Given {
    key: String,
    value: Value,
  },
  /// The line changed nothing, or what it asks for cannot be given.
  Refused {
    key: String,
    why: String,
    /// What a program had printed when it raised or was stopped.
    #[serde(default)]
    printed: String,
  },
}

impl Told {
  pub fn refused(key: impl Into<String>, why: impl Into<String>) -> Self { Self::Refused { key: key.into(), why: why.into(), printed: String::new() } }
}

/// A repository of git as it stands on the machine of who asks, which brought it along.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct Origin {
  /// The session gets this id, and `refs/furb/in/<id>` holds the commit there.
  pub id: String,
  /// Its folder, from the home of its person, as `~/src/app`.
  pub top: String,
  /// Its remote `origin` and its branch, or empty texts.
  pub url: String,
  pub branch: String,
  /// What it stands on, or an empty text.
  pub head: String,
  /// All that stands in it, with what is not committed yet.
  pub commit: String,
  /// Whether a person began it by himself, so where its folder is new it works in that itself, as he does.
  #[serde(default)]
  pub his: bool,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct Hello {
  pub you: String,
  pub owner: bool,
  pub build: String,
  /// The folder of furb itself, with its kits, on the machine of the daemon.
  pub root: PathBuf,
  /// The home of the person there.
  pub home: PathBuf,
  /// What a path means there by `$FURB_HOME`.
  #[serde(default)]
  pub furb_home: PathBuf,
  pub now: f64,
  /// How many seconds its clock on the wall is ahead of UTC.
  pub zone: i32,
  /// Another one for each daemon, so one that reaches itself by a second name knows it.
  #[serde(default)]
  pub serves: String,
}

/// What a session does at this moment. The daemon says it, and no face works it out.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Does {
  /// Nothing, and it owes nothing.
  Rests,
  /// A model writes, or a program computes.
  Works,
  /// What runs outside has to end, or a time has to come, before it goes on.
  Waits,
  /// Its saved memory is gone, so its past plays again, and [`Stands::why`] says how far it is, as `40%`. Then it goes on as before.
  Opens,
  Asks,
  Paused,
  /// It cannot go on, and [`Stands::why`] says why.
  Halted,
  Ended,
}

/// What a folder has that its last commit does not.
#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct Git {
  /// Its branch, or the short name of its commit where it is on none.
  pub branch: String,
  /// How many files changed, new ones too.
  pub files: u64,
  /// How many lines came and went.
  pub added: u64,
  pub gone: u64,
  /// Whether its branch follows another one.
  #[serde(default)]
  pub upstream: bool,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Stands {
  /// Its id, which never changes and is the same on each machine.
  pub id: String,
  /// Its name, one alone in its worktree, with that of its machine behind an `@` where [`Self::at`] says one.
  pub name: String,
  /// The other machine of its person on which it lives, as the setting `machines` names it.
  #[serde(default, skip_serializing_if = "String::is_empty")]
  pub at: String,
  pub project: String,
  pub folder: PathBuf,
  /// The folder of its project, which bears its name. For each worktree of a repository it is the folder of the repository.
  pub top: PathBuf,
  /// Its worktree, where that is another folder, and its name stands with this one behind an `@` for who is elsewhere.
  #[serde(default)]
  pub tree: PathBuf,
  /// How a folder stands that furb made for new sessions, and none for any other. What runs or failed is said by the one that began it.
  #[serde(default, skip_serializing_if = "Option::is_none")]
  pub made: Option<Made>,
  /// None where no repository is, and until somebody was here to see it.
  #[serde(default, skip_serializing_if = "Option::is_none")]
  pub git: Option<Git>,
  /// Who began it: a person, or the id of a session.
  pub by: String,
  pub does: Does,
  /// Why it is halted, or on what it waits.
  #[serde(default)]
  pub why: String,
  /// Why its machine gives no answer, or an empty text where that only sleeps or is offline. It is halted then, and furb asks again by itself.
  #[serde(default, skip_serializing_if = "Option::is_none")]
  pub away: Option<String>,
  /// The session on whose answer it waits, as it named that one.
  #[serde(default)]
  pub on: String,
  /// When it goes on by itself, as a reply that waits for the limit of an account, or a program that sleeps.
  #[serde(default, skip_serializing_if = "Option::is_none")]
  pub until: Option<f64>,
  /// Since when it does that, in seconds since 1970, as each time here. Of a wait it is when the call or question began for which it waits.
  pub since: f64,
  /// When its work began, or at rest its last one, which lasted until [`Self::since`], less the time it was paused or waited for a person.
  #[serde(default)]
  pub began: f64,
  pub born: f64,
  pub last: f64,
  /// The first words that somebody said to it, for one with no name of its own: one line of 200 characters at most, as in [`Self::said`].
  #[serde(default)]
  pub first: String,
  /// What it said last to people, or they to it.
  pub said: Option<Spoken>,
  /// The oldest question on which it waits for a person.
  #[serde(default)]
  pub question: String,
  /// Its model with its effort, as `opus/high`.
  pub model: String,
  /// How many tokens its last request read.
  pub used: u64,
  pub cached: u64,
  /// How many of them it wrote into that cache.
  pub written: u64,
  /// Until when that past stays there with nobody at work, or 0 when nobody said so.
  pub lasts: f64,
  /// How many its model can read, or 0 when nobody said so.
  pub window: u64,
  /// What it cost since its birth, in dollars.
  pub cost: f64,
  /// How many tokens it read and wrote since then, for a model whose price nobody knows.
  #[serde(default)]
  pub tokens: u64,
}

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Made {
  #[default]
  Ready,
  /// The command of the setting `worktree` runs there.
  Runs,
  /// It failed or was stopped, and nobody said or ran anything there since.
  Failed,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct State {
  #[serde(flatten)]
  pub stands: Stands,
  pub cwd: PathBuf,
  /// Where that lies here, for one on another machine: a kit that asks there says `cwd`.
  #[serde(default)] pub lies: PathBuf,
  /// Each program and each call that is open, the oldest first.
  pub runs: Vec<Runs>,
  /// Each question that it asks of people and that is open, whole, the oldest first.
  pub asks: Vec<Asked>,
  /// The asks of others that it owes, each by the session that asked and its call, as `b030ed545fa6 ask31`: a name can change meanwhile.
  pub owes: Vec<String>,
  /// The names of what is paused, with an empty one for the agent.
  pub held: Vec<String>,
  /// When its next timer is due.
  pub clock: Option<f64>,
  pub commands: Vec<Command>,
  pub row: i64,
  /// The last row that a reply has read. What a person said after it still waits.
  pub read: i64,
  /// The rows of its own words and calls that another session has not read yet.
  pub unread: BTreeSet<i64>,
  /// The row of each [`Did::Cut`] and when it was, the last one once its agent began anew from it.
  pub cuts: Vec<(i64, f64)>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Spoken {
  pub who: String,
  /// The words, or their first line in what a session said last.
  pub text: String,
  pub at: f64,
  /// The id of the session in which he said it, and its row in the log there, where that is not told beside it.
  #[serde(rename = "in", default)]
  pub session: String,
  #[serde(default)] pub row: i64,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Asked {
  /// Its name, as `ask12`. [`What::Answer`] takes it.
  pub name: String,
  /// Whom it asks: `@people`, or one of them.
  pub to: String,
  pub text: String,
  pub at: f64,
  /// What an answer is, as data: `{"kind": "text"}`, `number`, `yes`, `{"kind": "one", "options": [{"value": v, "label": text}]}`, `many`,
  /// or `{"kind": "value", "type": text}` for any other type. A kit can add what its card draws, as weights, a preview or a time to answer.
  pub form: Value,
}

/// A command that a kit brings, or with no kit one that a person typed. A face sends it as [`What::Run`], as `name("word", last=3)`.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Command {
  pub name: String,
  pub kit: String,
  pub about: String,
  pub words: Vec<Word>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Word {
  pub name: String,
  /// Its type, as Python writes it, or an empty text.
  #[serde(default, rename = "type")]
  pub kind: String,
  pub choices: Vec<Value>,
  pub must: bool,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct Runs {
  pub name: String,
  pub by: String,
  pub since: f64,
  pub line: Option<u32>,
  /// Its command, its path, its question or its model, at most 200 characters.
  pub text: String,
  /// Whom an ask asks: `@people`, the name of a session, or an empty text.
  #[serde(default)]
  pub to: String,
  /// The seconds after which it is ended.
  pub limit: Option<f64>,
  /// How many seconds the same command took in the middle.
  pub usual: Option<f64>,
  /// Why a reply does not write yet, as that its account is at its limit.
  pub stuck: Option<Stuck>,
}

/// Something that is wrong until a person or time mends it.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Wrong {
  /// What it is about: `programs`, `python`, `path`, `disk`, `folder`, `paused`, `older`, `before`, `index`, `spare` or `setting`. A newer
  /// furb can know more.
  pub of: String,
  /// Whether work stands still by it.
  pub stops: bool,
  /// What it means for him, and what he can do.
  pub says: String,
  /// The words of the system, or an empty text.
  pub why: String,
}

impl Display for Wrong {
  fn fmt(&self, to: &mut Formatter<'_>) -> fmt::Result { to.write_str(format!("{}: {}", self.says, self.why).trim_end_matches(": ")) }
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Stuck {
  pub why: String,
  pub until: Option<f64>,
  /// Whether nothing is wrong yet, and it only waits: until other agents are done, or for a model that thinks without a word.
  pub turn: bool,
}

/// Some rows of a session, the oldest first.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Page {
  #[serde(rename = "in")]
  pub session: String,
  /// The rows. A page ends before 1 MB, but for all that came `after` a row.
  pub rows: Vec<Row>,
  /// Whether nothing stands before the first of them.
  pub first: bool,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Row {
  pub row: i64,
  pub at: f64,
  /// The row of the event from which it follows, or its own.
  pub cause: i64,
  #[serde(default)]
  pub key: String,
  /// What happened. A text in it over 8 kB is cut, that of an output at its begin and any other at its end.
  #[serde(flatten)]
  pub did: Did,
  /// How many bytes are left out. [`What::Whole`] gives them.
  pub left: u64,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(tag = "did", rename_all = "snake_case")]
pub enum Did {
  Said {
    /// A person as `@ada`, or the name of a session.
    who: String,
    /// The person for whom it is, as `@bob`, when no agent has to answer. So are words that begin with his name.
    #[serde(default)]
    to: String,
    #[serde(default)]
    about: String,
    text: String,
    /// The name by which the agent answers it, when it is an ask.
    #[serde(default)]
    ask: String,
  },
  /// A program, or a kit, began a call. Some are over at once: `say`, `answer`, `stop`, `pause`, `resume`.
  Call {
    name: String,
    /// Its kind, as `bash`, `read`, `write`, `ask`, `say`, `reply`, `run`, or one of a kit.
    kind: String,
    /// The program that began it, as `reply3`, or an empty text for the engine and a kit.
    by: String,
    line: Option<u32>,
    /// What it takes: of `bash` the command, stdin, timeout and folder, of `read` and `write` the path first, of `ask` whom, the type and
    /// the question, of `say` whom, about what and the words, of `reply` the model, and of `run` the program, who gave it and what his
    /// press did. One that a program of the agent began bears its text alone, since nobody else gave it.
    words: Vec<Value>,
  },
  /// The next part of a program.
  Wrote {
    name: String,
    /// The part. An empty one is the end.
    text: String,
  },
  /// Something that the agent reads of a program or a call.
  Told {
    /// The name of the program or the call, or who says it.
    name: String,
    text: String,
    /// Where it failed, when its program raised there.
    fault: Option<Failed>,
  },
  Ended {
    name: String,
    /// Why it failed, where no exit code says it.
    #[serde(default)]
    error: String,
    /// Whether its program hears it as a failure: it has an error, or a code that its program does not take.
    fails: bool,
    /// Who stopped it: a person, a session, or the program that did, as `reply12`.
    #[serde(default)]
    stopped: String,
    /// What it gave: a command its output, also when it failed or was stopped, a read the text in [`What::Whole`] alone, an ask the answer.
    value: Value,
    /// The exit code of a command, unless somebody or furb ended it.
    code: Option<i32>,
    /// How many lines a command wrote, a file has, or a write added.
    lines: u64,
    /// How many lines a write took away.
    gone: u64,
    /// How many tokens a reply read.
    read: u64,
    #[serde(default)]
    who: String,
  },
  /// The past was cut: what is asked from here on reads this text in place of what stood before.
  Cut {
    text: String,
    /// Whether a person began anew, so that nothing of before is in sight.
    clear: bool,
  },
  /// The agent went back to before a row. What stands from there up to here is out of its past.
  Back {
    to: i64,
  },
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Failed {
  pub line: Option<u32>,
  /// The error in one line, as `NameError: no x`.
  pub why: String,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Bytes {
  /// Its SHA-256 in hexadecimal digits.
  pub sha: String,
  /// Its bytes in base64, or null when the face has them.
  pub data: Option<String>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Part {
  /// Its name, as `program reply12` or `@ada`.
  pub name: String,
  /// Its size in bytes.
  pub size: u64,
  /// Its first line, at most 120 characters of it.
  pub head: String,
  #[serde(default)]
  pub text: String,
}

/// One of the four files of settings. A later one here counts before the ones above it, key by key.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Scope {
  /// `furb.toml` in the home of furb.
  Person,
  /// `.furb/furb.toml` in the project, which goes with its repository.
  Project,
  /// What is private of the project, beside the sessions.
  Private,
  Session,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Settings {
  #[serde(default, rename = "in")]
  pub session: String,
  pub keys: Vec<Setting>,
  /// His other machines, also those that no setting names.
  #[serde(default)]
  pub machines: Vec<String>,
  /// The script at the top of the project that could set up each new folder, while no file says so by `worktree`, or an empty text.
  #[serde(default)]
  pub script: String,
  /// Each line that counts as not there: the file, the line and why.
  pub wrong: Vec<(PathBuf, usize, String)>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Setting {
  pub key: String,
  pub title: String,
  pub value: Value,
  pub default: Value,
  pub about: String,
  /// Its type, as `text`, `number`, `yes or no`, `seconds`, `model`, `secret`, or its few values.
  #[serde(rename = "type")]
  pub kind: String,
  /// How a face calls some of its values, by the value.
  pub words: Value,
  /// What one row of a list holds, for a kind that begins with `list`: each field with its title and its type.
  pub fields: Value,
  /// The file and the line that give it, or null for the default.
  pub file: Option<(PathBuf, usize)>,
}

/// A model that a provider has, or a name that stands for one.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct Model {
  pub name: String,
  pub kit: String,
  /// How much it can think: `high`.
  pub efforts: Vec<String>,
  /// That of a name which says none, or an empty text.
  #[serde(default)]
  pub effort: String,
  pub window: u64,
  /// What it reads, as `image`, or null when nobody knows.
  #[serde(default, skip_serializing_if = "Option::is_none")]
  pub takes: Option<Vec<String>>,
  /// What a short name stands for now, as the exact one or a model with its effort, or an empty text.
  #[serde(default)]
  pub version: String,
  /// The account that would answer now.
  #[serde(default)]
  pub by: String,
  /// Dollars for a million tokens, new ones and those that it writes.
  #[serde(default, skip_serializing_if = "Option::is_none")]
  pub price: Option<(f64, f64)>,
  /// Why it cannot be asked now, or an empty text.
  #[serde(default)]
  pub why: String,
}

/// An account with a provider. They come in the order in which they serve.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Account {
  pub name: String,
  /// Its service, as `codex`.
  pub of: String,
  pub who: String,
  pub until: Option<f64>,
  pub kit: String,
  /// Each limit that it has: its name, the share that is used, from 0 to 1, and when it begins anew.
  pub limits: Vec<(String, f64, Option<f64>)>,
  /// When its service last said these limits.
  #[serde(default)]
  pub told: Option<f64>,
  /// The account above it that is the same subscription and shows the limits of both, or an empty text.
  #[serde(default)]
  pub twin: String,
  /// Why it cannot be used, or an empty text.
  #[serde(default)]
  pub why: String,
  #[serde(default)]
  pub said: String,
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Kit {
  pub name: String,
  pub title: String,
  pub about: String,
  pub on: bool,
  /// Its program for a window, or an empty text.
  #[serde(default)]
  pub window: String,
  /// Null once its folder is gone, and the kit with it.
  pub settings: Value,
  /// Where it lies on the machine of the daemon.
  pub folder: PathBuf,
}

/// What somebody may do. Each right holds those before it.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum May {
  Read,
  /// To say, ask and answer.
  Speak,
  /// To run a program, and so to do all that an agent can do on the machine.
  Command,
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Person {
  pub name: String,
  pub may: May,
  /// Whether he looks at a face now.
  pub here: bool,
  pub faces: u32,
  /// When he was here last, or 0.
  pub gone: f64,
}

impl What {
  /// The right that it takes, or none where the owner alone may do it, whatever right somebody else has.
  pub const fn takes(&self) -> Option<May> {
    match self {
      Self::Open { .. } | Self::Close | Self::Past { .. } | Self::Sent { .. } | Self::Whole { .. } | Self::Find { .. } | Self::Context { .. } | Self::Sessions { .. } | Self::Paths { .. } | Self::Bytes { .. }
      | Self::Settings | Self::Models { .. } | Self::People | Self::Note { .. } | Self::Here => Some(May::Read),
      Self::Say { .. } | Self::Ask { .. } | Self::Answer { .. } => Some(May::Speak),
      Self::Run { .. } | Self::Begin { .. } | Self::Back { .. } | Self::Name { .. } | Self::End { .. } | Self::Remove { .. } | Self::Set { .. } | Self::Look { .. } | Self::Send | Self::Commit | Self::Hold { .. } => Some(May::Command),
      Self::Allow { .. } | Self::Login { .. } | Self::Program { .. } | Self::Types { .. } | Self::Restart | Self::As { .. } => None,
    }
  }
}

/// The folder in which furb keeps all of a person: his settings, his sessions, his kits and the socket.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Home(pub PathBuf);

impl Home {
  /// `$FURB_HOME`, or `~/.furb/home`.
  pub fn found() -> Result<Self> {
    let named = env::var_os("FURB_HOME").filter(|named| !named.is_empty()).map(PathBuf::from);
    let home = Self(named.or_else(|| env::home_dir().map(|home| home.join(".furb/home"))).ok_or_else(|| Fault("no home: set HOME or FURB_HOME".to_owned()))?);
    // macOS takes the fewest bytes for the name of a socket: 103.
    if home.socket().as_os_str().len() > 103 {
      return Err(Fault(format!("the path {} is too long for a socket: name a folder of at most 96 bytes in FURB_HOME", home.0.display())));
    }
    Ok(home)
  }

  pub fn socket(&self) -> PathBuf { self.0.join("socket") }

  /// The program by which furb goes on: this one, or once a newer install took it away, the one installed now, or the copy in `before`.
  pub fn goes_on(&self, program: &Path) -> Result<PathBuf> {
    let installed = env::home_dir().unwrap_or_default().join(".local/bin/furb");
    [program.to_owned(), installed, self.0.join("before/furb")].into_iter().find(|one| one.exists()).ok_or_else(|| Fault(format!("the program of furb is gone: {}. Install furb again, and it goes on", program.display())))
  }

  pub fn lock(&self) -> PathBuf { self.0.join("lock") }

  pub fn faults(&self) -> PathBuf { self.0.join("faults") }
}

/// Where furb finds what it runs with.
#[derive(Clone, Debug)]
pub struct Place {
  pub home: Home,
  /// The folder of furb itself, with its texts and its kits.
  pub root: PathBuf,
  /// The program of furb, which is started again with `serve` for the daemon and with `keep <folder>` for each command.
  pub program: PathBuf,
  /// The folder of the interpreter: `interpreter.wasm` and `library.json`.
  pub interpreter: PathBuf,
  /// What can be made again, as the compiled interpreter. All homes share it, since what made a file names it.
  pub cache: PathBuf,
}

impl Place {
  /// The program that runs, by the name with which it was begun. An installed one runs behind a link, which leads to the newer one after an
  /// update, and Linux tells only the file behind it.
  pub fn program() -> Result<PathBuf> {
    let (own, said) = (env::current_exe()?, PathBuf::from(env::args_os().next().unwrap_or_default()));
    let (folders, real) = (env::var_os("PATH").unwrap_or_default(), fs::canonicalize(&own).at(&own)?);
    let named = if said.components().count() > 1 { vec![path::absolute(&said)?] } else { env::split_paths(&folders).map(|one| one.join(&said)).collect() };
    Ok(named.into_iter().find(|one| fs::canonicalize(one).is_ok_and(|one| one == real)).unwrap_or(own))
  }

  /// The folder of furb in which a program lies.
  pub fn above(program: &Path) -> Option<PathBuf> { fs::canonicalize(program).ok()?.ancestors().find(|one| one.join("crates/furb-agent/text/engine.py").exists()).map(Path::to_owned) }

  /// Which furb lies in a folder, for a person: its number, its commit and its day, as `release/make.py` wrote them there.
  pub fn version(root: &Path) -> String {
    fs::read_to_string(root.join("version")).map_or_else(|_| format!("{} (built from source in {})", env!("CARGO_PKG_VERSION"), root.display()), |said| said.trim_end().to_owned())
  }

  /// Each from the environment, as `FURB_ROOT` and `FURB_INTERPRETER`, or by where the program stands. It makes the home if there is none.
  pub fn found() -> Result<Self> {
    let (home, program) = (Home::found()?, Self::program()?);
    let named = |name: &str| env::var_os(name).filter(|named| !named.is_empty()).map(PathBuf::from);
    // What an agent began has in FURB_ROOT the furb of then, with a program of its own, also once a newer one took its place or it is gone.
    let apart = |root: &PathBuf| root.exists() && !root.join("furb").exists();
    let root = named("FURB_ROOT").filter(apart).or_else(|| Self::above(&program)).or_else(|| Self::above(&named("FURB")?)).or_else(|| named("FURB_ROOT")).ok_or_else(|| Fault(format!("no folder above {} holds the texts of furb: name it in FURB_ROOT", program.display())))?;
    let interpreter = named("FURB_INTERPRETER").unwrap_or_else(|| root.join("interpreter"));
    let cache = env::home_dir().unwrap_or_else(|| home.0.clone()).join(".cache/furb/made");
    fs::create_dir_all(&home.0).at(&home.0)?;
    // One with no lock is being deleted: its daemon ends, and no window begins another one there.
    File::options().create(true).append(true).open(home.lock()).at(home.lock())?;
    Ok(Self { home, root, program, interpreter, cache })
  }
}

/// What a face says goes in here.
#[derive(Debug)]
pub struct Mouth(UnixStream);

/// What the daemon says comes out here.
#[derive(Debug)]
pub struct Ears { first: Option<String>, lines: BufReader<UnixStream>, ssh: Option<JoinHandle<io::Result<Output>>> }

/// The machine of `FURB_AT`, when it is another one.
pub fn at() -> Option<String> { env::var("FURB_AT").ok().filter(|at| !at.is_empty()) }

/// What `ssh` runs to join the daemon there. The installer puts furb into that folder, which a shell for one command may not know.
const LINK: &str = r#"exec sh -c 'PATH="$PATH:$HOME/.local/bin"; exec furb link'"#;

/// Links a face with the daemon of another machine, by the program that a kit put into `ways` of the home under its name, or by all that `ssh` knows of it.
///
/// Its `ssh` asks for a sign of life each `alive` seconds of silence, and ends once three stay out.
pub fn far(home: &Home, at: &str, asks: bool, alive: u8) -> Result<(Mouth, Ears)> {
  // It asks at the terminal, whatever stands for stdin.
  let (quiet, (own, theirs)) = (!asks || File::open("/dev/tty").is_err(), UnixStream::pair()?);
  // `BatchMode` holds for this one alone. Who jumps over another machine has a second `ssh`, which asks at the terminal of the window.
  let silent = quiet.then_some([("SSH_ASKPASS", "false"), ("SSH_ASKPASS_REQUIRE", "force")]);
  let way = Some(home.0.join("ways").join(at)).filter(|way| !at.contains('/') && way.is_file());
  let alive = format!("-oServerAliveInterval={alive}");
  let args = quiet.then_some("-oBatchMode=yes").into_iter().chain(["-T", "-oConnectTimeout=15", &alive, "--", at, LINK]).filter(|_| way.is_none());
  let program = way.as_deref().unwrap_or(Path::new("ssh"));
  let (mut says, its) = UnixStream::pair()?;
  let mut ssh = process::Command::new(program).envs(silent.into_iter().flatten()).args(args).stdin(OwnedFd::from(theirs.try_clone()?)).stdout(OwnedFd::from(theirs.try_clone()?)).stderr(OwnedFd::from(its.try_clone()?)).spawn().at(program)?;
  let said = thread::spawn(move || {
    let mut said = Vec::new();
    says.read_to_end(&mut said).map(|_| said)
  });
  // Another program that begins at this moment can hold these open too on a Mac, and what `ssh` leaves behind for the next link does. So
  // the end of the process ends them, and no end of a file.
  let ends = move || {
    let status = ssh.wait();
    theirs.shutdown(Shutdown::Write).and(its.shutdown(Shutdown::Write))?;
    Ok(Output { status: status?, stdout: Vec::new(), stderr: said.join().unwrap_or_else(|_| Ok(Vec::new()))? })
  };
  let mut ears = Ears { first: None, lines: BufReader::new(own.try_clone()?), ssh: Some(thread::spawn(ends)) };
  // The daemon speaks first, but for what the shell there prints as it starts. An end before that is one of `ssh`, or of a machine with no furb.
  ears.first = iter::from_fn(|| ears.line()).find_map(|mut line| line.find("{\"hello\":").map(|at| line.split_off(at)));
  if ears.first.is_none() {
    let said = ears.said().map_or_default(|out| String::from_utf8_lossy(&out.stderr).into_owned());
    // A terminal shows all of it.
    let why = Some(if quiet { cause(&said) } else { said.trim() }).filter(|why| !why.is_empty()).unwrap_or("ssh ended with no word").trim_end_matches('.');
    let how = if way.is_some() { String::new() } else if why.ends_with("refused") { ". On a Mac, turn on Remote Login there: System Settings, General, Sharing".to_owned() } else if quiet { format!(". Type `furb --at {at}` in a terminal to see all that ssh says or asks") } else { String::new() };
    return Err(Fault(format!("no furb answers at {at}: {why}{how}")));
  }
  Ok((Mouth(own), ears))
}

/// The last word of `ssh`, but for what it says after each end of a machine on the way, which names nothing beside another word.
fn cause(said: &str) -> &str {
  let (after, lines) = (["UNKNOWN port 65535", "Connection closed by remote host", "stdio forwarding failed"], || said.trim().rsplit('\n').map(str::trim));
  lines().find(|line| !after.iter().any(|end| line.ends_with(end))).or_else(|| lines().next()).unwrap_or_default()
}

/// What a person reads while no word comes.
pub const HANGS: &str = "the daemon has not answered for 5 seconds. A new build can take a minute. `furb restart` on its machine begins another, and nothing is lost";

/// Says so after 5 seconds, unless what it gives was dropped by then. The daemon of another machine or of a guest speaks first, which one that hangs never does.
pub fn hangs() -> Sender<()> {
  let (linked, links) = mpsc::channel();
  let first = at().map_or("", |_| "Answer ssh if it asks. Else that machine is out of reach, or ");
  thread::spawn(move || if links.recv_timeout(Duration::from_secs(5)) == Err(RecvTimeoutError::Timeout) {
    drop(writeln!(io::stderr(), "\nfurb: {first}{HANGS}"));
  });
  linked
}

/// Links a face with the daemon, and starts one by `program serve` when none serves.
///
/// With `FURB_AT` it is that of another machine, as `ssh` names it, which `asks` at the terminal or never. When one fails at its start, that in `before` of its home takes its place. With none, or on a full disk, the wait ends at once.
pub fn join(place: &Place, asks: bool) -> Result<(Mouth, Ears)> {
  let (mut mouth, mut ears) = if let Some(at) = at() { far(&place.home, &at, asks, 15)? } else { near(place)? };
  // The link of another person, for a door of somebody else and for who looks at furb as a guest does.
  if let Some(who) = env::var("FURB_AS").ok().filter(|who| !who.is_empty()) {
    mouth.say(&Line { key: key(), session: String::new(), by: String::new(), from: None, what: What::As { who } })?;
    // An end here is one like each later one: who called joins again, or says so.
    while let Some(told) = ears.hear() && !matches!(told, Told::Kept { .. }) {
      if let Told::Refused { why, .. } = told {
        return Err(Fault(why));
      }
    }
  }
  Ok((mouth, ears))
}

fn near(Place { home, program, .. }: &Place) -> Result<(Mouth, Ears)> {
  let (begun, mut started, mut failed, mut kills, mut tight) = (Instant::now(), None::<Child>, None::<String>, 0, false);
  let before = home.0.join("before/furb");
  let said = || fs::read_to_string(home.faults()).unwrap_or_default().lines().rfind(|line| !line.starts_with("note: ")).unwrap_or("it says nothing").trim_start_matches("furb: ").to_owned();
  loop {
    let full = room(&home.0).is_ok_and(|room| room < 64 << 20);
    tight |= full;
    let why = match UnixStream::connect(home.socket()) {
      Ok(link) => {
        // Else it stays in the list of the machine once it ended.
        if let Some(mut daemon) = started {
          thread::spawn(move || daemon.wait());
        }
        return Ok((Mouth(link.try_clone()?), Ears { first: None, lines: BufReader::new(link), ssh: None }));
      }
      Err(why) => why,
    };
    let Some(daemon) = &mut started else {
      if !home.lock().exists() {
        return Err(Fault(format!("somebody deleted {}, with all that furb kept there. A new start of furb makes it again, with nothing in it", home.0.display())));
      }
      let faults = File::options().create(true).append(true).open(home.faults()).at(home.faults())?;
      // A build that somebody tries never serves the home of a person in place of the installed one.
      let own = env::home_dir().unwrap_or_default();
      let installed = Some(own.join(".local/bin/furb")).filter(|one| home.0 == own.join(".furb/home") && one.exists());
      let serves = if failed.is_some() { before.clone() } else { installed.clone().map_or_else(|| home.goes_on(program), Ok)? };
      let mut serve = process::Command::new(&serves);
      // By the token of a terminal each agent could say what that begins again, and each shell looks at PWD first, which never answers on a
      // disk that is away. The TMPDIR of a command goes with its session.
      let scratch = env::var_os("TMPDIR").filter(|at| Path::new(at).starts_with(&home.0)).map(|_| "TMPDIR");
      let own = ["FURB_AS", "FURB_AT", "FURB_LENT", "FURB_NAME", "FURB_PROJECT", "FURB_SESSION", "FURB_TOP", "FURB_WHY", "OSC7577_TOKEN", "PWD", "OLDPWD", "UV", "UV_RUN_RECURSION_DEPTH", "VIRTUAL_ENV"];
      for own in own.into_iter().chain(scratch) {
        serve.env_remove(own);
      }
      // A kit runs in a Python of its own, which would be that of each command, and be missing there once it goes. The `bin` of each kit
      // and of furb comes anew for each command, so those of the one that begins it would pile up behind them, one more with each furb.
      let path = env::var_os("PATH").unwrap_or_default();
      serve.env("PATH", env::join_paths(env::split_paths(&path).filter(|one| !one.ends_with("crates/furb-daemon/bin") && ["pyvenv.cfg", "kit.toml"].iter().all(|sign| !one.with_file_name(sign).exists()))).unwrap_or(path));
      if installed.is_some() || serves != *program {
        serve.env_remove("FURB_ROOT").env_remove("FURB_INTERPRETER");
      }
      serve.envs(failed.as_ref().map(|why| ("FURB_WHY", why)));
      // By it macOS takes back what is free within a heap: 14 MB at rest, and 120 without.
      #[expect(clippy::disallowed_methods, reason = "no project lies there")]
      serve.arg("serve").env("MallocSpaceEfficient", "1").env("FURB_HOME", &home.0).current_dir(&home.0).stdin(Stdio::null()).stdout(Stdio::null()).stderr(faults);
      started = Some(serve.spawn().at(&serves)?);
      continue;
    };
    let ended = daemon.try_wait()?;
    // A signal from outside says nothing of the program, so it begins again, and only one that dies so each time has a fault.
    kills += u32::from(ended.is_some_and(|end| end.code().is_none()));
    let fails = ended.is_some_and(|end| !end.success() && (end.code().is_some() || kills > 9));
    // What fell for want of room says nothing of the program either, also once there is some again.
    if fails && !full && (tight || failed.is_none() && before.exists()) {
      (failed, started, kills, tight) = (failed.or_else(|| (!tight).then(said)), None, 0, false);
      continue;
    }
    // A new build of furb compiles its interpreter once, which takes a loaded machine most of a minute.
    if fails || begun.elapsed() > Duration::from_mins(2) {
      return Err(Fault(if full { format!("the disk of {} is full. furb starts once it has room", home.0.display()) } else if fails { said() } else { format!("no daemon serves {}: {why}. It said last: {}", home.0.display(), said()) }));
    }
    thread::sleep(Duration::from_millis(10));
    // Another one held the lock at that moment, and serves or was just about to end, or this one was killed.
    started.take_if(|_| ended.is_some());
  }
}

impl Mouth {
  pub fn say(&mut self, line: &Line) -> io::Result<()> { self.text(&serde_json::to_string(line)?) }

  /// Says a line that is JSON already.
  pub fn text(&mut self, line: &str) -> io::Result<()> { self.0.write_all(format!("{line}\n").as_bytes()) }

  /// Says what comes from elsewhere, until that ends.
  pub fn passes(&mut self, mut from: impl io::Read) -> io::Result<u64> { io::copy(&mut from, &mut self.0) }

  /// Says that nothing more comes. What the daemon still says arrives.
  pub fn rests(&self) -> io::Result<()> { self.0.shutdown(Shutdown::Write) }
}

impl Ears {
  /// Waits for the next line. It gives nothing once the daemon is gone, and passes over a line that this build does not know.
  pub fn hear(&mut self) -> Option<Told> { iter::from_fn(|| self.line()).find_map(|line| serde_json::from_str(&line).ok()) }

  /// The next line as the daemon wrote it, or nothing once that is gone, which Linux can tell as a fault. One that a kill cut is none.
  pub fn line(&mut self) -> Option<String> {
    let mut line = self.first.take().unwrap_or_default();
    if line.is_empty() {
      // What a shell there prints can be of another writing.
      let mut bytes = Vec::new();
      self.lines.read_until(b'\n', &mut bytes).ok()?;
      line = String::from_utf8(bytes).unwrap_or_else(|other| String::from_utf8_lossy(other.as_bytes()).into_owned());
    }
    line.ends_with('\n').then_some(line)
  }

  fn said(&mut self) -> Option<Output> { self.ssh.take()?.join().ok()?.ok() }

  /// Why the link to another machine ended, or nothing when the daemon there did. By 255 `ssh` says that it was itself.
  pub fn ends(mut self) -> String { self.said().filter(|out| out.status.code() == Some(255)).map_or_default(|out| cause(&String::from_utf8_lossy(&out.stderr)).to_owned()) }
}

/// Bytes as a word of a line.
pub fn base64(data: &[u8]) -> String {
  const SIGNS: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  data.chunks(3).flat_map(|three| {
    let all = three.iter().fold(0_u32, |all, byte| all << 8 | u32::from(*byte)) << (8 * (3 - three.len()));
    (0..4).map(move |at| if at > three.len() { '=' } else { SIGNS.get((all >> (18 - 6 * at)) as usize & 63).map_or('=', |sign| char::from(*sign)) })
  }).collect()
}

/// The bytes of such a word, up to the first sign that is of none.
pub fn bytes(word: &str) -> Vec<u8> {
  let signs: Vec<u8> = word.bytes().map_while(|sign| Some(match sign {
    b'A'..=b'Z' => sign - b'A',
    b'a'..=b'z' => sign - b'a' + 26,
    b'0'..=b'9' => sign - b'0' + 52,
    b'+' => 62,
    b'/' => 63,
    _ => return None,
  })).collect();
  signs.chunks(4).flat_map(|four| {
    let all = four.iter().fold(0_u32, |all, sign| all << 6 | u32::from(*sign)) << (6 * (4 - four.len()));
    all.to_be_bytes().into_iter().skip(1).take(four.len() - 1)
  }).collect()
}

/// A new key for a [`Line`], which no other one has.
pub fn key() -> String { format!("{:016x}", RandomState::new().hash_one(Instant::now())) }
