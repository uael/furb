"""The types of the one protocol of the host, made from crates/host/protocol.schema.json by crates/xtask/python/protocol.py.

Run `cargo xtask protocol` after a change of the protocol.
"""

from typing import Literal, NotRequired, TypedDict


class Request2(TypedDict):
  """
  The records of the machine: each record of the sessions of each project that
  `workspaces.json` in the folder `config` names, the config folder of the daemon when the peer
  names none, as a window keeps its list there, and each record that a life of the daemon holds.
  """

  id: int
  verb: Literal["list"]
  config: NotRequired[str | None]


class Request3(TypedDict):
  """
  The projects of the records that `list` gives with the same config, as [`Project::of`] folds
  them, then the folder of the sessions with no project, `sessions` in the data folder of furb.
  """

  id: int
  verb: Literal["projects"]
  config: NotRequired[str | None]


class Request4(TypedDict):
  """
  The files of the folder `cwd` and of each folder in it, which a mention of the input names:
  dot files too, less what an ignore file of git leaves out, the folder `.git` and the records
  of the sessions of furb, `.furb/sessions`. A `cwd` that starts with `~` names a folder of the
  home of the user of the machine.
  """

  id: int
  verb: Literal["files"]
  cwd: str


class Request5(TypedDict):
  """
  The changes of the checkout of git that holds the folder `cwd`, against its last commit: its
  branch, each file that differs, by its path from the top of the checkout, with the lines that
  it adds and removes, and the diff of the file at `path` when the peer names one. A folder in
  no checkout has no branch and no change.
  """

  id: int
  verb: Literal["changes"]
  cwd: str
  path: NotRequired[str | None]


class Request6(TypedDict):
  """
  The models that the catalog of the machine offers to a life in the folder `cwd`, with the
  settings of the folder `config` and the claude command line at `claude`, each as `open`
  takes it, with no life: the ones of the daemon when the peer names none.
  """

  id: int
  verb: Literal["models"]
  cwd: NotRequired[str | None]
  config: NotRequired[str | None]
  claude: NotRequired[str | None]


class Request7(TypedDict):
  """
  The cards of the machine: each thread that an operator started in each record that `list`
  gives with no config. The peer then hears a frame `cards` at each change of them, until it
  leaves.
  """

  id: int
  verb: Literal["cards"]


class Request8(TypedDict):
  """
  What the peer sent in the project of a record, the newest first and each text once: what it
  sent to that record, then to each other record of the project, the record that changed last
  first. A record whose index does not agree with it gives nothing until the daemon made its
  index.
  """

  id: int
  verb: Literal["history"]
  life: str


class Request9(TypedDict):
  """
  The skills that the root of a life read last, by a read of `skills://`, in the order of their
  names: those of the record, else those of each other record of its project, the record that
  changed last first, so a new session offers the skills of the last session of its project.
  A record whose index does not agree with it gives none until the daemon made its index.
  """

  id: int
  verb: Literal["skills"]
  life: str


class Request10(TypedDict):
  """
  The skills of a life as its root finds them now, in the order of their names, each with how
  it plays: each skill that the folders of skills of its working directory, the configs and
  furb give.
  """

  id: int
  verb: Literal["plays"]
  life: str


class Request11(TypedDict):
  """
  The life of a record opened, in a folder, else in the checkout whose `.furb/sessions` holds
  it, else in the folder of its record. A life that this open makes stands on the actor, the
  roster and the skills that the peer names, reads the settings of the user in the folder
  `config` and runs the claude command line `claude` when the peer names them, as the window
  of the peer reads them, and the peer answers each request of its models in their place when
  it asks to, as a demo does.
  With `attach`, the peer attaches the life in the same step, from that place in its log, so
  the life has a holder before its grace can pass.
  """

  id: int
  verb: Literal["open"]
  life: str
  cwd: NotRequired[str | None]
  actor: NotRequired[str | None]
  roster: NotRequired[list[str] | None]
  skills: NotRequired[bool | None]
  config: NotRequired[str | None]
  claude: NotRequired[str | None]
  answers: NotRequired[bool]
  attach: NotRequired[int | None]


Request12 = TypedDict("Request12", {"id": int, "verb": Literal["attach"], "life": str, "from": int})


class Request13(TypedDict):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["detach"]
  life: str


class Request14(TypedDict):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["pin"]
  life: str
  holder: str


class Request15(TypedDict):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["unpin"]
  life: str
  holder: str


class Request16(TypedDict):
  """
  The end of a life now, whatever pins hold it, as the grace ends a life with no holder: it
  writes its image, each of its windows hears its end, and its record opens again at its tip,
  where the life takes its open work again, so an end is a pause. With `cancel`, the end is a
  kill: the operator first cancels each open work of the life, so the next life takes none.
  It is refused while a window of another peer holds the life, so no view ends a life that
  another view shows.
  """

  id: int
  verb: Literal["end"]
  life: str
  cancel: NotRequired[bool]


class Request17(TypedDict):
  """
  The delete of a session: its life ends as an end ends it, then its record and each file
  beside it that bears its name move to a folder of their own in the folder `trash` beside the
  folder of the sessions, with its scratch directory and `restore.json`, which names where each
  came from, so the session can come back. The lock file stays, empty. The answer gives the
  folder in the trash as a value. It is refused while a window of another peer holds the life,
  or another process holds the record.
  """

  id: int
  verb: Literal["delete"]
  life: str


class Request18(TypedDict):
  """
  Each operator whose window holds a life now.
  """

  id: int
  verb: Literal["presence"]
  life: str


class Request20(TypedDict):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["get"]
  life: str
  act: str


class Request21(TypedDict):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["peek"]
  life: str
  act: str


class Request22(TypedDict):
  """
  An act as the life folds it once it is done: at once when it is done, else when its done
  comes. The window that ran a word asks it of the rung of that word, and asks it again after a
  reconnect, since the record keeps the end.
  """

  id: int
  verb: Literal["ended"]
  life: str
  act: str


class Request23(TypedDict):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["transcript"]
  life: str
  on: NotRequired[str | None]
  of: NotRequired[str | None]


class Request24(TypedDict):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["turns"]
  life: str
  on: NotRequired[str | None]


class Request25(TypedDict):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["program"]
  life: str
  on: NotRequired[str | None]


class Request26(TypedDict):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["standing"]
  life: str


class Request27(TypedDict):
  """
  The share of the window of its model that the prompt of an answer filled, as `filled` of
  the engine gives it from the reply that took that answer, and nothing before an answer.
  """

  id: int
  verb: Literal["filled"]
  life: str
  act: str


class Request28(TypedDict):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["cwd"]
  life: str
  on: NotRequired[str | None]


class Request29(TypedDict):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["inspect"]
  life: str
  name: str
  on: NotRequired[str | None]


class Request30(TypedDict):
  """
  The prompts of a life that wait for an operator.
  """

  id: int
  verb: Literal["pending"]
  life: str


class Request31(TypedDict):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["prompt"]
  life: str
  shape: str
  message: str
  to: NotRequired[str | None]
  on: NotRequired[str | None]


class Request32(TypedDict):
  """
  The close of a prompt to the operator, with a line that the operator wrote.
  """

  id: int
  verb: Literal["answer"]
  life: str
  act: str
  line: str


class Request33(TypedDict):
  """
  A pause of an act or of a chain, with the cause that the operator gives.
  """

  id: int
  verb: Literal["pause"]
  life: str
  act: str
  why: NotRequired[str | None]


class Request34(TypedDict):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["wake"]
  life: str
  act: str


class Request35(TypedDict):
  """
  A cancel of an act or of a chain, with the cause that the operator gives.
  """

  id: int
  verb: Literal["cancel"]
  life: str
  act: str
  why: NotRequired[str | None]


class Request36(TypedDict):
  """
  A word that runs on a chain as a turn of the operator: each act of a person goes this way, as
  the word that `Door` gives, so the transcript shows it as it shows the act of a model.
  """

  id: int
  verb: Literal["run"]
  life: str
  word: str
  on: NotRequired[str | None]


class Request37(TypedDict):
  """
  A close of an act with a value, written as the record writes a value: `2.0` stays a float,
  and `{"is": "Refused", "args": ["why"]}` is a refusal.
  """

  id: int
  verb: Literal["close"]
  life: str
  act: str
  value: str


class Request38(TypedDict):
  """
  A fact that the process of a kit says of its own accord, as news that it learned: its kind,
  the chain or the act that it is about, and its words, each written as the record writes a
  value. A life that names `fact` in its welcome takes it.
  """

  id: int
  verb: Literal["fact"]
  life: str
  kind: str
  about: str
  words: list[str]


class Request39(TypedDict):
  """
  The names that the module of a chain binds.
  """

  id: int
  verb: Literal["names"]
  life: str
  on: NotRequired[str | None]


class Request40(TypedDict):
  """
  The models that a life offers, in place of the roster of the life, which no word can say,
  since the roster is the World's: the life then stands on them, as after a change of its
  configs, and each later birth of it keeps them.
  """

  id: int
  verb: Literal["roster"]
  life: str
  roster: list[str]


class Request42(TypedDict):
  """
  An image that the life shows, which a window draws: one of its gallery by the uri by which a
  message names it, or a file by its absolute path. It answers a value with the media type of
  the image as `media` and its bytes in base64 as `data`, or refuses what is no image.
  """

  id: int
  verb: Literal["picture"]
  life: str
  source: str


class Request43(TypedDict):
  """
  An image kept in the gallery of the life, beside its record, under the digest of its bytes:
  a PNG, a JPEG, a GIF or a WebP, in base64. It answers the text by which a message names it
  under its name, `![name](uri)`, so that the model sees it.
  """

  id: int
  verb: Literal["image"]
  life: str
  name: str
  data: str


class Request46(TypedDict):
  """
  The fact that the operator read a chain or a thread up to now, which each window and each
  later life reads in the record.
  """

  id: int
  verb: Literal["seen"]
  life: str
  about: str


class Request47(TypedDict):
  """
  The resolve of a thread of the operator: a close of each act that keeps it open, the last
  first, with the text `resolved` or with None, as its shape takes. A message on the thread
  opens it again.
  """

  id: int
  verb: Literal["resolve"]
  life: str
  thread: str


class Request48(TypedDict):
  """
  A word of the operator on the thread `on`, or on the root, that writes back at each path that
  the writes that `writes` names wrote the text that the life knew there before the first of
  them, in their order. A path that the life did not know before stays as it is, and a revert of
  writes that wrote no such path is refused. A revert of the word of a revert writes again what
  it reverted.
  """

  id: int
  verb: Literal["revert"]
  life: str
  writes: list[str]
  on: NotRequired[str | None]


class Request49(TypedDict):
  """
  A follow-up that the operator queued on a chain, or on a thread, under an entry that the
  window chose. The life sends it as a prompt of its shape and its message once the chain rests,
  on the chain, or on the thread as a message of it once the chain of the thread rests, and a
  second queue of the same entry, from any window, changes nothing.
  """

  id: int
  verb: Literal["queue"]
  life: str
  entry: str
  shape: str
  message: str
  on: NotRequired[str | None]


class Request50(TypedDict):
  """
  A follow-up taken out of its queue before the life sent it.
  """

  id: int
  verb: Literal["unqueue"]
  life: str
  entry: str


class Request51(TypedDict):
  """
  The follow-ups that wait on a chain, or on a thread, in order.
  """

  id: int
  verb: Literal["queued"]
  life: str
  on: NotRequired[str | None]


class Request52(TypedDict):
  """
  What waits for the operator in a life, with each notice that the window still shows.
  """

  id: int
  verb: Literal["desk"]
  life: str
  notices: NotRequired[list[str]]


class Request53(TypedDict):
  """
  The threads of a chain with their meaning, now or as they stood just after a moment. `read`
  is the place up to which the window read the chain, from which the runs of notes count the
  ones not yet read; none reads nothing.
  """

  id: int
  verb: Literal["threads"]
  life: str
  on: NotRequired[str | None]
  at: NotRequired[int | None]
  read: NotRequired[int | None]


class Request54(TypedDict):
  """
  The threads of every chain of a life but those it names, as one tree in the order of the
  list of the threads, now or as they stood just after a moment.
  """

  id: int
  verb: Literal["rail"]
  life: str
  hidden: NotRequired[list[str]]
  at: NotRequired[int | None]


class Request56(TypedDict):
  """
  The acts of a life as they stood just after a moment, each with its meaning then.
  """

  id: int
  verb: Literal["as_of"]
  life: str
  at: int


class Request57(TypedDict):
  """
  A page of a thread of a life, its prompt: the exchanges before the one at `before`, or
  before the end, at most `limit` of them, the newest page first, now or as they stood just
  after the moment `at`. The page of the end of now also makes the peer hear a frame `thread`
  at each change of that thread, until it reads the end of another thread or leaves: a peer
  reads one thread at a time.
  """

  id: int
  verb: Literal["thread"]
  life: str
  thread: str
  before: NotRequired[int | None]
  limit: int
  at: NotRequired[int | None]


class Request58(TypedDict):
  """
  Each moment of a life at which an act began or ended, in order.
  """

  id: int
  verb: Literal["moments"]
  life: str
  on: NotRequired[str | None]
  """
    The chain whose acts give the moments, or the thread whose page shows the acts that give
    them; none gives those of the whole life.
    """


class Request59(TypedDict):
  """
  Each chain of a life in time, in the order the chains began.
  """

  id: int
  verb: Literal["tracks"]
  life: str


class Request62(TypedDict):
  """
  The place of the daemon given to the daemon of a new build: each life written to its image
  and ended, and the lives with their pins in the answer, once the daemon stopped to
  listen.
  """

  id: int
  verb: Literal["handover"]
  monty: NotRequired[str | None]
  """
    The Monty of the new build, as a record names it: each life of a daemon on another one
    first crosses to it. None from a build that names none.
    """


class Request67(TypedDict):
  """
  The end of a view in its window.
  """

  id: int
  verb: Literal["view.dispose"]
  viewer: str


class Request68(TypedDict):
  """
  The accounts of the claude command line that the configs of the folder `cwd` give, with the
  settings of the folder `config`, with no life: the ones of the daemon when the peer names
  none. They stand in the order that a new conversation tries them, each with what claude last
  told of its limits. Configs that name no account give none.
  """

  id: int
  verb: Literal["accounts"]
  cwd: NotRequired[str | None]
  config: NotRequired[str | None]


type Kind = Literal["window", "skill", "daemon"]
"""
What a peer is: a window of an operator, the process of a skill, or the daemon of a new build,
which asks the handover.
"""


type Role = Literal["read", "write"]
"""
What a peer may do: read a life, or read and write it. Write holds each right of read.
"""


class Hello(TypedDict):
  """
  The first frame of a peer: the protocol that it speaks, its kind, its name, which is the name
  of a skill, or for a daemon that asks the handover the record of the life that asked its
  build, and the role that it asks. The daemon gives the peer the lesser of that role and the
  role that its transport proved, so a peer asks `read` to be a reader on any transport. With no
  role, the peer has the role that its transport proved.
  """

  protocol: int
  kind: Kind
  name: NotRequired[str | None]
  role: NotRequired[Role | None]


class Draft(TypedDict):
  """
  Where a person writes a draft: in a thread, or for a new thread when it names none.
  """

  on: NotRequired[str | None]


class Config1(TypedDict):
  """
  Each key of the configs with the value that wins for it and its layer.
  """

  action: Literal["get"]


type Layer = Literal["user", "project", "local"]
"""
A layer of the configs, from the one that wins least to the one that wins most.
"""


type Login = Literal["codex", "openrouter"]
"""
A provider whose models need a sign-in that its machine keeps for its user, outside each
project. A peer that names none asks codex, as each peer did before `openrouter` came.
"""


class Shown(TypedDict):
  """
  How many of the last prompts of a thread, and of the last rungs of each ladder, show.
  """

  prompts: int
  rungs: int


class Failure1(TypedDict):
  """
  A usage limit of the account, with the second of the epoch at which it ends when the peer
  knows it. The life asks again at that end, or every five minutes when it is not known, and no
  such wait is an attempt.
  """

  kind: Literal["limit"]
  until: NotRequired[int | None]


class Failure2(TypedDict):
  """
  A cause that passes. The life asks again after the wait of its backoff, until its attempts
  are spent.
  """

  kind: Literal["transient"]


class Failure3(TypedDict):
  """
  A sign in that failed or ended. The life asks again every minute, and at once at a stand.
  """

  kind: Literal["signed_out"]


class Failure4(TypedDict):
  """
  A request that does not fit the context of the model. The life refuses it as an Overflow, and
  does not ask it again.
  """

  kind: Literal["overflow"]


type Failure = Failure1 | Failure2 | Failure3 | Failure4
"""
The kind of a failure of a request of a model, which says what the life does of it.
"""


class Bill(TypedDict):
  """
  What a request of a model read and wrote so far, and who pays it.
  """

  usage: list[float]
  """
    The usage in the form of the one of a turn: the tokens that the request read, the cache among
    them, those that it wrote, those read from and written to the cache, and its dollars at list
    price.
    """
  account: NotRequired[str | None]
  """
    The account that serves the request, by its name and never by its token.
    """
  subscription: NotRequired[bool]
  """
    Whether a subscription pays the request, so its dollars bill no one.
    """


class Slot1(TypedDict):
  """
  Where a window shows a view. The dock follows the chain that it names, and the row, the detail
  and the mark follow the chain of the act that they name. The sidebar, the footer, a screen and
  an overlay follow the life.
  """

  slot: Literal["dock"]
  on: str


class Slot2(TypedDict):
  """
  A section of the sidebar.
  """

  slot: Literal["sidebar"]


class Slot3(TypedDict):
  """
  The row of one act, of a kind that the skill draws.
  """

  slot: Literal["row"]
  act: str


class Slot4(TypedDict):
  """
  The detail of one act, of a kind that the skill draws.
  """

  slot: Literal["detail"]
  act: str


class Slot5(TypedDict):
  """
  A mark in the feed, after one act, of a kind that the skill marks.
  """

  slot: Literal["mark"]
  act: str


class Slot6(TypedDict):
  """
  Where a window shows a view. The dock follows the chain that it names, and the row, the detail
  and the mark follow the chain of the act that they name. The sidebar, the footer, a screen and
  an overlay follow the life.
  """

  slot: Literal["footer"]


class Slot7(TypedDict):
  """
  Where a window shows a view. The dock follows the chain that it names, and the row, the detail
  and the mark follow the chain of the act that they name. The sidebar, the footer, a screen and
  an overlay follow the life.
  """

  slot: Literal["screen"]


class Slot8(TypedDict):
  """
  Where a window shows a view. The dock follows the chain that it names, and the row, the detail
  and the mark follow the chain of the act that they name. The sidebar, the footer, a screen and
  an overlay follow the life.
  """

  slot: Literal["overlay"]


type Slot = Slot1 | Slot2 | Slot3 | Slot4 | Slot5 | Slot6 | Slot7 | Slot8
"""
Where a window shows a view. The dock follows the chain that it names, and the row, the detail
and the mark follow the chain of the act that they name. The sidebar, the footer, a screen and
an overlay follow the life.
"""


class Node5(TypedDict):
  """
  One node of a view, under an id that an event names.
  """

  id: str
  node: Literal["input"]
  value: str
  hint: NotRequired[str | None]
  inert: NotRequired[bool]
  """
    A node that acts is inert in the window of a peer that only reads: it draws and takes no
    gesture.
    """


class Node6(TypedDict):
  """
  One node of a view, under an id that an event names.
  """

  id: str
  node: Literal["button"]
  label: str
  inert: NotRequired[bool]


class Node7(TypedDict):
  """
  A node that takes the hold of the space bar while its view shows, with the [`Gesture`] of each
  turn of the hold. A tap of the bar still types a space, and a click on the label presses the
  node.
  """

  id: str
  node: Literal["hold"]
  label: str
  inert: NotRequired[bool]


class Node8(TypedDict):
  """
  A command that a slash at the start of a message offers by its name, with what it does. It
  draws nothing. A message `/<name> <text>` goes to the node alone, as a [`Gesture::Submit`]
  whose value is the text, and never to a session.
  """

  id: str
  node: Literal["command"]
  name: str
  says: str
  inert: NotRequired[bool]


class Node9(TypedDict):
  """
  The share of the work that is done, from 0 to 1, or none while it is not known.
  """

  id: str
  node: Literal["progress"]
  done: NotRequired[float | None]


class Node10(TypedDict):
  """
  One node of a view, under an id that an event names.
  """

  id: str
  node: Literal["code"]
  text: str
  language: NotRequired[str | None]


class Node11(TypedDict):
  """
  A diff in the unified form.
  """

  id: str
  node: Literal["diff"]
  text: str


class Node12(TypedDict):
  """
  One node of a view, under an id that an event names.
  """

  id: str
  node: Literal["markdown"]
  text: str


type Axis = Literal["row", "column"]
"""
The way a box lays out its children.
"""


type Tone = Literal["text", "muted", "faint", "accent", "success", "warning", "danger"]
"""
The tone of a run, which each window gives its own color.
"""


type Gesture = Literal["press", "change", "submit", "hold", "release", "cancel"]
"""
What a person does to a node. A [`Shape::Hold`] takes `hold` when he holds the space bar,
`release` when he lets it go, and `cancel` when he presses Escape while he holds it.
"""


class Effect1(TypedDict):
  """
  A page to open. A window opens its settings on the keys of a kit for `settings://<kit>`.
  """

  effect: Literal["open"]
  url: str


class Effect2(TypedDict):
  """
  What a skill asks of a window.
  """

  effect: Literal["draft"]
  text: str


class Effect3(TypedDict):
  """
  What a skill asks of a window.
  """

  effect: Literal["notice"]
  text: str


class Effect4(TypedDict):
  """
  The text of a hold of a [`Shape::Hold`] of the view: above the input while it is not done,
  then at the caret where the hold began, once it is done.
  """

  effect: Literal["spoken"]
  text: str
  done: bool


class Effect5(TypedDict):
  """
  The level of the microphone during a hold of a [`Shape::Hold`] of the view, from 0, silence,
  to 100, the loudest.
  """

  effect: Literal["level"]
  level: int


type Effect = Effect1 | Effect2 | Effect3 | Effect4 | Effect5
"""
What a skill asks of a window.
"""


class Frame5(TypedDict):
  """
  The role that the peer holds now, pushed when a change of the access list moved it, so a
  window shows what its login may do for its whole life, not only at its welcome.
  """

  frame: Literal["granted"]
  role: Role


class Frame7(TypedDict):
  """
  How far the daemon stands in the index of the cards of a record that no life holds, pushed to
  each peer that asked the cards while the daemon reads the record: the thousandths of the read
  done, of 1000, which never go back. The frame with `done` equal to `of` comes before the frame
  `cards` of the record.
  """

  frame: Literal["indexing"]
  life: str
  done: int
  of: int


class Frame11(TypedDict):
  """
  The state of the sign-in of codex that this peer asked, pushed at each change of the state,
  so no window asks it again: the word of the state, the browser address while it waits, the
  code to enter there for a sign-in from a device, and what to tell the operator when it needs
  him or failed.
  """

  frame: Literal["sign_in"]
  provider: NotRequired[Login]
  state: str
  url: NotRequired[str | None]
  code: NotRequired[str | None]
  message: NotRequired[str | None]


class Frame12(TypedDict):
  """
  A request of a model of a life that the peer answers: its number, and the request with the
  actor, the chain, the system prompt, the messages and the settings.
  """

  frame: Literal["ask"]
  life: str
  ask: int
  request: object


class Frame13(TypedDict):
  """
  A request that the peer answers, by its number, ended before its turn, as at a line that is no
  Python or by a cancel: the life takes no more of it, so the peer ends its work.
  """

  frame: Literal["unasked"]
  life: str
  ask: int


class Frame14(TypedDict):
  """
  The skills attached to a life, each by its name, which a window mounts a view of: pushed to
  each window of the life when it attaches, and after each attach and each end of a skill.
  """

  frame: Literal["served"]
  life: str
  skills: list[str]


class Frame15(TypedDict):
  """
  A view that a window mounts in a slot of a life, which the process of a skill serves.
  """

  frame: Literal["view.mount"]
  viewer: str
  life: str
  slot: Slot
  skill: str


class Frame17(TypedDict):
  """
  What a person did to a node of a view, with the value of an input.
  """

  frame: Literal["view.event"]
  viewer: str
  node: str
  kind: Gesture
  value: NotRequired[str | None]


class Frame18(TypedDict):
  """
  What a skill asks of the one window of a view.
  """

  frame: Literal["view.effect"]
  viewer: str
  effect: Effect


class Frame19(TypedDict):
  """
  The end of a view in its window.
  """

  frame: Literal["view.dispose"]
  viewer: str


class Answer1(TypedDict):
  """
  What a verb comes to.
  """

  answer: Literal["done"]


class Answer11(TypedDict):
  """
  The name of the act that the verb made.
  """

  answer: Literal["act"]
  data: str


class Answer12(TypedDict):
  """
  What a verb comes to.
  """

  answer: Literal["value"]
  data: object


class Answer13(TypedDict):
  """
  What a verb comes to.
  """

  answer: Literal["values"]
  data: list[object]


class Data1(TypedDict):
  kind: str
  repr: str
  value: object


class Answer14(TypedDict):
  """
  A name of a module: the name of its type, its representation, and its value as JSON. The read
  runs no code of the life, so a value whose own representation is code of the life shows by
  its fields, as a debugger shows it.
  """

  answer: Literal["inspected"]
  data: Data1


class Answer22(TypedDict):
  """
  Each moment at which an act began or ended.
  """

  answer: Literal["moments"]
  data: list[int]


class Peer(TypedDict):
  """
  A peer as the daemon knows it after its hello: its operator, the login that its transport
  proved, its role, its kind, and the name of a skill. No window is named apart from its
  operator, so two windows of one operator are one operator.
  """

  operator: str
  role: Role
  kind: Kind
  name: NotRequired[str | None]


class Folders(TypedDict):
  """
  The folders of a life that a kit reads: the folder of its project, the config folder of its
  user, and the folder of its images, which a kit writes an image to as a turn names it.
  """

  project: str
  config: str
  images: NotRequired[str | None]


class Listed(TypedDict):
  """
  A record of the machine: the main checkout of the project whose sessions hold it, when the
  list names one, else the checkout whose `.furb/sessions` holds a record that a life holds,
  the second of the epoch of the last write of the record, when the disk holds it,
  whether a life of the daemon holds it now, whether that life lives and does not
  end, whether a window holds that life, and the name of its session while a life holds it: the
  one that the operator said last on the root, which wins, else the one that the skill naming
  gave. An empty name takes the default name again.
  """

  life: str
  project: NotRequired[str | None]
  used: NotRequired[int | None]
  held: bool
  open: bool
  watched: NotRequired[bool]
  """
    Whether a window of any connection holds the life now: a pin holds it with no window.
    """
  pins: NotRequired[list[str]]
  """
    The holder of each pin of the life, so a life that only a pin holds stands in the background,
    and a life with no holder, which ends at its grace, does not.
    """
  name: NotRequired[str | None]


class Project(TypedDict):
  """
  A project of the machine: its main checkout, the count of the records of its sessions, the
  second of the epoch of the last write of one of them, and whether the folder holds instead the
  sessions that stand in no project, each in a folder of its own that a window names in it.
  """

  folder: str
  sessions: int
  used: NotRequired[int | None]
  detached: NotRequired[bool]


class Model(TypedDict):
  """
  A model that the catalog of a machine offers: the name that a stand takes, the levels of effort
  that it takes, the level that a life takes when its actor names none, the tokens of its window,
  and whether it sees images.
  """

  name: str
  efforts: list[str]
  effort: NotRequired[str | None]
  window: int
  images: bool


class Files(TypedDict):
  """
  The files of a folder: the path of each from the folder, in the order of a walk by name, and
  whether more files stand there than the daemon gives.
  """

  paths: list[str]
  more: bool


type Change = Literal["added", "modified", "deleted", "renamed"] | Literal["untracked"]
"""
How a file differs from the last commit.
"""


class Lines(TypedDict):
  """
  The lines that a checkout adds and removes against the point where its branch leaves the
  default branch of its remote, its tree included.
  """

  added: int
  removed: int


class Pull(TypedDict):
  """
  The pull request of the branch of a checkout: its number, its title, its address, the lines
  that it adds and removes, and how many of its checks fail, wait and pass.
  """

  number: int
  title: str
  url: str
  added: int
  removed: int
  failing: int
  pending: int
  passing: int


Standing1 = TypedDict("Standing1", {"is": Literal["asks"], "of": NotRequired[str | None]})


Standing2 = TypedDict("Standing2", {"is": Literal["failed"]})


Standing3 = TypedDict("Standing3", {"is": Literal["paused"], "by": str, "of": NotRequired[str]})


Standing4 = TypedDict("Standing4", {"is": Literal["thinks"]})


Standing5 = TypedDict("Standing5", {"is": Literal["runs"]})


Standing6 = TypedDict("Standing6", {"is": Literal["waits"]})


Standing7 = TypedDict("Standing7", {"is": Literal["delegates"]})


Standing8 = TypedDict("Standing8", {"is": Literal["stopped"]})


Standing9 = TypedDict("Standing9", {"is": Literal["rests"]})


Standing10 = TypedDict("Standing10", {"is": Literal["resolved"]})


type Standing = (
  Standing1 | Standing2 | Standing3 | Standing4 | Standing5 | Standing6 | Standing7 | Standing8 | Standing9 | Standing10
)
"""
How the thread of a card stands. It asks one member by his login, or each operator. A pause
names who said it and the act or the chain that it holds, which a wake names. A thread whose
model closed its prompt is resolved, and one that a cancel ended is stopped. An open thread
waits while a timed wait of it runs with no other work, and rests while nothing of it runs, so
only a new fact for it, such as a message, asks its model again.
"""


class Awaited(TypedDict):
  """
  An act that the work of a thread awaits: its name, what it is as a person reads it, and the
  millisecond of the epoch at which the host saw it begin. A host that opened the life after the
  act began saw it begin at that open, and a fold of a record with no life knows no time.
  """

  act: str
  what: str
  began: NotRequired[int | None]


class Sent(TypedDict):
  """
  What an operator sent to a life: a message, or a word of Python, with the site that sent it,
  `operator` or `operator/<login>`.
  """

  by: str
  text: str
  python: NotRequired[bool]


Skill = TypedDict(
  "Skill",
  {
    "name": str,
    "description": str,
    "plays": NotRequired[bool],
    "on": NotRequired[bool],
    "default": NotRequired[bool],
    "turned_by": NotRequired[object],
    "from": NotRequired[str],
  },
)


class Present(TypedDict):
  """
  An operator whose window holds a life now: the operator, the greatest role of his windows,
  the draft that he writes, when one of his windows writes one, and how many of his windows hold
  the life, so a window knows whether it is the last view of the life.
  """

  operator: str
  role: Role
  writes: NotRequired[Draft | None]
  windows: NotRequired[int]


class Handed(TypedDict):
  """
  A life that a daemon gave at its handover: its record, its folder, and the holder of each pin.
  """

  life: str
  cwd: str
  pins: list[str]


class Tick(TypedDict):
  """
  A value of a list of a Literal: as the operator reads it, and as the line of the list writes it.
  """

  shown: str
  json: str


type State = Literal[
  "asks", "unread", "failed", "paused", "thinks", "runs", "waits", "delegates", "done", "cancelled", "idle"
]
"""
The state of work: it asks the operator, it ended while the operator looked away, it failed, a
pause holds it, its model thinks or writes its word, a word or a command of it runs, it waits
for a timed wait alone, its word awaits a prompt on another chain, it ended well, a cancel ended
it, or it rests. The order is the order of the roll-up. Only a window says unread, since only
it knows what its operator saw.
"""


type Origin = Literal["operator", "rung", "ear"]
"""
Who made the prompt of a thread: the operator, a rung of a word, or an ear.
"""


class Aside1(TypedDict):
  """
  A notice of the round: a prompt of None that a rung or a chain made, which no one answers, as
  the end notice of an act that stands in no thread of the chain, a stall that the watch of
  the daemon tells, or the question of the act that names the session.
  """

  aside: Literal["notice"]


class Aside2(TypedDict):
  """
  What a word of the operator told the chain: a prompt of None that a rung of his made, or the
  end notice of a rung that stands in no thread.
  """

  aside: Literal["rung"]


class Aside3(TypedDict):
  """
  A wake of the chain: a prompt of None that an ear or a verb of the round made.
  """

  aside: Literal["wake"]


Aside4 = TypedDict("Aside4", {"aside": Literal["question"], "from": str})


class Aside5(TypedDict):
  """
  The work of an agent: a prompt that a rung made on a chain under its own, when that rung
  stands in no thread, as a command of the operator runs its word. It is no thread of the
  operator and never takes an unread mark of his.
  """

  aside: Literal["agent"]


type Aside = Aside1 | Aside2 | Aside3 | Aside4 | Aside5
"""
What a prompt of a chain is that is no conversation, which the feed of its chain draws as what
it is and the list of its threads leaves out.
"""


class NoteRun(TypedDict):
  """
  A run of notes: the asides of a chain that are no question and follow one another in its feed
  with no card of another kind between them, which a window draws as one block. `unread` counts
  the notes that began or ended after the place up to which the operator read the chain.
  """

  prompts: list[str]
  count: int
  unread: int


class Attention(TypedDict):
  """
  What a tree of threads says to the operator, counted by thread.
  """

  asks: int
  failed: int
  paused: int
  unread: int


class Rung1(TypedDict):
  """
  A step, with the steps under it after it, each one level deeper.
  """

  type: Literal["step"]
  id: str
  depth: int


class Rung2(TypedDict):
  """
  The rungs in a row that one maker wrote on the chain with no word of its own, as the words of
  the skills and the setup of a chain.
  """

  type: Literal["ear"]
  rungs: list[str]
  depth: int


class Rung3(TypedDict):
  """
  A fold of `count` earlier steps of a level, from the step `head`, with the kinds of the steps
  that it holds in the order they first come. `key` opens it: prompts: or rungs: and the act
  that the steps stand under, or the chain at the top.
  """

  type: Literal["more"]
  head: str
  depth: int
  count: int
  of: str
  key: str
  heads: list[str]


type Rung = Rung1 | Rung2 | Rung3
"""
One line of a ladder, in the order that the window draws it.
"""


class Maker1(TypedDict):
  """
  Who made an act, as a window names it: the operator, a member who answers as him by his login,
  a model with its effort when its actor names one, a skill, or the engine itself.
  """

  role: Literal["operator"]


class Maker2(TypedDict):
  """
  Who made an act, as a window names it: the operator, a member who answers as him by his login,
  a model with its effort when its actor names one, a skill, or the engine itself.
  """

  role: Literal["member"]
  operator: str


class Maker3(TypedDict):
  """
  Who made an act, as a window names it: the operator, a member who answers as him by his login,
  a model with its effort when its actor names one, a skill, or the engine itself.
  """

  role: Literal["model"]
  model: str
  effort: NotRequired[str | None]


class Maker4(TypedDict):
  """
  Who made an act, as a window names it: the operator, a member who answers as him by his login,
  a model with its effort when its actor names one, a skill, or the engine itself.
  """

  role: Literal["skill"]


class Maker5(TypedDict):
  """
  Who made an act, as a window names it: the operator, a member who answers as him by his login,
  a model with its effort when its actor names one, a skill, or the engine itself.
  """

  role: Literal["engine"]


type Maker = Maker1 | Maker2 | Maker3 | Maker4 | Maker5
"""
Who made an act, as a window names it: the operator, a member who answers as him by his login,
a model with its effort when its actor names one, a skill, or the engine itself.
"""


class Phase1(TypedDict):
  """
  Where an act stands: asked, started by the ear that owns it, or done, with what it came to.
  """

  phase: Literal["asked"]


class Phase2(TypedDict):
  """
  Where an act stands: asked, started by the ear that owns it, or done, with what it came to.
  """

  phase: Literal["started"]


class Phase3(TypedDict):
  """
  Where an act stands: asked, started by the ear that owns it, or done, with what it came to.
  """

  phase: Literal["done"]
  value: object


type Phase = Phase1 | Phase2 | Phase3
"""
Where an act stands: asked, started by the ear that owns it, or done, with what it came to.
"""


class Pause(TypedDict):
  """
  A pause, as its fact holds it: the act or the chain that it names, which a wake names to end it,
  who said it, and the cause that it gave.
  """

  of: NotRequired[str]
  by: str
  why: NotRequired[object]


class RunState1(TypedDict):
  """
  How the word of a rung ran: it runs or waits for its word, it ran, or a fault or a cancel ended
  it, each with what a person reads.
  """

  run: Literal["running"]


class RunState2(TypedDict):
  """
  How the word of a rung ran: it runs or waits for its word, it ran, or a fault or a cancel ended
  it, each with what a person reads.
  """

  run: Literal["done"]


class RunState3(TypedDict):
  """
  How the word of a rung ran: it runs or waits for its word, it ran, or a fault or a cancel ended
  it, each with what a person reads.
  """

  run: Literal["failed"]
  reason: str


class RunState4(TypedDict):
  """
  How the word of a rung ran: it runs or waits for its word, it ran, or a fault or a cancel ended
  it, each with what a person reads.
  """

  run: Literal["cancelled"]
  reason: str


type RunState = RunState1 | RunState2 | RunState3 | RunState4
"""
How the word of a rung ran: it runs or waits for its word, it ran, or a fault or a cancel ended
it, each with what a person reads.
"""


class Read(TypedDict):
  """
  What an answer of a model read: the tokens of its whole prompt, and of them those that it read
  from the cache and those that it wrote to it.
  """

  tokens: int
  cached: int
  written: int


class Began(TypedDict):
  """
  A thread of a chain: its prompt, the moment it began, the chain whose word asked it, none when
  the operator or the chain itself asked it, the moment its prompt ended, none while it lives,
  and the first line of its message, so a window draws a prompt between two chains as a link.
  """

  prompt: str
  at: int
  by: NotRequired[str | None]
  ended: NotRequired[int | None]
  says: NotRequired[str]


Mark1 = TypedDict("Mark1", {"is": Literal["ran"]})


Mark2 = TypedDict("Mark2", {"is": Literal["waits"]})


Mark4 = TypedDict("Mark4", {"is": Literal["asks"]})


Mark6 = TypedDict("Mark6", {"is": Literal["failed"], "why": str})


Mark7 = TypedDict("Mark7", {"is": Literal["stopped"], "at": NotRequired[int | None]})


type Work = Literal["writes", "command", "agent"]
"""
What a line that runs waits for: its model that writes it, a command or a wait, or an agent.
"""


class Retrying(TypedDict):
  """
  A call of a model that failed for a cause that passes, so its provider asks the model again:
  the attempt that comes, the most attempts of the call, the seconds that the provider waits
  before that attempt and the second of the epoch at which it comes, and why the attempt before
  it failed. What the model wrote before is void.
  """

  attempt: int
  most: int
  wait: int
  at: int
  why: str


class Output(TypedDict):
  """
  What a command that a line awaited wrote, as it writes it and once it ended: its last lines,
  those of its stdout then those of its stderr, each as a terminal shows it, how many lines came
  before them, and the seconds that it took once it ended, counted from milliseconds, which a
  host that opened the life after the command began does not know.
  """

  tail: list[str]
  more: int
  took: NotRequired[int | None]
  acts: NotRequired[list[str]]
  """
    The name of each command whose lines these are, in the order that the line made them, from
    which a window asks what each wrote whole.
    """


class Made1(TypedDict):
  """
  What an act that a line made came to: it works, it failed, or it is done with a value, as a
  literal of python cut to `LITERAL` characters.
  """

  made: Literal["works"]


class Made2(TypedDict):
  """
  What an act that a line made came to: it works, it failed, or it is done with a value, as a
  literal of python cut to `LITERAL` characters.
  """

  made: Literal["failed"]


class Made3(TypedDict):
  """
  What an act that a line made came to: it works, it failed, or it is done with a value, as a
  literal of python cut to `LITERAL` characters.
  """

  made: Literal["done"]
  value: str


type Made = Made1 | Made2 | Made3
"""
What an act that a line made came to: it works, it failed, or it is done with a value, as a
literal of python cut to `LITERAL` characters.
"""


class Written(TypedDict):
  """
  What a write of a file that a line made changed: the name of its act, the path of the file, the
  lines that it added and removed against the text of the path that the life knew before it, from
  a read or a write of the path, and the first `DIFF` lines of their diff, as git writes a unified
  diff with one line around each change but the header of its first hunk, with the count of the
  lines past them. A write of a path that the life did not know before counts each of its lines as
  added, and is not `known`, since the life does not know what stood there.
  """

  act: str
  path: str
  added: int
  removed: int
  known: bool
  diff: list[str]
  more: int


class Thought(TypedDict):
  """
  What a model thought before it wrote: the millisecond of the epoch at which it began to think,
  as the host saw it begin, and in how many seconds it thought, which is none while it thinks.
  """

  text: str
  began: int
  took: NotRequired[int | None]


class Resolved(TypedDict):
  by: Maker


class Saying2(TypedDict):
  """
  What a said is. A question holds the shape that its answer takes, which `choices`, `ticks` and
  `hint` of the view read, and what answered it once it is closed: it is open until then. A
  resolve is the close of a message by a person, who it was, which no model answered.
  """

  resolved: Resolved


Reply1 = TypedDict("Reply1", {"is": Literal["value"], "text": str})


Reply2 = TypedDict("Reply2", {"is": Literal["refused"], "text": str})


Reply3 = TypedDict("Reply3", {"is": Literal["withdrawn"], "text": str | None})


type Reply = Reply1 | Reply2 | Reply3
"""
What a question came to: a value, as a person reads it, a refusal with its reason, or its
withdrawal, when a cancel ended it before anyone answered, with the reason that the cancel gave.
"""


class Where1(TypedDict):
  """
  A line of the file, or the lines from it: its number in the file after the change, or before
  it for a line that the change removed, and its text then, one line of the quote for each line.
  """

  kind: Literal["line"]
  line: int
  before: bool
  quote: str


class Where2(TypedDict):
  """
  The whole folder.
  """

  kind: Literal["folder"]


type Where = Where1 | Where2
"""
Where an anchor stands in its path.
"""


class Context(TypedDict):
  """
  The context of a chain at its last answer: what that answer read, none while no answer read the
  chain that it stands as now, as after a compaction, the window that the roster of the standing
  offers the actor of its last answer, none when the roster holds no such actor, and the dollars
  of each answer on the chain and on each chain that it jumped from, each at the list price of its
  model, so a compaction keeps what the thread cost, with the part that no one bills, and whether
  a compaction of the chain runs: a choice of the kit compaction or a jump that is not done.
  """

  read: NotRequired[Read | None]
  window: NotRequired[int | None]
  dollars: float
  unbilled: NotRequired[float]
  """
    The part of the dollars that a subscription paid, so no one bills it.
    """
  compacting: NotRequired[bool]


class Used(TypedDict):
  """
  What an account used of one window of its plan: the name of the window, as `five_hour`, the
  hundredths used, and the second of the epoch when the window resets.
  """

  window: str
  percent: int
  resets: NotRequired[int | None]


class ProtocolError1(TypedDict):
  """
  The hello names another protocol, and the daemon closes the peer.
  """

  error: Literal["protocol"]
  ours: int
  theirs: int


class ProtocolError2(TypedDict):
  """
  The first frame of the peer was no hello, and the daemon closes the peer.
  """

  error: Literal["first"]


class ProtocolError3(TypedDict):
  """
  A second hello of the same peer.
  """

  error: Literal["again"]


class ProtocolError4(TypedDict):
  """
  Why the daemon refuses a frame of a peer. It crosses the protocol as data, beside its text.
  """

  error: Literal["role"]
  needs: Role
  has: Role


class ProtocolError5(TypedDict):
  """
  A frame that is no frame of the protocol, with what the reader found.
  """

  error: Literal["unread"]
  why: str


class ProtocolError6(TypedDict):
  """
  A frame past the bound, and the daemon closes the peer.
  """

  error: Literal["large"]
  bound: int


class ProtocolError7(TypedDict):
  """
  The daemon or the life refused the verb, with why.
  """

  error: Literal["refused"]
  why: str


class ProtocolError8(TypedDict):
  """
  The daemon gave its place to the daemon of a new build, or stops.
  """

  error: Literal["stopped"]


class ProtocolError9(TypedDict):
  """
  Why the daemon refuses a frame of a peer. It crosses the protocol as data, beside its text.
  """

  error: Literal["closed"]
  life: str


class ProtocolError10(TypedDict):
  """
  A life is named by the absolute path of its record, the same for each peer.
  """

  error: Literal["relative"]
  life: str


class ProtocolError11(TypedDict):
  """
  Why the daemon refuses a frame of a peer. It crosses the protocol as data, beside its text.
  """

  error: Literal["unattached"]
  life: str


class ProtocolError12(TypedDict):
  """
  A peer may not end a life that the window of another peer shows.
  """

  error: Literal["shown"]
  life: str


class ProtocolError13(TypedDict):
  """
  Why the daemon refuses a frame of a peer. It crosses the protocol as data, beside its text.
  """

  error: Literal["unpinned"]
  life: str
  holder: str


class ProtocolError14(TypedDict):
  """
  A turn or a write for a request of a model that the life does not wait for.
  """

  error: Literal["unasked"]
  life: str
  ask: int


class ProtocolError15(TypedDict):
  """
  A turn or a write for a request of a model that another peer answers: only the peer that
  opened the life with `answers` speaks for its requests.
  """

  error: Literal["foreign"]
  life: str
  ask: int


class ProtocolError16(TypedDict):
  """
  A turn for a life whose models no peer answers.
  """

  error: Literal["answerless"]
  life: str


class ProtocolError17(TypedDict):
  """
  An open with `answers` of a life whose models a peer that lives answers already.
  """

  error: Literal["answering"]
  life: str


class ProtocolError18(TypedDict):
  """
  A frame of a view that only a window says, or only a skill, and the peer is of another kind.
  """

  error: Literal["speaker"]
  needs: Kind
  has: Kind


class ProtocolError19(TypedDict):
  """
  A skill says its name at its hello, since a window mounts the views of a skill by it.
  """

  error: Literal["nameless"]


class ProtocolError20(TypedDict):
  """
  Why the daemon refuses a frame of a peer. It crosses the protocol as data, beside its text.
  """

  error: Literal["no_skill"]
  life: str
  skill: str


class ProtocolError21(TypedDict):
  """
  A view belongs to the window that mounted it and to the skill that serves it, and to no other
  peer.
  """

  error: Literal["unmounted"]
  viewer: str


class ProtocolError22(TypedDict):
  """
  A viewer names one view of the daemon.
  """

  error: Literal["mounted"]
  viewer: str


type ProtocolError = (
  ProtocolError1
  | ProtocolError2
  | ProtocolError3
  | ProtocolError4
  | ProtocolError5
  | ProtocolError6
  | ProtocolError7
  | ProtocolError8
  | ProtocolError9
  | ProtocolError10
  | ProtocolError11
  | ProtocolError12
  | ProtocolError13
  | ProtocolError14
  | ProtocolError15
  | ProtocolError16
  | ProtocolError17
  | ProtocolError18
  | ProtocolError19
  | ProtocolError20
  | ProtocolError21
  | ProtocolError22
)
"""
Why the daemon refuses a frame of a peer. It crosses the protocol as data, beside its text.
"""


class Event1(TypedDict):
  """
  One fact that the life said, as JSON reads it: each fact of the record that the life said
  again as it opened, then each fact that it said after.
  """

  event: Literal["fact"]
  data: object


class Data2(TypedDict):
  rung: str
  chain: str
  text: str
  thinking: str


class Event3(TypedDict):
  """
  What a model added to its text and to its thought, as it writes the reply of a rung on a
  chain. It is no fact, and the turn of the reply holds all of it.
  """

  event: Literal["text"]
  data: Data2


class Data3(TypedDict):
  rung: str
  chain: str
  retry: Retrying


class Event4(TypedDict):
  """
  A call of a model that failed for a cause that passes, as it writes the reply of a rung on a
  chain, and the retry of its provider after a wait. What the model wrote for the rung before
  it is void. It is no fact.
  """

  event: Literal["retried"]
  data: Data3


class Event6(TypedDict):
  """
  A report of the life that no model reads, one line.
  """

  event: Literal["notice"]
  data: str


class Event7(TypedDict):
  """
  A chain whose queries give another answer now, once each fact that changed it was told.
  """

  event: Literal["changed"]
  data: str


class Event8(TypedDict):
  """
  The life told the past of its record and is born on it, with no fault: each event after it
  is of the birth, which tells each chain, its turns and each open prompt again as it stood.
  """

  event: Literal["reborn"]
  data: str | None


class Event9(TypedDict):
  """
  The end of the life, with the fault that ended it, or none when a client ended it. It is the
  last event.
  """

  event: Literal["ended"]
  data: str | None


class FollowUp(TypedDict):
  """
  One follow-up that waits on a chain: its entry, which the window that queued it chose, the
  thread that it goes to as a message, none for a new thread of the chain, the shape that its
  prompt wants, its message, and why its send failed, when it did. A follow-up that failed holds
  the queue of its chain until the operator takes it out.
  """

  entry: str
  chain: str
  thread: NotRequired[str | None]
  shape: str
  message: str
  failed: NotRequired[str | None]


type Stage = Literal["recall", "find", "cross", "models", "read", "seed", "boot", "log"]
"""
A stage of the open of a life, in the order that an open passes them. An open skips a stage that
it has no work for, and a stage never comes again in one open. Each stage counts its work in a
unit of its own, and a stage that counts nothing tells 0 of 0.
"""


class Open(TypedDict):
  """
  An act that stays open in a life that stalled: its name, its kind, and the chain that it stands
  in.
  """

  act: str
  kind: str
  chain: str


class Request1(Hello):
  """
  One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
  `act`, since `id` is the key of the request.
  """

  id: int
  verb: Literal["hello"]


class Request19(TypedDict):
  """
  The draft that the person of the window writes now, or none once it is empty, which each
  window of the life hears in the presence. It is no fact, and it goes with the window.
  """

  id: int
  verb: Literal["writes"]
  life: str
  draft: NotRequired[Draft | None]


class Request44(TypedDict):
  """
  The sign-in of codex of the user of the machine, which the daemon answers once it ends: its
  state is pushed at each change, and once it connects the user config turns codex on, checked
  against the catalog of the folder `cwd`, each life stands again, so each project offers its
  models, and the answer gives the models that the catalog of `cwd` offers then. A sign-in from
  a `device` gives a code that the operator enters on a page in the browser of any device; else
  the page of the sign-in calls back the machine of the daemon, so a window on another machine
  asks a sign-in from a device.
  """

  id: int
  verb: Literal["sign_in"]
  provider: NotRequired[Login]
  cwd: NotRequired[str | None]
  device: NotRequired[bool]


class Request45(TypedDict):
  """
  A cancel of the sign-in of a provider that runs on the machine, which refuses the sign-in or
  the config that asked it. It writes no config.
  """

  id: int
  verb: Literal["cancel_sign_in"]
  provider: NotRequired[Login]


class Request55(TypedDict):
  """
  The ladder of a chain, now or as it stood just after a moment: the steps that show and the
  folds of the others, with the folds that the window opened, the prompts that the operator
  owes, the only acts at its top when `taken` names them, and how many last steps show.
  """

  id: int
  verb: Literal["ladder"]
  life: str
  on: NotRequired[str | None]
  at: NotRequired[int | None]
  opened: NotRequired[list[str]]
  owed: NotRequired[list[str]]
  taken: NotRequired[list[str] | None]
  shown: NotRequired[Shown | None]


class Request60(TypedDict):
  """
  The turn that the peer gave for a request of a model of a life that it answers, written as
  the record writes a value, or why it gives none, with the kind of the failure when the peer
  knows it. A failure of no kind is read from its words.
  """

  id: int
  verb: Literal["answered"]
  life: str
  ask: int
  turn: NotRequired[object]
  why: NotRequired[str | None]
  failure: NotRequired[Failure | None]


class Request61(TypedDict):
  """
  What the peer added to the text and to the thought of the turn of a request, as it writes,
  with the bill of the request so far, which takes the place of the one before it. The life pays
  that bill when the reply ends before its turn, and names who pays the turn.
  """

  id: int
  verb: Literal["wrote"]
  life: str
  ask: int
  text: str
  thinking: str
  bill: NotRequired[Bill | None]


class Request63(TypedDict):
  """
  A view that a window mounts in a slot of a life, which the process of a skill serves.
  """

  id: int
  verb: Literal["view.mount"]
  viewer: str
  life: str
  slot: Slot
  skill: str


class Request65(TypedDict):
  """
  What a person did to a node of a view, with the value of an input.
  """

  id: int
  verb: Literal["view.event"]
  viewer: str
  node: str
  kind: Gesture
  value: NotRequired[str | None]


class Request66(TypedDict):
  """
  What a skill asks of the one window of a view.
  """

  id: int
  verb: Literal["view.effect"]
  viewer: str
  effect: Effect


class Config2(TypedDict):
  """
  A key of a layer, the layer of the scope of the key when none is named, set to a value, or
  taken out with no value, then a stand of the life on the configs. A change that the catalog
  refuses puts its config back as it was, and the life does not stand.
  """

  action: Literal["set"]
  key: list[str]
  value: NotRequired[object]
  layer: NotRequired[Layer | None]


type Config = Config1 | Config2
"""
What a peer asks of the configs of a life, which the World writes, so no window writes a disk.
"""


class Run(TypedDict):
  """
  A run of a text, in a tone.
  """

  text: str
  tone: NotRequired[Tone]


class Frame2(TypedDict):
  """
  A refusal of the request of an id, or of a frame with no id that could be read, with the
  text that a person reads.
  """

  frame: Literal["refused"]
  id: NotRequired[int | None]
  error: ProtocolError
  why: str


class Frame4(TypedDict):
  """
  Each operator that a window of a life holds now, pushed to each of its windows after each
  attach, detach and draft.
  """

  frame: Literal["presence"]
  life: str
  operators: list[Present]


class Frame9(TypedDict):
  """
  How far the open of a life stands, pushed to each of its windows while the life opens: the
  stage, its work done and its work known, each in the unit of the stage, and both 0 for a
  stage that counts nothing. The stages of one open come in their order, the numbers of a stage
  never go back, and `done` never passes `of`. A window hears a frame at once for each stage
  that the open reaches, and at most four each second for a stage that goes on. The frame of
  `log` with `done` equal to `of` ends the open, and comes before the first event that the open
  tells. It is no event of the log and no fact of the record.
  """

  frame: Literal["opening"]
  life: str
  stage: Stage
  done: int
  of: int


class Frame10(TypedDict):
  """
  A life that holds open acts and said no fact for the bound of the daemon, pushed once to each
  of its windows by the watch of the daemon, which no word of the life runs: each open act, and
  the notice that a window shows as it stands.
  """

  frame: Literal["stalled"]
  life: str
  acts: list[Open]
  notice: str


class Data(TypedDict):
  protocol: int
  peer: Peer
  machine: str
  build: str
  program: NotRequired[str | None]
  """
    The size and the time of the last write of the program of the daemon when it started, so a
    window of the machine knows whether a new build of furb replaced it since. None from a
    life, and from a daemon that could not read its program.
    """
  capabilities: NotRequired[list[str]]
  folders: NotRequired[Folders | None]
  home: NotRequired[str | None]


class Answer2(TypedDict):
  """
  The answer to a hello: the protocol of the daemon, the peer as the daemon knows it, the name
  of the machine of the daemon, its build, the program that it runs, and the home folder of its
  user, which a window of another machine shows as `~` in a folder of that machine. A life that
  answers the process of a kit names too each verb that it takes past those of the protocol 44
  of [`KITS`], and the folders of the life, as `initialize` gives them in LSP.
  """

  answer: Literal["welcome"]
  data: Data


class Answer3(TypedDict):
  """
  What a verb comes to.
  """

  answer: Literal["lives"]
  data: list[Listed]


class Answer4(TypedDict):
  """
  What a verb comes to.
  """

  answer: Literal["projects"]
  data: list[Project]


class Answer5(TypedDict):
  """
  What a verb comes to.
  """

  answer: Literal["models"]
  data: list[Model]


class Answer6(TypedDict):
  """
  What a verb comes to.
  """

  answer: Literal["files"]
  data: Files


class Answer9(TypedDict):
  """
  What the peer sent, the newest first.
  """

  answer: Literal["history"]
  data: list[Sent]


class Answer10(TypedDict):
  """
  The skills of a life, each with what it is for, and with how it plays when the verb asks.
  """

  answer: Literal["skills"]
  data: list[Skill]


class Answer15(TypedDict):
  """
  What a verb comes to.
  """

  answer: Literal["presence"]
  data: list[Present]


class Answer16(TypedDict):
  """
  The lives that a daemon gave at its handover.
  """

  answer: Literal["handed"]
  data: list[Handed]


class Answer20(TypedDict):
  """
  The ladder of a chain.
  """

  answer: Literal["ladder"]
  data: list[Rung]


class Changed(TypedDict):
  """
  A file of a checkout that differs from the last commit: its path from the top of the checkout,
  the lines that it adds and removes, and how it differs.
  """

  path: str
  added: int
  removed: int
  state: Change


class Card(TypedDict):
  """
  A card of the machine: one thread that an operator started, in the record of its session. It
  holds the name of the session when it has one, the main checkout of the project whose sessions
  hold the record, when the list of the machine names one, else the checkout whose
  `.furb/sessions` holds a record that a life holds, whether a life holds the record now,
  each operator whose window holds that life, and the second of the epoch since which the thread
  stands as it does. A record that has no index of its threads yet gives no card until
  the daemon made its index.
  """

  life: str
  session: NotRequired[str | None]
  project: NotRequired[str | None]
  refused: NotRequired[str | None]
  """
    Why no life of the machine opens the record of the card, whose thread then only reads.
    """
  held: bool
  viewers: list[str]
  pins: list[str]
  """
    The holder of each pin of the life, as `list` gives it.
    """
  since: int
  prompt: str
  title: str
  standing: Standing
  model: NotRequired[str | None]
  agents: NotRequired[int]
  readers: NotRequired[list[str]]
  awaits: NotRequired[list[Awaited]]
  """
    Each act that the work of the thread awaits, in the order that its words made them: the acts
    that each of its words that runs made and that are not done, but a chain.
    """


class Ask(TypedDict):
  """
  A prompt to the operator that waits for him. A question waits for an answer of its shape. A
  notice is a prompt of None, which the console closed as it took it, and which waits only until
  the operator dismisses it.
  """

  id: str
  chain: str
  """
    The chain that the prompt stands in.
    """
  by: str
  """
    Who made the prompt: a rung, an ear, or the operator.
    """
  shape: str
  message: str
  notice: bool
  choices: list[str]
  """
    The lines that answer a choice, one for each value that the shape allows.
    """
  ticks: list[Tick]
  """
    The values of a list of a Literal, which the operator ticks.
    """
  hint: str
  """
    What the line of the operator is, in words, when its shape is more than text or a choice.
    """
  began: int


class ChainThread(TypedDict):
  """
  One thread of a chain: its prompt, its name, its messages, the prompts to the operator that it
  made and the questions of them that wait, and its state. A thread is over once its prompt
  and each of its messages is done, and a message to a thread that is over opens it again until
  its model closes the message.
  """

  prompt: str
  title: str
  """
    The name of the thread: the label of its chain for the first thread that no operator made on
    a chain under the root, the name of the session for the first thread of the operator on the
    root, and else the first line of its message that is not empty, with each image that it names
    as its name after [`PICTURE`].
    """
  messages: list[str]
  asked: list[str]
  asks: list[str]
  state: State
  over: bool
  origin: Origin
  yours: bool
  """
    Whether the operator started it, himself or by a word of his own.
    """


class ChainAside(TypedDict):
  """
  A prompt of a chain that is no thread, with what it is and the prompts on it, in order.
  """

  prompt: str
  aside: Aside
  messages: list[str]


class Spend(TypedDict):
  """
  What the answers of models cost: their dollars, how many they are, and the actor of the last
  and what it read.
  """

  dollars: float
  unbilled: NotRequired[float]
  """
    The part of the dollars that a subscription paid, so no one bills it.
    """
  answers: int
  actor: NotRequired[str | None]
  account: NotRequired[str | None]
  """
    The account of the last answer, none when that answer named none.
    """
  read: NotRequired[Read | None]
  """
    What the last answer that told its usage read.
    """


class ChainTrack(TypedDict):
  """
  A chain of a life in time: its name, its label, the chain whose word made it, none for the
  root, the state of its work now, each moment at which an act of it began or ended, and each
  thread that it holds with the moment that thread began, in order.
  """

  chain: str
  label: str
  parent: NotRequired[str | None]
  state: State
  moments: list[int]
  threads: list[Began]


Mark3 = TypedDict("Mark3", {"is": Literal["runs"], "work": Work, "began": NotRequired[int | None]})


Mark5 = TypedDict("Mark5", {"attempt": int, "most": int, "wait": int, "at": int, "why": str, "is": Literal["retries"]})


type Mark = Mark1 | Mark2 | Mark3 | Mark4 | Mark5 | Mark6 | Mark7
"""
How a line stands: it ran, or will not run; it waits to run, as a line that its model wrote
before its word runs, or a line under the line where a running word stands; it runs, with the
work that it waits for and the millisecond of the epoch at which the host saw it begin, so a
time of a second shows after a whole second; it asks the operator; its model is asked again
after a call that failed; it failed, with the reason that a person reads; or a stop ended it, at
the millisecond of the epoch at which the host saw the stop, which a host that opened the life
after it does not know.
"""


class Answered(TypedDict):
  """
  What closed a question: who closed it, and what it came to.
  """

  by: Maker
  reply: Reply


class Anchor(TypedDict):
  """
  A place that a message is about: its path, and where it stands in it.
  """

  path: str
  at: Where


class Account(TypedDict):
  """
  An account of the claude command line, as its machine last heard of it: its name, what it used
  of each window of its plan that has not reset, none while claude told nothing of it, and the
  second of the epoch until which it serves no turn, since it reached a limit.
  """

  name: str
  windows: list[Used]
  until: NotRequired[int | None]


class Data4(TypedDict):
  chain: str
  waiting: list[FollowUp]


class Event5(TypedDict):
  """
  The follow-ups that wait on a chain, in order, each time that a fact of the operator or a send
  of the life changed them.
  """

  event: Literal["queued"]
  data: Data4


class Request41(TypedDict):
  """
  The configs of the folder of the life, in their layers: what each key holds, a change of a
  key, or a stand on them as the disk holds them now.
  """

  id: int
  verb: Literal["config"]
  life: str
  config: Config


class Node2(TypedDict):
  """
  One node of a view, under an id that an event names.
  """

  id: str
  node: Literal["text"]
  runs: list[Run]


class Frame6(TypedDict):
  """
  A change of the cards of one record, pushed to each peer that asked the cards: each card that
  is new or that changed, and the prompt of each card that the record holds no more.
  """

  frame: Literal["cards"]
  life: str
  changed: list[Card]
  gone: list[str]


class Answer8(TypedDict):
  """
  The cards of the machine.
  """

  answer: Literal["cards"]
  data: list[Card]


class Answer23(TypedDict):
  """
  Each chain of a life in time.
  """

  answer: Literal["tracks"]
  data: list[ChainTrack]


class Answer25(TypedDict):
  """
  The accounts of the claude command line, with their limits.
  """

  answer: Literal["accounts"]
  data: list[Account]


class Changes(TypedDict):
  """
  The changes of a checkout of git against its last commit: its branch, none when its head names
  no branch, each file that differs, and the diff of the file that the peer named, as git writes
  a unified diff, a file that git does not track yet added whole. With no file named, also the
  lines that it adds and removes against the base of its branch, and the pull request of its
  branch, as gh gives it.
  """

  branch: NotRequired[str | None]
  files: list[Changed]
  diff: NotRequired[str | None]
  base: NotRequired[Lines | None]
  pull: NotRequired[Pull | None]


class Desk(TypedDict):
  """
  What waits for the operator in a life: each ask, the oldest first, and how many of them are
  questions and notices.
  """

  asks: list[Ask]
  questions: int
  notices: int


class ThreadNode(TypedDict):
  """
  A thread with the threads that its ladder made, its agents. Its state is its own, or asks while
  a question waits in an agent under it: a failure or an unread in an agent does not roll up.
  """

  thread: ChainThread
  agents: list[ThreadNode]
  state: State


class Act(TypedDict):
  """
  One act of a life with its meaning, as it stands after the last fact about it.
  """

  kind: str
  id: str
  by: str
  maker: NotRequired[Maker]
  """
    Who made the act: for a rung that waits for the word of an actor, that actor; for any
    other act, the role of the act or the person that made it.
    """
  on: str
  """
    What the act is on: a chain, or the prompt of a thread for a prompt on a thread.
    """
  chain: str
  """
    The chain that the act stands in.
    """
  words: list[object]
  """
    The words of the act after its kind, its name, its maker and what it is on.
    """
  phase: Phase
  operator: bool
  """
    Whether the console of the operator took the act: a question to him, or a notice.
    """
  pause: NotRequired[Pause | None]
  """
    The pause that holds the act while it lives.
    """
  run: NotRequired[RunState | None]
  """
    How the word of a rung ran, for a rung alone.
    """
  word: NotRequired[str | None]
  """
    The word of a rung, once its chain took it to run or to refuse.
    """
  asking: NotRequired[bool]
  """
    Whether a reply of a rung runs, while its model writes its word. A rung with no word and no
    reply that runs waits for its turn.
    """
  taken: NotRequired[list[str]]
  """
    The messages of the operator that a chain with a source took from it, in their order: each
    prompt of the operator that the prefix of the chain carries, with the id it has on the source.
    """
  began: int
  """
    How many facts the life had said when the act was made, which is its place in time.
    """
  ended: NotRequired[int | None]
  """
    How many facts the life had said when the act was done.
    """
  spend: NotRequired[Spend | None]
  """
    What the models cost: the answers that wrote the word of a rung, or each answer on a chain.
    """
  closer: NotRequired[Maker | None]
  """
    Who closed or cancelled the act, as a window names who made an act, once a close or a cancel
    of it was said.
    """
  state: State
  """
    The state of the act, or of the work of a chain for a chain.
    """


class Line(TypedDict):
  """
  One line of a block: its number in the thread, its text, in which each quote stands as the
  binding that it makes and a string of many lines as one line with its escapes, its mark, what
  the last command that it awaited wrote, what each act that it made came to but a chain, in
  the order it made them: one for each pass of a loop, the last of which is the value that it
  bound, what each write of a file that it made changed, in the same order, the name of each act
  that the line awaits while it runs: the act that it made last, or each act that its wait names,
  and the text by which each value that its acts came to names an image, `![name](uri)`, as a
  read of an image file gives it.
  """

  number: int
  text: str
  mark: Mark
  output: NotRequired[Output | None]
  made: NotRequired[list[Made]]
  writes: NotRequired[list[Written]]
  awaits: NotRequired[list[str]]
  pictures: NotRequired[list[str]]


class Question(TypedDict):
  shape: str
  answered: NotRequired[Answered | None]


class Saying1(TypedDict):
  """
  What a said is. A question holds the shape that its answer takes, which `choices`, `ticks` and
  `hint` of the view read, and what answered it once it is closed: it is open until then. A
  resolve is the close of a message by a person, who it was, which no model answered.
  """

  question: Question


type Saying = Literal["answer", "notice"] | Saying1 | Saying2
"""
What a said is. A question holds the shape that its answer takes, which `choices`, `ticks` and
`hint` of the view read, and what answered it once it is closed: it is open until then. A
resolve is the close of a message by a person, who it was, which no model answered.
"""


class Agent(TypedDict):
  """
  An agent of a thread: a thread under it, which a word of the thread started on another chain,
  or a sub thread, a prompt on it whose message carries an anchor. It holds its card, the
  millisecond of the epoch at which the host saw it begin, the seconds that it took once it
  ended, counted from milliseconds as the time of a thought, the anchor of a sub thread, and the
  line of its last word
  where it stands: the line that runs or asks, else the last one, and the number in the thread
  of the line of the word that made it, none when no line of a word of the thread made it, and
  the last line of the thought of its model while it thinks and writes no word yet. A host that
  opened the life after the agent began saw it begin at that open.
  """

  prompt: str
  title: str
  standing: Standing
  model: NotRequired[str | None]
  agents: NotRequired[int]
  readers: NotRequired[list[str]]
  awaits: NotRequired[list[Awaited]]
  """
    Each act that the work of the thread awaits, in the order that its words made them: the acts
    that each of its words that runs made and that are not done, but a chain.
    """
  began: NotRequired[int | None]
  took: NotRequired[int | None]
  line: NotRequired[Line | None]
  at: NotRequired[int | None]
  thought: NotRequired[str | None]
  anchor: NotRequired[Anchor | None]


class Event2(TypedDict):
  """
  An act with its meaning as it stands after a fact about it, which takes the place of each
  earlier event of the same act.
  """

  event: Literal["act"]
  data: Act


type Event = Event1 | Event2 | Event3 | Event4 | Event5 | Event6 | Event7 | Event8 | Event9
"""
What a life tells its clients, in the order of its log.
"""


class Frame3(TypedDict):
  """
  One event of a life that the peer attached, under its place in the log of the life.
  """

  frame: Literal["event"]
  life: str
  seq: int
  event: Event


class Answer7(TypedDict):
  """
  What a verb comes to.
  """

  answer: Literal["changes"]
  data: Changes


class Answer17(TypedDict):
  """
  What waits for the operator.
  """

  answer: Literal["desk"]
  data: Desk


class Answer19(TypedDict):
  """
  The threads of every chain of a life, as one tree.
  """

  answer: Literal["rail"]
  data: list[ThreadNode]


class Answer21(TypedDict):
  """
  The acts as they stood at a moment, or the one act that `ended` names.
  """

  answer: Literal["acts"]
  data: list[Act]


class Threads(TypedDict):
  """
  The threads of one chain as a window draws them: the tree of its threads, its asides, the runs
  of its notes, what the tree says to the operator, and the state of the chain.
  """

  threads: list[ThreadNode]
  asides: list[ChainAside]
  notes: list[NoteRun]
  attention: Attention
  state: State


class Block(TypedDict):
  """
  The code of one answer: the model that wrote its last word, each line of its words, whether more
  comes since the answer works, and the thought of its model.
  """

  maker: Maker
  lines: list[Line]
  more: bool
  thought: NotRequired[Thought | None]


class Said(TypedDict):
  """
  What an answer says to the operator: the value of the close of its message, a notice, a
  question, or the resolve of its message by a person, with its act, its text and the number of
  the line of the block that it stands under: the last line of the statement that said it, or of
  its word when no line of it is known, and 0 before the first line. A question that waits for
  the operator names no line, since it stands last.
  """

  act: str
  kind: Saying
  text: str
  under: NotRequired[int | None]


class Answer18(TypedDict):
  """
  The threads of a chain.
  """

  answer: Literal["threads"]
  data: Threads


class Exchange(TypedDict):
  """
  One message of a thread with all that answers it: its place in the thread, 0 for the prompt of
  the thread, the act of the message, the moment that it was said, who said it and its text,
  whether it is a word of Python that an operator ran on the thread, whose block holds its code
  and which has no text, whether the message still runs, the block of code that answers it once a
  model answers, and what the answer says to the operator, in the order it was said but a
  question that waits for him, which stands last. A message that the operator said on a thread
  that works is done at once, since its model reads it at its next step, so only one that asks
  still runs. A message is the prompt of the thread, what an operator said on it, or a word that
  he ran on it, and what answers it is what came after it and before the next message. A rung
  that a later message finds at work stands under that message.
  """

  at: int
  message: str
  said_at: NotRequired[int]
  by: Maker
  text: str
  python: NotRequired[bool]
  runs: NotRequired[bool]
  block: NotRequired[Block | None]
  said: list[Said]


class Protocol(TypedDict):
  """
  Both ways of the protocol, which its schema holds.
  """

  request: Request
  frame: Frame


class Request64(TypedDict):
  """
  The tree of a view, which takes the place of each tree of a lower version.
  """

  id: int
  verb: Literal["view.tree"]
  viewer: str
  slot: Slot
  version: int
  tree: Node


type Request = (
  Request1
  | Request2
  | Request3
  | Request4
  | Request5
  | Request6
  | Request7
  | Request8
  | Request9
  | Request10
  | Request11
  | Request12
  | Request13
  | Request14
  | Request15
  | Request16
  | Request17
  | Request18
  | Request19
  | Request20
  | Request21
  | Request22
  | Request23
  | Request24
  | Request25
  | Request26
  | Request27
  | Request28
  | Request29
  | Request30
  | Request31
  | Request32
  | Request33
  | Request34
  | Request35
  | Request36
  | Request37
  | Request38
  | Request39
  | Request40
  | Request41
  | Request42
  | Request43
  | Request44
  | Request45
  | Request46
  | Request47
  | Request48
  | Request49
  | Request50
  | Request51
  | Request52
  | Request53
  | Request54
  | Request55
  | Request56
  | Request57
  | Request58
  | Request59
  | Request60
  | Request61
  | Request62
  | Request63
  | Request64
  | Request65
  | Request66
  | Request67
  | Request68
)
"""
One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
`act`, since `id` is the key of the request.
"""


class Node1(TypedDict):
  """
  One node of a view, under an id that an event names.
  """

  id: str
  node: Literal["box"]
  axis: Axis
  gap: int
  border: bool
  children: list[Node]


class Node3(TypedDict):
  """
  One node of a view, under an id that an event names.
  """

  id: str
  node: Literal["list"]
  items: list[Node]


class Node4(TypedDict):
  """
  One node of a view, under an id that an event names.
  """

  id: str
  node: Literal["table"]
  header: list[str]
  rows: list[list[Node]]


type Node = Node1 | Node2 | Node3 | Node4 | Node5 | Node6 | Node7 | Node8 | Node9 | Node10 | Node11 | Node12
"""
One node of a view, under an id that an event names.
"""


class Frame1(TypedDict):
  """
  The answer to the request of an id.
  """

  frame: Literal["reply"]
  id: int
  answer: Answer


class Frame8(TypedDict):
  """
  A change of the thread that the peer reads: each exchange that is new or that changed, how
  many exchanges stand before the first of the page of the end now, and the agents of the
  thread.
  """

  frame: Literal["thread"]
  life: str
  thread: str
  page: Page


class Frame16(TypedDict):
  """
  The tree of a view, which takes the place of each tree of a lower version.
  """

  frame: Literal["view.tree"]
  viewer: str
  slot: Slot
  version: int
  tree: Node


type Frame = (
  Frame1
  | Frame2
  | Frame3
  | Frame4
  | Frame5
  | Frame6
  | Frame7
  | Frame8
  | Frame9
  | Frame10
  | Frame11
  | Frame12
  | Frame13
  | Frame14
  | Frame15
  | Frame16
  | Frame17
  | Frame18
  | Frame19
)
"""
What the daemon says to a peer.
"""


class Answer24(TypedDict):
  """
  A page of a thread.
  """

  answer: Literal["page"]
  data: Page


type Answer = (
  Answer1
  | Answer2
  | Answer3
  | Answer4
  | Answer5
  | Answer6
  | Answer7
  | Answer8
  | Answer9
  | Answer10
  | Answer11
  | Answer12
  | Answer13
  | Answer14
  | Answer15
  | Answer16
  | Answer17
  | Answer18
  | Answer19
  | Answer20
  | Answer21
  | Answer22
  | Answer23
  | Answer24
  | Answer25
)
"""
What a verb comes to.
"""


class Page(TypedDict):
  """
  Some exchanges of a thread, the oldest first, with how many exchanges stand before them, the
  agents of the whole thread, in the order the thread made them, the context of its chain, and,
  for a sub thread, which no list holds, the thread itself as the thread that it is on holds it.
  """

  exchanges: list[Exchange]
  above: int
  agents: list[Agent]
  context: NotRequired[Context | None]
  sub: NotRequired[Agent | None]
  folder: NotRequired[str | None]
  """
    The folder of the chain of the thread, where its next word runs: the last that a cd of the
    chain came to, a cd of its setup first.
    """
  views: NotRequired[list[Viewed]]
  """
    The views of the session that stand open, in the order that their words drew them.
    """


class Viewed1(TypedDict):
  """
  A view that a word draws for the operator: a prompt to him, open, whose message is a tree of
  elements in a slot of a window, as `{"view": 1, "slot": "footer", "tree": {...}}`, and whose
  answer is what a person or a model did to one of its nodes, as
  `{"node": "add", "value": "milk"}`. So the record keeps the view and each gesture, and a
  replay draws it again.
  """

  prompt: str
  tree: Node
  slot: Literal["dock"]
  on: str


class Viewed2(TypedDict):
  """
  A section of the sidebar.
  """

  prompt: str
  tree: Node
  slot: Literal["sidebar"]


class Viewed3(TypedDict):
  """
  The row of one act, of a kind that the skill draws.
  """

  prompt: str
  tree: Node
  slot: Literal["row"]
  act: str


class Viewed4(TypedDict):
  """
  The detail of one act, of a kind that the skill draws.
  """

  prompt: str
  tree: Node
  slot: Literal["detail"]
  act: str


class Viewed5(TypedDict):
  """
  A mark in the feed, after one act, of a kind that the skill marks.
  """

  prompt: str
  tree: Node
  slot: Literal["mark"]
  act: str


class Viewed6(TypedDict):
  """
  A view that a word draws for the operator: a prompt to him, open, whose message is a tree of
  elements in a slot of a window, as `{"view": 1, "slot": "footer", "tree": {...}}`, and whose
  answer is what a person or a model did to one of its nodes, as
  `{"node": "add", "value": "milk"}`. So the record keeps the view and each gesture, and a
  replay draws it again.
  """

  prompt: str
  tree: Node
  slot: Literal["footer"]


class Viewed7(TypedDict):
  """
  A view that a word draws for the operator: a prompt to him, open, whose message is a tree of
  elements in a slot of a window, as `{"view": 1, "slot": "footer", "tree": {...}}`, and whose
  answer is what a person or a model did to one of its nodes, as
  `{"node": "add", "value": "milk"}`. So the record keeps the view and each gesture, and a
  replay draws it again.
  """

  prompt: str
  tree: Node
  slot: Literal["screen"]


class Viewed8(TypedDict):
  """
  A view that a word draws for the operator: a prompt to him, open, whose message is a tree of
  elements in a slot of a window, as `{"view": 1, "slot": "footer", "tree": {...}}`, and whose
  answer is what a person or a model did to one of its nodes, as
  `{"node": "add", "value": "milk"}`. So the record keeps the view and each gesture, and a
  replay draws it again.
  """

  prompt: str
  tree: Node
  slot: Literal["overlay"]


type Viewed = Viewed1 | Viewed2 | Viewed3 | Viewed4 | Viewed5 | Viewed6 | Viewed7 | Viewed8
"""
A view that a word draws for the operator: a prompt to him, open, whose message is a tree of
elements in a slot of a window, as `{"view": 1, "slot": "footer", "tree": {...}}`, and whose
answer is what a person or a model did to one of its nodes, as
`{"node": "add", "value": "milk"}`. So the record keeps the view and each gesture, and a
replay draws it again.
"""

type Mount = Frame15
type ViewEvent = Frame17
type Dispose = Frame19

PROTOCOL = 91
