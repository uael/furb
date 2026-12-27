//! What a face and the daemon say to each other, and who may do what.
//!
//! One *daemon* serves all sessions of a person on a machine, through one socket. A *session* is one agent: one past, one log, one name, one state. A
//! *project* is a folder that holds sessions together. A *face* is whoever connects there: a terminal, a phone, or `furb say`.
//!
//! Each side writes one JSON object to a line. A face says a [`Line`], and the daemon says [`Told`]. The daemon answers each line once by its key, with
//! [`Told::Kept`], [`Told::Given`] or [`Told::Refused`]. All else comes by itself.
//!
//! # A session in a face
//!
//! 1. [`What::Open`] follows a session. Its [`State`] comes first, then the last rows of its past, then each new row and each new state.
//! 2. [`What::Past`] asks for the rows before, page by page, so a long talk opens as fast as a short one.
//! 3. [`Told::Grows`] brings what no row holds yet: a reply while its model writes it, and the output of a command.
//! 4. A face that lost its link opens the session again after the last row that it has, and says again each line that has no answer. A line counts once.
//!
//! # The rows
//!
//! A row is one thing that happened, and [`Did`] is what: somebody spoke, a call began, a program went on, a call ended. All rows of a session stand in one
//! line of numbers. A call is named by its kind and its row, as `bash12` or `reply40`, and each later row about it bears that name. [`Row::cause`] joins what
//! came of one event: a stop, and the end of each thing that ended with it.

use furb_machine::At as _;
pub use furb_machine::{Fault, Result};

use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::{collections::BTreeMap, env, fs::{self, File}, hash::{BuildHasher as _, RandomState}, io::{self, BufRead as _, BufReader, Write as _}, net::Shutdown, os::{fd::OwnedFd, unix::net::UnixStream}, path::{self, Path, PathBuf}, process::{self, Child, Stdio}, thread, time::{Duration, Instant}};

/// One line of a face.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Line {
  /// A name that the face makes for this line, by [`key`]. Said again, also hours later, it counts once, and the answer names it.
  pub key: String,
  /// The session that it is about, by its id or its name. It is empty where none is meant.
  #[serde(default, rename = "in")]
  pub session: String,
  /// The session whose agent says it, for `furb say` in a command of an agent. It has the rights of that agent.
  #[serde(default)]
  pub by: String,
  /// The folder from which a person says it, so that a name means a session of the project there.
  #[serde(default)]
  pub from: Option<PathBuf>,
  /// What it wants.
  #[serde(flatten)]
  pub what: What,
}

/// What a face wants. Beside each stands the right that it takes, and what [`Told::Given`] holds for it.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(tag = "do", rename_all = "snake_case")]
pub enum What {
  /// Read. Follows a session from here on: the state, the rows after `after`, or the last `most` ones without it, and all that comes. A face can follow several.
  Open {
    /// The last row that the face has.
    after: Option<i64>,
    /// How many rows it wants at most to begin with.
    #[serde(default)]
    most: usize,
  },
  /// Of the owner alone, as the first line of a link: from here on it is another person, with his rights, his drafts and his name, and never the owner again. So a door
  /// that lets others in, as to a phone, passes on what he says as it is. After [`Told::Kept`] comes a second [`Told::Hello`], for him, and what came before is for no other eyes.
  As {
    /// Whom, as `@bob`.
    who: String,
  },
  /// Follows this session no more.
  Close,
  /// Read. Gives a [`Page`] of the rows before one.
  Past {
    /// The first row that the face has.
    before: i64,
    /// How many it wants at most.
    most: usize,
    /// A row that has to be among them, however many that takes, for a jump to what [`What::Find`] gave.
    until: Option<i64>,
  },
  /// Read. Gives a list of [`Spoken`], the newest first: what this person said in the project of the session.
  Sent {
    /// How many he wants at most.
    most: usize,
  },
  /// Read. Gives a [`Row`] with nothing left out.
  Whole {
    /// Its number.
    row: i64,
  },
  /// Read. Gives a [`Page`] of the last rows before one that hold these words.
  Find {
    /// The words, in any case.
    text: String,
    /// The row before which it looks, or the end.
    before: Option<i64>,
    /// How many it wants at most.
    most: usize,
  },
  /// Read. Gives a list of [`Part`]: all that the model read at its last request, in this order. The first, `furb`, holds the instructions
  /// and the engine, which stand before all else. Right after a cut it is what stayed, with what each past begins with, since the next request sends that.
  Context {
    /// The number of the one part whose text is wanted. Without it each part comes with its size alone.
    part: Option<usize>,
    /// The row at which they are wanted, such as one of [`State::cuts`] for what stood before it. Without it those of now.
    upto: Option<i64>,
  },
  /// Speak. Says something to the agent. Words that begin with another one of its project, as `@judge stop that`, are for that one.
  Say {
    /// The words.
    text: String,
    /// What they are about, as `src/log.rs:12` or `bash12`.
    #[serde(default)]
    about: String,
  },
  /// Speak. Asks the agent, and gives its answer once it comes. A refusal is [`Told::Refused`].
  Ask {
    /// The question.
    text: String,
    /// The type of the answer, as Python writes it: `str`, `bool`, `list[str]`.
    #[serde(rename = "type")]
    kind: String,
  },
  /// Speak. Answers a question that the agent asked of people.
  Answer {
    /// Its name, as `ask12`.
    name: String,
    /// The answer, of the type that it asks for.
    #[serde(default)]
    value: Value,
    /// Why nobody answers it, in place of a value.
    #[serde(default)]
    refused: String,
  },
  /// Command. Runs a program in the agent, with no model between, and gives what it printed. One that raises or is stopped is refused with that. Each command that reaches an agent is one: `stop("bash12")`, `me.cwd = "src"`.
  Run {
    /// The program.
    code: String,
    /// What a press of his does by it, in the words of that press.
    #[serde(default)]
    did: String,
    /// It goes on once the link that began it closes, and nobody gets what it prints.
    #[serde(default)]
    stays: bool,
  },
  /// Command. Begins a session, and gives its [`Stands`].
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
  },
  /// Command. Takes the agent back to before a row. Its later rows stay readable, and the same with the row that this gives undoes it.
  Back {
    /// The row.
    row: i64,
  },
  /// Command. Gives the session another name. Its id stays.
  Name {
    /// The name.
    name: String,
  },
  /// Command. Ends the session: what runs in it stops, and it leaves the list of those that are open. A word to it opens it again.
  End,
  /// Command. Ends the session and puts its files into the trash of the system.
  Remove,
  /// Read. Gives the list of [`Stands`] of the sessions in the project of a folder, or of all without one. From here on each that changes comes by [`Told::Sessions`].
  Sessions {
    /// Any folder of that project.
    folder: Option<PathBuf>,
    /// Whether those that ended are in it too.
    #[serde(default)]
    ended: bool,
  },
  /// Read. Gives at most 100 paths that a word can mean, the best first, each folder with a slash at its end.
  Paths {
    /// What stands behind `@` or in an argument.
    word: String,
    /// Whether only folders are wanted.
    #[serde(default)]
    folders: bool,
  },
  /// Read. Gives a file of any kind up to 4 MiB as [`Bytes`], as an image.
  Bytes {
    /// Its path, from the folder of the session.
    path: String,
    /// The SHA-256 of what the face has of it. When that still holds, the answer has no data.
    #[serde(default)]
    known: String,
  },
  /// Read. Gives [`Settings`], for the session or, without one, for the person.
  Settings,
  /// Command. Changes a setting in one of the four files, and gives the [`Setting`] as it is then. `trust` in the place of the project says yes to what its
  /// repository brings, as it stands now: before that nothing of it counts.
  Set {
    /// Its key, as `model` or `kits.git.on`.
    name: String,
    /// Its value, or null to take the line away.
    value: Value,
    /// Which file.
    place: Scope,
  },
  /// Read. Gives the models that the providers have, as a list of [`Model`].
  Models,
  /// Command, and of the owner alone. Signs in at a provider, and gives in words how that ended. What the person has to do meanwhile comes by [`Told::Signs`].
  Login {
    /// The service, as `codex` or `openrouter`, or one that a kit brings.
    service: String,
    /// The account, as the settings name it, or an empty one for the first there.
    #[serde(default)]
    name: String,
  },
  /// Command, and of the owner alone. Answers what a sign-in asks. It can be a key, so nobody keeps it.
  Types {
    /// The key of the line that began the sign-in.
    of: String,
    /// What he typed, or an empty one to give the sign-in up.
    text: String,
  },
  /// Read. Gives the list of each [`Person`] who has a right here.
  People,
  /// Command, and of the owner alone. Changes what somebody may do.
  Allow {
    /// Whom, as `@bob`.
    who: String,
    /// What, or null for nothing any more.
    may: Option<May>,
    /// Whether it counts in the project of the session alone, or in each one.
    #[serde(default)]
    project: bool,
  },
  /// Command. Calls a function of the program `look.py` of a kit, outside of any agent and with no row, and gives the JSON that it returns. It has 10 seconds.
  Look {
    /// The kit.
    kit: String,
    /// The function.
    name: String,
    /// What it takes.
    #[serde(default)]
    words: Vec<Value>,
  },
  /// Keeps something for this person in each of his faces, as a draft, what he pinned or a question that he put off. Each other face of his hears it by [`Told::Notes`].
  Note {
    /// Its name, as `draft.<session>`.
    name: String,
    /// Its value, or null to forget it.
    value: Value,
  },
  /// Command, and of the owner alone. Ends the daemon. The next face begins the newest one. What runs goes on.
  Restart,
  /// The face is there, and a person looks at it. Without a line for 35 seconds he counts as gone.
  Here,
}

/// What the daemon says.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Told {
  /// The first line of each link.
  Hello(Hello),
  /// How a session stands, whole at each change.
  State(Box<State>),
  /// The next rows of a session.
  Rows(Page),
  /// More of what a call writes, while no row holds it.
  Grows {
    /// The session.
    #[serde(rename = "in")]
    session: String,
    /// The call, as `reply12` or `bash12`.
    name: String,
    /// Whether it is what the model thinks, and no part of its program.
    #[serde(default)]
    thinks: bool,
    /// How many bytes of it came before this text. When that is less than a face has, what it has is replaced from there, and when it is more, a command wrote
    /// faster than a face can read, and what came between stands in its end alone.
    from: u64,
    /// What it wrote.
    text: String,
  },
  /// Those sessions of the list that changed.
  Sessions(Vec<Stands>),
  /// The session with this id was removed, and leaves the list.
  Removed(String),
  /// What this person keeps, by name: all of it after [`Told::Hello`], then what changes. Null is what he forgot.
  Notes(BTreeMap<String, Value>),
  /// The settings changed, in a file or by a face.
  Settings(Box<Settings>),
  /// Who has a right here, after [`Told::Hello`] and at each change.
  People(Vec<Person>),
  /// The accounts of the providers, after [`Told::Hello`] and at each change.
  Accounts(Vec<Account>),
  /// What a sign-in of this face wants next. [`What::Types`] answers what it asks.
  Signs {
    /// The key of the line that began it.
    key: String,
    /// A page to open for the person, or an empty text.
    open: String,
    /// What he does there.
    says: String,
    /// What he has to type, or an empty text.
    asks: String,
  },
  /// Each kit that is on, after [`Told::Hello`], and then each one that changed.
  Kits(Vec<Kit>),
  /// A newer build stands on the disk, by this name. [`What::Restart`] takes it.
  Newer(String),
  /// One line for people that belongs to no session, as that the disk is nearly full.
  Notice(String),
  /// The line holds, and no kill loses it.
  Kept {
    /// Its key.
    key: String,
    /// The row at which the session holds it, or 0.
    row: i64,
  },
  /// The answer to a line that asks for something.
  Given {
    /// Its key.
    key: String,
    /// The value.
    value: Value,
  },
  /// The line changed nothing, or what it asks for cannot be given.
  Refused {
    /// Its key.
    key: String,
    /// Why, for a person.
    why: String,
    /// What a program had printed when it raised or was stopped.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    printed: String,
  },
}

impl Told {
  /// That a line changed nothing, and why.
  pub fn refused(key: impl Into<String>, why: impl Into<String>) -> Self { Self::Refused { key: key.into(), why: why.into(), printed: String::new() } }
}

/// Whom the daemon takes the face for, and what it is.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct Hello {
  /// The person, as `@ada`.
  pub you: String,
  /// Whether he owns this furb.
  pub owner: bool,
  /// The name of the build that serves.
  pub build: String,
  /// The folder of furb itself, with its kits, on the machine of the daemon.
  pub root: PathBuf,
  /// The home of the person there.
  pub home: PathBuf,
  /// The time there.
  pub now: f64,
  /// How many seconds its clock on the wall is ahead of UTC.
  pub zone: i32,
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
  /// A person has to answer it.
  Asks,
  /// Somebody paused it.
  Paused,
  /// It cannot go on, and [`Stands::why`] says why.
  Halted,
  /// Somebody ended it.
  Ended,
}

/// One session in a list.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Stands {
  /// Its id, which never changes and is the same on each machine.
  pub id: String,
  /// Its name, one alone in its project.
  pub name: String,
  /// The id of its project.
  pub project: String,
  /// The folder in which it began.
  pub folder: PathBuf,
  /// The folder of its project, which bears the name of it. All worktrees of a repository are one project, and this is the folder of the repository.
  pub top: PathBuf,
  /// Who began it: a person, or the id of a session.
  pub by: String,
  /// What it does.
  pub does: Does,
  /// Why it is halted, or on what it waits.
  #[serde(default, skip_serializing_if = "String::is_empty")]
  pub why: String,
  /// The session on whose answer it waits, as it named that one.
  #[serde(default, skip_serializing_if = "String::is_empty")]
  pub on: String,
  /// When it goes on by itself, as a reply that waits for the limit of an account, or a program that sleeps.
  #[serde(default, skip_serializing_if = "Option::is_none")]
  pub until: Option<f64>,
  /// Since when it does that, in seconds since 1970, as each time here.
  pub since: f64,
  /// When it began.
  pub born: f64,
  /// When its last row came.
  pub last: f64,
  /// The first words that somebody said to it, for one with no name of its own: one line of 200 characters at most, as in [`Self::said`].
  #[serde(default, skip_serializing_if = "String::is_empty")]
  pub first: String,
  /// What it said last to people, or they to it.
  pub said: Option<Spoken>,
  /// The oldest question on which it waits for a person.
  #[serde(default, skip_serializing_if = "String::is_empty")]
  pub question: String,
  /// Its model with its effort, as `opus/high`.
  pub model: String,
  /// How many tokens its last request read.
  pub used: u64,
  /// How many of them came from the cache of the provider.
  pub cached: u64,
  /// How many of them it wrote into that cache.
  pub written: u64,
  /// Until when that past stays there with nobody at work, or 0 when nobody said so.
  pub lasts: f64,
  /// How many its model can read, or 0 when nobody said so.
  pub window: u64,
  /// What it cost since its birth, in dollars.
  pub cost: f64,
}

/// All that a face shows of a session beside its rows.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct State {
  /// What the list says of it.
  #[serde(flatten)]
  pub stands: Stands,
  /// The folder in which its next command runs.
  pub cwd: PathBuf,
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
  /// The commands that its kits bring.
  pub commands: Vec<Command>,
  /// The last row that this state knows.
  pub row: i64,
  /// The last row that a reply has read. What a person said after it still waits.
  pub read: i64,
  /// The rows of its own words and calls that another session has not read yet.
  pub unread: Vec<i64>,
  /// The row of each [`Did::Cut`] from which its agent began anew, and when it did.
  pub cuts: Vec<(i64, f64)>,
}

/// Something that somebody said.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Spoken {
  /// Who.
  pub who: String,
  /// The words, or their first line in what a session said last.
  pub text: String,
  /// The last 300 characters of these, where that is more: a question often stands at the end.
  #[serde(default, skip_serializing_if = "String::is_empty")]
  pub ends: String,
  /// When.
  pub at: f64,
  /// The id of the session in which he said it, where that is not told beside it.
  #[serde(rename = "in", default, skip_serializing_if = "String::is_empty")]
  pub session: String,
}

/// A question to people that is open.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Asked {
  /// Its name, as `ask12`. [`What::Answer`] takes it.
  pub name: String,
  /// Whom it asks: `@people`, or one of them.
  pub to: String,
  /// The question.
  pub text: String,
  /// When it came.
  pub at: f64,
  /// What an answer is, as data: `{"kind": "text"}`, `number`, `yes`, `{"kind": "one", "options": [{"value": v, "label": text}]}`, `many`, or
  /// `{"kind": "value", "type": text}` for any other type. A kit can add what its card draws, as weights, a preview or a time to answer.
  pub form: Value,
}

/// A command that a kit brings. A face sends it as [`What::Run`], as `name("word", last=3)`.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Command {
  /// Its name.
  pub name: String,
  /// The kit.
  pub kit: String,
  /// What it does.
  pub about: String,
  /// What it takes, in this order.
  pub words: Vec<Word>,
}

/// One thing that a command takes.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Word {
  /// Its name.
  pub name: String,
  /// Its type, as Python writes it, or an empty text.
  #[serde(default, rename = "type")]
  pub kind: String,
  /// Its few values, when it has them.
  pub choices: Vec<Value>,
  /// Whether it must be there.
  pub must: bool,
}

/// Something that runs, or that waits for its end.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct Runs {
  /// Its name, as `bash12`. The letters are its kind.
  pub name: String,
  /// The program that began it, or an empty text.
  pub by: String,
  /// Since when.
  pub since: f64,
  /// The line of that program.
  pub line: Option<u32>,
  /// Its command, its path, its question or its model, at most 200 characters.
  pub text: String,
  /// Whom an ask asks: `@people`, the name of a session, or an empty text.
  #[serde(default, skip_serializing_if = "String::is_empty")]
  pub to: String,
  /// The seconds after which it is ended.
  pub limit: Option<f64>,
  /// How many seconds the same command took in the middle.
  pub usual: Option<f64>,
  /// Why a reply does not write yet, as that its account is at its limit.
  pub stuck: Option<Stuck>,
}

/// Why a reply waits.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Stuck {
  /// The reason, for a person.
  pub why: String,
  /// When it tries again.
  pub until: Option<f64>,
  /// Whether nothing is wrong yet, and it only waits: until other agents are done, or for a model that thinks without a word.
  pub turn: bool,
}

/// Some rows of a session, the oldest first.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Page {
  /// The session.
  #[serde(rename = "in")]
  pub session: String,
  /// The rows. A page ends before 1 MB.
  pub rows: Vec<Row>,
  /// Whether nothing stands before the first of them.
  pub first: bool,
}

/// One row of the past of a session.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Row {
  /// Its number.
  pub row: i64,
  /// When.
  pub at: f64,
  /// The row of the event from which it follows, or its own.
  pub cause: i64,
  /// The key of the [`Line`] that brought it.
  #[serde(default, skip_serializing_if = "String::is_empty")]
  pub key: String,
  /// What happened. A text in it over 8 kB is cut, that of an output at its begin and any other at its end.
  #[serde(flatten)]
  pub did: Did,
  /// How many bytes are left out. [`What::Whole`] gives them.
  #[serde(default)]
  pub left: u64,
}

/// What a row holds.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(tag = "did", rename_all = "snake_case")]
pub enum Did {
  /// Somebody spoke to the agent.
  Said {
    /// A person as `@ada`, or the name of a session.
    who: String,
    /// The person for whom it is, as `@bob`, when no agent has to answer. So are words that begin with his name.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    to: String,
    /// What it is about, as `src/log.rs:12`.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    about: String,
    /// The words.
    text: String,
    /// The name by which the agent answers it, when it is an ask.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    ask: String,
  },
  /// A program, or a kit, began a call. Some are over at once: `say`, `answer`, `stop`, `pause`, `resume`.
  Call {
    /// Its name, as `bash12`.
    name: String,
    /// Its kind, as `bash`, `read`, `write`, `ask`, `say`, `reply`, `run`, or one of a kit.
    kind: String,
    /// The program that began it, as `reply3`, or an empty text for the engine and a kit.
    by: String,
    /// The line of that program.
    line: Option<u32>,
    /// What it takes: of `bash` the command, stdin, timeout and folder, of `read` and `write` the path first, of `ask` whom, the type and the question, of
    /// `say` whom, about what and the words, of `reply` the model, and of `run` the program, who gave it and what his press did. One that a program of the
    /// agent began bears its text alone, since nobody else gave it.
    words: Vec<Value>,
  },
  /// The next part of a program.
  Wrote {
    /// Its name, as `reply12`.
    name: String,
    /// The part. An empty one is the end.
    text: String,
  },
  /// Something that the agent reads of a program or a call.
  Told {
    /// The name of the program or the call, or who says it.
    name: String,
    /// The text.
    text: String,
    /// Where it failed, when its program raised there.
    fault: Option<Failed>,
  },
  /// A call ended.
  Ended {
    /// Its name.
    name: String,
    /// Why it failed, where no exit code says it.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    error: String,
    /// Whether its program hears it as a failure: it has an error, or a code that its program does not take.
    fails: bool,
    /// Who stopped it: a person, a session, or the program that did, as `reply12`.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    stopped: String,
    /// What it gave: of a command its output, also of one that failed or was stopped, of a read the text, of an ask the answer, of a reply why this account answered and not the one before.
    #[serde(default)]
    value: Value,
    /// The exit code of a command, unless somebody or furb ended it.
    code: Option<i32>,
    /// How many lines a command wrote, a file has, or a write added.
    #[serde(default)]
    lines: u64,
    /// How many lines a write took away.
    #[serde(default)]
    gone: u64,
    /// How many tokens a reply read.
    #[serde(default)]
    read: u64,
    /// Who answered an ask, or the account that answered a reply.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    who: String,
  },
  /// The past was cut: what is asked from here on reads this text in place of what stood before.
  Cut {
    /// The text.
    text: String,
    /// Whether a person began anew, so that nothing of before is in sight.
    clear: bool,
  },
  /// The agent went back to before a row. What stands from there up to here is out of its past.
  Back {
    /// The row.
    to: i64,
  },
}

/// Where a program failed.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Failed {
  /// The line of the program.
  pub line: Option<u32>,
  /// The error in one line, as `NameError: no x`.
  pub why: String,
}

/// A file, as [`What::Bytes`] gives it.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Bytes {
  /// Its SHA-256 in hexadecimal digits.
  pub sha: String,
  /// Its bytes in base64, or null when the face has them.
  pub data: Option<String>,
}

/// One part of what a model reads.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Part {
  /// Its name, as `program reply12` or `@ada`.
  pub name: String,
  /// Its size in bytes.
  pub size: u64,
  /// Its first line, at most 120 characters of it.
  pub head: String,
  /// Its text, for the one that was asked for.
  #[serde(default, skip_serializing_if = "String::is_empty")]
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
  /// That of the one session.
  Session,
}

/// Every setting, with what is wrong in the files.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Settings {
  /// The session for which they count, or an empty text.
  #[serde(default, rename = "in", skip_serializing_if = "String::is_empty")]
  pub session: String,
  /// Each one that furb or a kit knows.
  pub keys: Vec<Setting>,
  /// Each line that counts as not there: the file, the line and why.
  pub wrong: Vec<(PathBuf, usize, String)>,
}

/// One setting.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Setting {
  /// Its key.
  pub key: String,
  /// What it is, in some words for a person.
  pub title: String,
  /// Its value now.
  pub value: Value,
  /// Its value when no file says one.
  pub default: Value,
  /// What it does, for a person.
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
  /// Its name, as `opus`.
  pub name: String,
  /// The kit that asks it.
  pub kit: String,
  /// How much it can think: `high`.
  pub efforts: Vec<String>,
  /// How many tokens it reads.
  pub window: u64,
  /// What it reads, as `image`, or null when nobody knows.
  #[serde(default, skip_serializing_if = "Option::is_none")]
  pub takes: Option<Vec<String>>,
  /// The exact name for which its short one stands now, the model with its effort for which a name stands, or an empty text.
  #[serde(default, skip_serializing_if = "String::is_empty")]
  pub version: String,
  /// The account that would answer now.
  #[serde(default, skip_serializing_if = "String::is_empty")]
  pub by: String,
  /// Why it cannot be asked now, or an empty text.
  #[serde(default, skip_serializing_if = "String::is_empty")]
  pub why: String,
}

/// An account with a provider. They come in the order in which they serve.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Account {
  /// Its name.
  pub name: String,
  /// Its service, as `codex`.
  pub of: String,
  /// Who is signed in there.
  pub who: String,
  /// When it serves again.
  pub until: Option<f64>,
  /// The kit that uses it.
  pub kit: String,
  /// Each limit that it has: its name, the share that is used, from 0 to 1, and when it begins anew.
  pub limits: Vec<(String, f64, Option<f64>)>,
  /// Why it cannot be used, or an empty text.
  #[serde(default, skip_serializing_if = "String::is_empty")]
  pub why: String,
}

/// A kit, as a face needs it.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Kit {
  /// Its name.
  pub name: String,
  /// What a person calls it.
  pub title: String,
  /// What it is for, in one line.
  pub about: String,
  /// Whether it is on.
  pub on: bool,
  /// Its program for a window, or an empty text.
  #[serde(default, skip_serializing_if = "String::is_empty")]
  pub window: String,
  /// Its settings, by name.
  pub settings: Value,
  /// Where it lies on the machine of the daemon.
  pub folder: PathBuf,
}

/// What somebody may do. Each right holds those before it.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum May {
  /// To read along.
  Read,
  /// To say, ask and answer.
  Speak,
  /// To run a program, and so to do all that an agent can do on the machine.
  Command,
}

/// Somebody who has a right here.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Person {
  /// His name, as `@bob`.
  pub name: String,
  /// What he may do.
  pub may: May,
  /// Whether he looks at a face now.
  pub here: bool,
  /// At how many faces.
  pub faces: u32,
  /// When he was here last, or 0.
  pub gone: f64,
}

impl What {
  /// The right that it takes.
  pub const fn takes(&self) -> May {
    match self {
      Self::Open { .. } | Self::Close | Self::Past { .. } | Self::Sent { .. } | Self::Whole { .. } | Self::Find { .. } | Self::Context { .. } | Self::Sessions { .. } | Self::Paths { .. } | Self::Bytes { .. }
      | Self::Settings | Self::Models | Self::People | Self::Note { .. } | Self::Here => May::Read,
      Self::Say { .. } | Self::Ask { .. } | Self::Answer { .. } => May::Speak,
      Self::Run { .. } | Self::Begin { .. } | Self::Back { .. } | Self::Name { .. } | Self::End | Self::Remove | Self::Set { .. } | Self::Allow { .. } | Self::Look { .. } | Self::Login { .. } | Self::Types { .. } | Self::Restart | Self::As { .. } => May::Command,
    }
  }

  /// Whether the owner alone may do it, whatever right somebody else has.
  pub const fn owners(&self) -> bool { matches!(self, Self::Allow { .. } | Self::Login { .. } | Self::Types { .. } | Self::Restart | Self::As { .. }) }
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

  /// The socket of the daemon.
  pub fn socket(&self) -> PathBuf { self.0.join("socket") }

  /// The program by which furb goes on here: this one, or once it is gone, as an older install that a newer one took away, the newest that is installed, or the copy in `before`.
  pub fn goes_on(&self, program: &Path) -> Result<PathBuf> {
    let installed = env::home_dir().unwrap_or_default().join(".local/bin/furb");
    [program.to_owned(), installed, self.0.join("before/furb")].into_iter().find(|one| one.exists()).ok_or_else(|| Fault(format!("the program of furb is gone: {}. Install furb again, and it goes on", program.display())))
  }

  /// The file whose lock the daemon holds.
  pub fn lock(&self) -> PathBuf { self.0.join("lock") }

  /// What the daemon wrote about its own faults.
  pub fn faults(&self) -> PathBuf { self.0.join("faults") }
}

/// Where furb finds what it runs with.
#[derive(Clone, Debug)]
pub struct Place {
  /// The folder of the person.
  pub home: Home,
  /// The folder of furb itself, with its texts and its kits.
  pub root: PathBuf,
  /// The program of furb, which is started again with `serve` for the daemon and with `keep <folder>` for each command.
  pub program: PathBuf,
  /// The folder of the interpreter: `interpreter.wasm` and `library.json`.
  pub interpreter: PathBuf,
  /// What can be made again: the compiled interpreter and the snapshots. All homes on a machine share it, since the name of each file says what it was made from.
  pub cache: PathBuf,
}

impl Place {
  /// The program that runs, by the name with which it was begun. An installed one runs behind a link, which leads to the newer one after an update, and Linux
  /// tells only the file behind it.
  pub fn program() -> Result<PathBuf> {
    let (own, said) = (env::current_exe()?, PathBuf::from(env::args_os().next().unwrap_or_default()));
    let (folders, real) = (env::var_os("PATH").unwrap_or_default(), fs::canonicalize(&own).at(&own)?);
    let named = if said.components().count() > 1 { vec![path::absolute(&said)?] } else { env::split_paths(&folders).map(|one| one.join(&said)).collect() };
    Ok(named.into_iter().find(|one| fs::canonicalize(one).is_ok_and(|one| one == real)).unwrap_or(own))
  }

  /// Each of them from the environment, as `FURB_ROOT` and `FURB_INTERPRETER`, or by where the program stands. An agent has both from the furb in which it
  /// works, so the one that it puts in its place does not take the texts of that. It makes the home when there is none.
  pub fn found() -> Result<Self> {
    let (home, program) = (Home::found()?, Self::program()?);
    let named = |name: &str| env::var_os(name).filter(|named| !named.is_empty()).map(PathBuf::from);
    let above = |program: &Path| fs::canonicalize(program).ok()?.ancestors().find(|one| one.join("crates/furb-agent/text/engine.py").exists()).map(Path::to_owned);
    let theirs = named("FURB").and_then(|other| above(&other));
    let root = named("FURB_ROOT").filter(|root| theirs.as_ref() != Some(root)).or_else(|| above(&program)).or(theirs).ok_or_else(|| Fault(format!("no folder above {} holds the texts of furb: name it in FURB_ROOT", program.display())))?;
    let interpreter = named("FURB_INTERPRETER").unwrap_or_else(|| root.join("interpreter"));
    let cache = env::home_dir().unwrap_or_else(|| home.0.clone()).join(".cache/furb/made");
    fs::create_dir_all(&home.0).at(&home.0)?;
    Ok(Self { home, root, program, interpreter, cache })
  }
}

/// What a face says goes in here.
#[derive(Debug)]
pub struct Mouth(UnixStream);

/// What the daemon says comes out here.
#[derive(Debug)]
pub struct Ears(BufReader<UnixStream>);

/// The machine of `FURB_AT`, when it is another one.
pub fn at() -> Option<String> { env::var("FURB_AT").ok().filter(|at| !at.is_empty()) }

/// What `ssh` runs on another machine to join the daemon there. The line that installs furb puts it into that folder, which a shell for one command may not know.
const LINK: &str = r#"exec sh -c 'PATH="$PATH:$HOME/.local/bin"; exec furb link'"#;

/// Links a face with the daemon of another machine, by all that `ssh` knows of it.
fn far(at: &str) -> Result<(Mouth, Ears)> {
  let (own, theirs) = UnixStream::pair()?;
  let mut ssh = process::Command::new("ssh").args(["-T", "-o", "ConnectTimeout=15", "-o", "ServerAliveInterval=15", "--", at, LINK]).stdin(OwnedFd::from(theirs.try_clone()?)).stdout(OwnedFd::from(theirs)).stderr(Stdio::piped()).spawn().at("ssh")?;
  let faults = ssh.stderr.take();
  let said = thread::spawn(move || {
    let last = faults.and_then(|faults| BufReader::new(faults).lines().map_while(io::Result::ok).filter(|line| !line.trim().is_empty()).last());
    drop(ssh.wait());
    last
  });
  let mut ears = Ears(BufReader::new(own.try_clone()?));
  // The daemon speaks first, so an end before that is one of `ssh`, or of a machine with no furb.
  if ears.0.fill_buf()?.is_empty() {
    return Err(Fault(format!("no furb answers at {at}: {}", said.join().ok().flatten().unwrap_or_else(|| "ssh ended with no word".to_owned()))));
  }
  Ok((Mouth(own), ears))
}

/// Links a face with the daemon, and starts one by `program serve` when none serves. It never makes a home again that is gone. With `FURB_AT` it is that of another machine, as `ssh` names it.
///
/// When one fails at its start, that of before takes its place, which the daemon keeps in `before` of its home. With none the wait ends at once, with what it wrote last.
pub fn join(home: &Home, program: &Path) -> Result<(Mouth, Ears)> {
  if let Some(at) = at() {
    let (mouth, ears) = far(&at)?;
    return as_other(mouth, ears);
  }
  let (begun, mut started, mut failed, mut kills) = (Instant::now(), None::<Child>, None::<String>, 0);
  let before = home.0.join("before/furb");
  let said = || fs::read_to_string(home.faults()).unwrap_or_default().lines().rfind(|line| !line.starts_with("note: ")).unwrap_or("it says nothing").trim_start_matches("furb: ").to_owned();
  loop {
    let why = match UnixStream::connect(home.socket()) {
      Ok(link) => {
        // It can end long before this window does, and stays in the list of the machine until somebody asks for its end.
        if let Some(mut daemon) = started {
          thread::spawn(move || daemon.wait());
        }
        return as_other(Mouth(link.try_clone()?), Ears(BufReader::new(link)));
      }
      Err(why) => why,
    };
    let Some(daemon) = &mut started else {
      if !home.0.exists() {
        return Err(Fault(format!("somebody deleted {}, with all that furb kept there. A new start of furb makes it again, with nothing in it", home.0.display())));
      }
      let faults = File::options().create(true).append(true).open(home.faults()).at(home.faults())?;
      // A build that somebody tries in the home of a person never serves it in place of the one that is installed.
      let own = env::home_dir().unwrap_or_default();
      let installed = Some(own.join(".local/bin/furb")).filter(|one| home.0 == own.join(".furb/home") && one.exists());
      let serves = if failed.is_some() { before.clone() } else { installed.map_or_else(|| home.goes_on(program), Ok)? };
      let mut serve = process::Command::new(&serves);
      // It is no part of the command that begins it. With the token of a terminal each command of each agent could say what that begins again in place of the window, and
      // each shell looks at the folder in PWD first, which never answers on a disk that is away.
      for own in ["FURB_AS", "FURB_AT", "FURB_JOB", "FURB_WHY", "OSC7577_TOKEN", "PWD", "OLDPWD"] {
        serve.env_remove(own);
      }
      if serves != program {
        serve.env_remove("FURB_ROOT").env_remove("FURB_INTERPRETER");
      }
      if let Some(why) = &failed {
        serve.env("FURB_WHY", why);
      }
      serve.arg("serve").env("FURB_HOME", &home.0).current_dir(&home.0).stdin(Stdio::null()).stdout(Stdio::null()).stderr(faults);
      started = Some(serve.spawn().at(&serves)?);
      continue;
    };
    let ended = daemon.try_wait()?;
    // A signal from outside says nothing of the program, so it begins again, and only one that dies so each time has a fault.
    kills += u32::from(ended.is_some_and(|end| end.code().is_none()));
    let fails = ended.is_some_and(|end| !end.success() && (end.code().is_some() || kills > 9));
    if fails && failed.is_none() && before.exists() {
      (failed, started, kills) = (Some(said()), None, 0);
      continue;
    }
    // A new build of furb compiles its interpreter once, which takes a loaded machine most of a minute.
    if fails || begun.elapsed() > Duration::from_mins(2) {
      return Err(Fault(if fails { said() } else { format!("no daemon serves {}: {why}. It said last: {}", home.0.display(), said()) }));
    }
    thread::sleep(Duration::from_millis(10));
    if ended.is_some() {
      // Another one held the lock at that moment, and serves or was just about to end, or this one was killed.
      started = None;
    }
  }
}

/// Makes a new link that of the person whom `FURB_AS` names, for a door of somebody else and for who looks at furb as a guest does.
fn as_other(mut mouth: Mouth, mut ears: Ears) -> Result<(Mouth, Ears)> {
  if let Some(who) = env::var("FURB_AS").ok().filter(|who| !who.is_empty()) {
    let own = key();
    mouth.say(&Line { key: own.clone(), session: String::new(), by: String::new(), from: None, what: What::As { who } })?;
    loop {
      match ears.hear()? {
        Some(Told::Kept { key, .. }) if key == own => break,
        Some(Told::Refused { key, why, .. }) if key == own => return Err(Fault(why)),
        Some(_) => {}
        None => return Err(Fault("the daemon ended the link".to_owned())),
      }
    }
  }
  Ok((mouth, ears))
}

impl Mouth {
  /// Says one line.
  pub fn say(&mut self, line: &Line) -> io::Result<()> { self.text(&serde_json::to_string(line)?) }

  /// Says that nothing more comes. What the daemon still says arrives.
  pub fn rests(&self) -> io::Result<()> { self.0.shutdown(Shutdown::Write) }

  /// Says a line that is JSON already.
  pub fn text(&mut self, line: &str) -> io::Result<()> { self.0.write_all(format!("{line}\n").as_bytes()) }
}

impl Ears {
  /// Waits for the next line. It gives nothing once the daemon is gone, and passes over a line that this build does not know.
  pub fn hear(&mut self) -> io::Result<Option<Told>> {
    while let Some(line) = self.line()? {
      if let Ok(told) = serde_json::from_str(&line) {
        return Ok(Some(told));
      }
    }
    Ok(None)
  }

  /// The next line as the daemon wrote it, or nothing once the daemon is gone. One that a kill cut is none.
  pub fn line(&mut self) -> io::Result<Option<String>> {
    let mut line = String::new();
    Ok(self.0.read_line(&mut line).map(|_| line.ends_with('\n'))?.then_some(line))
  }
}

/// A new key for a [`Line`], which no other one has.
pub fn key() -> String { format!("{:016x}", RandomState::new().hash_one(Instant::now())) }
