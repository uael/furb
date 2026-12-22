"""The harness: a World in memory, a Kernel that is python, and what a test reads of the turns of a chain.

The World and the Kernel are generators of the test, which it hands boot by keyword, each under the name it is to
hear by, so no name of them stands in the globals of the engine. Every fact is a tuple, as the contract says:
(kind, about, by, *words), and a question (kind, id, by, on, *words), deconstructed only by match.
"""

import ast
import asyncio
import atexit
import hashlib
import json
import os
import re
import shlex
import shutil
import sys
import tempfile
from collections.abc import Callable, Generator, Sequence
from dataclasses import dataclass, field, replace
from functools import partial
from pathlib import Path
from typing import Never, TypedDict, Unpack

import pytest

import furb
import furb.checkpoint
import furb.kernel
import furb.record
import furb_monty.checkpoint
import furb_monty.engine
from furb import engine
from furb.engine import OPERATOR, Act, Exit, Refused, Text, site
from furb.world import Live, entries
from furb_monty import _monty

CONFIG = Path(tempfile.mkdtemp(prefix="furb-config-"))
"""CONFIG is the config directory of the user that every test reads, empty, which `FURB_CONFIG_DIR` names for this
process and each process that it starts: a provider, a kit or a memory file in the config directory of the
machine changes no test. A test that needs a config of the user writes it in a directory of its own."""
os.environ["FURB_CONFIG_DIR"] = str(CONFIG)
# A life on a fake claude writes the turns that its command line resumes in the config dir of claude, which is the one
# of the person unless CLAUDE_CONFIG_DIR names another, so the tests keep them in theirs.
os.environ["CLAUDE_CONFIG_DIR"] = str(CONFIG / "claude")
# The tests find no claude command line and no local model, as on a machine that has none, as
# crates/typescript/script/environment.ts says for the tests of TypeScript: a World that opens a life asks the claude of
# the machine which models it has, and that takes about ten seconds in each process of the run, for each of its tests
# that opens a life.
os.environ["FURB_CLAUDE_BIN"] = ""


@atexit.register
def gone() -> None:
  """The config directory of the process goes when the process ends, on a pass and on a failure, unless the env var
  `FURB_KEEP_YARDS` is set, so that a failure can still be read there."""
  if os.environ.get("FURB_KEEP_YARDS") is not None:
    sys.stderr.write(f"FURB_KEEP_YARDS keeps {CONFIG}\n")
  else:
    shutil.rmtree(CONFIG, ignore_errors=True)


ENGINE = vars(furb.python)
"""ENGINE is the module of the engine of this interpreter, whose names the Kernel reads."""
HERE = Path(__file__).resolve().parent
"""HERE is the directory of the suite, whose modules bind the names of the engine under test."""
SKILLS = HERE.parent / ".agents" / "skills"
"""SKILLS is the folder of the skills, whose conftest holds the helpers that only their suites need."""
SUITES = (HERE, HERE / "checkpoint", *sorted(SKILLS.glob("*/test")))
"""SUITES are the suite of the engine, the suite of its checkpointer and the suite of each kit, each test of which
runs on both engines."""
BOUND = (*(f"{suite}{os.sep}" for suite in SUITES), str(SKILLS / "conftest.py"))
"""BOUND are the files whose modules bind the names of the engine under test: the suites, and the conftest of the
suites of the skills, each as the start of the path of such a file, which every test reads twice."""
ENGINES = {"python": furb.python, "monty": furb_monty.engine}
"""ENGINES are the two engines every test runs on: the one of this interpreter, and the one in the sandbox of monty."""
CHECKPOINTERS = {furb.python: furb.checkpoint, furb_monty.engine: furb_monty.checkpoint}
"""CHECKPOINTERS gives the checkpointer of each engine, which runs where that engine runs."""
SURFACE = frozenset(furb_monty.engine.defined())
"""SURFACE is every name the engine defines, which is what a module of the suite may have bound of it."""
MONTY_SKIPS = {
  "test_boot_defines_lives_again_at_each_life",
  "test_at_each_told_rung_the_chain_reads_only_the_facts_after_its_last_told_rung",
  "test_a_kernel_born_into_a_life_ends_each_run_that_an_earlier_kernel_took_and_the_rung_of_a_run_that_awaited",
  "test_a_name_of_a_function_or_of_a_class_whose_own_name_is_another_raises_refused",
  "test_an_ear_is_any_generator_of_that_shape",
  "test_boot_gives_the_root_as_an_act_of_never_and_the_root_never_completes",
  "test_a_run_names_the_rung_that_the_word_retells",
  "test_a_rung_that_retells_is_done_with_nothing",
  "test_a_word_that_the_chain_cannot_gate_or_run_is_refused_as_the_gate_refuses_a_word",
  "test_the_chain_asks_no_reply_for_the_advance_of_a_rung_that_ended_before_it_so_no_act_is_made_under_no_site",
}
"""MONTY_SKIPS names the tests the engine of monty does not run, for the one reason the skip gives: what the test reads
is a fact of one interpreter, which the boundary does not carry."""

type World = Generator[tuple | None, tuple]
"""The World, an Ear of engine.pyi: engine.py binds no such name, so the suite says the type itself."""
type Kernel = Generator[tuple | set[str] | None, tuple]
"""The Kernel, an Ear of engine.pyi: engine.py binds no such name, so the suite says the type itself."""

WORLD = "world"
"""WORLD is the name that the World of the suite is heard by, and that it says its facts by."""


def program(at: Path, text: str) -> Path:
  """The program of a test at `at`: a hard link to one file for each text, which the temporary folder keeps for each
  later test. The system examines a new program the first time that it starts it, about 200 ms for a script on an idle
  macOS and seconds when many tests start new programs at once, and its verdict holds for the file. A script that reads
  a path of its test finds it beside `$0`, which names the link."""
  shared = Path(tempfile.gettempdir()) / f"furb-program-{hashlib.sha256(text.encode()).hexdigest()[:32]}"
  if not shared.exists() or shared.read_text(encoding="utf-8") != text:
    # Each process writes a copy of its own, then moves it in place, so no test starts a file that another process still
    # writes. The file is read-only: a write through the link of one test would change the program of each other test.
    # On Windows it stays writable, since there no file, as the second program of a test, replaces a read-only one.
    own = shared.with_name(f"{shared.name}-{os.getpid()}")
    own.write_text(text, encoding="utf-8")
    own.chmod(0o755 if sys.platform == "win32" else 0o555)
    own.replace(shared)
  fresh = at.with_name(f".{at.name}.new")
  os.link(shared, fresh)
  fresh.replace(at)
  return at


def tilded(path: Path | str) -> str:
  """A path of the machine as the World of the crate writes it: ~ in place of the home of the user when it is the home
  or stands under it, and the path as it stands otherwise."""
  home, at = Path.home(), Path(path)
  if home.parent == home or not at.is_relative_to(home):
    return str(at)
  return "~" if at == home else "~" + os.sep + str(at.relative_to(home))


STANDS: list = [[[OPERATOR, [], 200000], ["m", ["low", "high"], 400000], ["n", ["low"], 200000]], "/w", "m/low"]
"""A standing of three actors, a directory and a default actor, which a World of the suite stands on."""

LATER: list = [[[OPERATOR, [], 200000], ["o", ["low"], 200000]], "/z", "o/low"]
"""What a later World offers: another roster, another directory and another default actor."""

COST = (80000, 0, 0, 0, 1.5)
"""One answer of a model: a dollar and a half, and a fifth of the window of the actor the suite stands on."""

WORD = "t = read('a.txt')\nx = bash('echo hi')\nk = len(t.lines)\nawait x\nclose(k)"
"""A word of a rung that reads a file, starts a command and gives back how many lines the file holds, once the
command is done."""
RAISED = "[v for k, v in globals().items() if k.endswith('_raised')][-1]"
"""An expression of a word that gives what the last rung that raised raised, which its paragraph binds as rungN_raised."""


TWO = Text("/w/n.txt", "one\ntwo\n")
"""TWO is a text of two lines."""

THREE = Text("/w/n.txt", "one\ntwo\nthree\n")
"""THREE is a text of three lines."""

MANY = "".join(f"line {i}\n" for i in range(1, 301))
"""A text of three hundred lines, which is longer than what a tell of a text shows of it."""

DOOR = (
  "def note(id):\n"
  "  yield 'started', id\n"
  "  while True:\n"
  "    match (yield):\n"
  "      case ('read', qid, _, _, path) if path.startswith('note://'):\n"
  "        yield 'done', qid, Text(path, 'kept')\n"
  "\n"
  "act('note', '', note)\n"
  "close(1)\n"
)
"""A word of a rung that opens an act of a kit, which takes it and answers a read of a door of its own."""

NUMS = (
  "def kept(id):\n"
  "  while True:\n"
  "    match (yield):\n"
  "      case ('read', qid, _, _, path) if path.startswith('nums://'):\n"
  "        yield 'done', qid, [1, 2]\n"
  "\n"
  "act('nums', '', kept)\n"
)
"""A word of a rung that opens a door of its own, which answers a read of nums:// with a list."""


def definitions(word: str) -> str:
  """The definitions of a word, as the crate gives them to gathered (definitions of src/skill.rs): each statement at
  its top that defines a function, a class or a type, an import, and an assignment to names in capitals, in order. A
  word that does not parse is its own definitions."""
  try:
    body = ast.parse(word).body
  except SyntaxError:
    return word
  kept = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.TypeAlias, ast.Import, ast.ImportFrom)

  def capital(target: ast.expr) -> bool:
    return isinstance(target, ast.Name) and target.id.isupper()

  return "\n".join(
    ast.get_source_segment(word, one) or ""
    for one in body
    if isinstance(one, kept)
    or (isinstance(one, ast.Assign) and all(map(capital, one.targets)))
    or (isinstance(one, ast.AnnAssign) and one.value is not None and capital(one.target))
  )


def plain(record: Sequence[tuple]) -> list:
  """A record as a later life is given it: kept by the store of the crate and read again, so every value is what the
  crate makes of it."""
  with tempfile.TemporaryDirectory() as folder:
    path = str(Path(folder) / "record.jsonl")
    _, store = _monty.store(path)
    store.send(None)
    for entry in record:
      store.send(("keep", "", "journal", entry))
    store.dispose()
    return entries(_monty.kept(path))


def resolved(here: str, path: str) -> str:
  """A path against a working directory, as a World of the suite reads it: a path of its own stands as it is, and any
  other hangs off it."""
  return path if path.startswith("/") or Path(path).is_absolute() or "://" in path else f"{here}/{path}"


@dataclass
class Sand:
  """A World in memory, outside the engine.

  `files` is its disk by path, `script` what its models answer by the id of the chain a reply is on, or by a name of a
  chain that jumped to it, one word per reply, `record` what it keeps of the keep facts of the journal, `fed` what was fed to its commands and `shut` those whose
  stdin a write closed, `calls` every
  fact it answered or performed, in order, and `turns` the turns it read for each reply it took, by its name.
  `stands` is what a chain stands on, STANDS unless a test gives another, or the refusal it answers a stand with,
  `cost` the usage of one answer, and `auto` says whether a command tells a line and exits at once. `tick` counts
  the readings of its clock and the chances it drew, so a later life reads what the life before it read. `outs`
  holds each command it runs: whether its stderr flows into its stdout, which it writes into its stdout then, and
  its two streams as they came. `gone`
  names the directories that are not there, which a cd into is refused; every other directory is there. `quiet` names the kinds of question that it hears silent, as a life that inspects its record hears the clock, so nothing takes them. `home` is
  the home of its user, which a cd, a read or a write of a path that is ~ or starts with ~/ resolves against, and which
  each path that it gives under the home names as ~. `timers`
  holds the timer of each wait that it took, which a done of that wait stops. `cut` holds each command that the record
  of its life shows started and not done, which a crash cut, by its name, so it runs it no more. `loop` is the loop of the life it
  hears.
  """

  files: dict[str, str] = field(default_factory=dict)
  script: dict[str, list[str]] = field(default_factory=dict)
  record: list[tuple] = field(default_factory=list)
  fed: list[str | None] = field(default_factory=list)
  shut: set[str] = field(default_factory=set)
  calls: list[tuple] = field(default_factory=list)
  auto: bool = True
  stands: list | Refused = field(default_factory=lambda: STANDS)
  cost: tuple | None = None
  tick: int = 0
  turns: dict[str, list] = field(default_factory=dict)
  outs: dict[str, list] = field(default_factory=dict)
  gone: set[str] = field(default_factory=set)
  home: str = "/h"
  timers: dict[str, asyncio.TimerHandle] = field(default_factory=dict)
  cut: dict[str, tuple] = field(default_factory=dict)
  quiet: frozenset[str] = frozenset()
  loop: asyncio.AbstractEventLoop = field(init=False, repr=False, compare=False)

  def writes(self, about: str, text: str, stream: str) -> None:
    """The command writes a text into one of its streams while it runs, which the World says as an out fact from its
    own loop, into its stdout when its stderr flows there."""
    if about in self.outs:
      world_says("out", about, text, "stdout" if self.outs[about][0] else stream)

  def exits(self, about: str, code: int | None) -> None:
    """The command ends with its code, and the World answers it with what it came to: its code and its streams as
    they came, from its own loop."""
    if about not in self.outs:
      return
    _, out, err = self.outs.pop(about)
    world_says("done", about, Exit(code, Text(f"{about}/stdout", out), Text(f"{about}/stderr", err)))

  def hears(self) -> World:
    """The World as one generator for one life, on the loop the life is booted in: it keeps each call it hears, and
    does with each fact what hear does."""
    self.loop = asyncio.get_running_loop()
    while True:
      a = yield
      if a[0] in self.quiet:
        continue
      if a[0] in ("bash", "wait", "prompt", "reply", "stand", "cd", "read", "write", "clock", "chance"):
        self.calls.append(a)
      yield from self.hear(a)

  def reply(self, about: str, on: str, to: object) -> World:
    """The answer of a reply: the next word of the script of its chain, or the refusal of an actor that the roster
    does not offer, as the provider of the crate refuses it."""
    roster = self.stands[0] if isinstance(self.stands, list) else []
    if to not in [one for x in roster for one in (x[0], *[f"{x[0]}/{effort}" for effort in x[1]])]:
      yield "done", about, Refused(f"No model is {to}.")
      return
    self.turns[about] = engine.turns(on=on)
    on = on if on in self.script else next((k for k in self.script if engine.scope(k) == on), on)
    if self.script.get(on):
      word = self.script[on].pop(0)
      turn = ("assistant", word, self.cost or (0, 0, 0, 0, 0.0), [f"signed {len(word)}"])
      self.loop.call_soon(partial(engine.say, "done", about, turn))

  def door(self, path: str, content: str) -> Refused | None:
    """The refusal of a write of a door of a command, or nothing when the stdin of the command takes it: only the stdin
    of a command whose stdin is None takes a write, while the command is not over and until a write of nothing
    closes it."""
    command, _, stream = path.partition("/")
    if (
      stream != "stdin"
      or engine.over(command)
      or engine.get(command)[5] is not None
      or command in self.shut | self.cut.keys()
    ):
      return Refused(path + " takes no write")
    self.feeds(command, content)
    return None

  def feeds(self, command: str, content: str) -> None:
    """What a write of the stdin of a command gives it: the text, or nothing for an empty text, which closes that
    stdin."""
    self.fed.append(content or None)
    if not content:
      self.shut.add(command)

  def interrupts(self, about: str) -> World:
    """A command that a crash cut, which the World takes and closes with a refusal that says it was interrupted, and
    runs no more."""
    self.cut.pop(about)
    yield "started", about
    engine.close(Refused(f"{about} was interrupted: the life that ran it ended before it did"), about)

  def placed(self, on: str, path: str) -> str:
    """The path of a cd, a read or a write: one that is ~ or starts with ~/ hangs off the home of the user, and any
    other resolves against the working directory of the chain, which hangs off the directory of the standing, as the
    World of the machine reads it, so a chain that ran no cd resolves against that directory, and off the home when it
    starts with ~."""
    homed = lambda one: self.home + one[1:] if one == "~" or one.startswith("~/") else one  # noqa: E731
    base = self.stands[1] if isinstance(self.stands, list) else ""
    here = homed(engine.cwd(on=on)) or homed(base)
    return homed(path) if homed(path) != path else resolved(resolved(homed(base), here) if here else "", path)

  def shown(self, path: str) -> str:
    """A path as the World gives it: ~ in place of the home of the user when it is the home or stands under it."""
    return "~" + path[len(self.home) :] if path == self.home or path.startswith(self.home + "/") else path

  def standing(self) -> list | Refused:
    """What the World answers a stand with: what the chains stand on, each path but those of the kits as it gives
    a path, or the refusal."""
    s = self.stands
    return s if isinstance(s, Refused) else [s[0], *map(self.shown, s[1:2]), *s[2:3], *map(self.shown, s[3:4]), *s[4:]]

  def hear(self, a: tuple) -> World:
    """What the World does with one fact: it takes a command, a wait, a prompt to the operator and a reply, answers
    the questions that are its own, feeds and ends its commands, answers a reply with the next word of its script,
    and keeps what it is told. A World of one test overrides it for what it does otherwise, and hands it every other
    fact.
    """

    match a:
      case ("bash", about, *_) if self.cut.get(about) == a:
        yield from self.interrupts(about)
      case ("bash", about, _, on, command, stdin, timeout, *_):
        yield "started", about
        self.outs[about] = [engine.ask("merged", on, about), "", ""]
        self.loop.call_later(timeout, self.exits, about, None)
        if self.auto:
          self.loop.call_soon(partial(self.writes, about, f"ran {command}\n", "stdout"))
          self.loop.call_soon(partial(self.exits, about, 0))
        self.fed += [stdin, None] if stdin else []
      case ("out", about, _, text, stream) if about in self.outs:
        self.outs[about][1 if stream == "stdout" else 2] += text
      case ("wait", about, _, _, seconds, *_):
        yield "started", about
        self.timers[about] = self.loop.call_later(seconds, partial(engine.say, "done", about, None))
      case ("done", about, *_) if about in self.timers:
        self.timers.pop(about).cancel()
      case ("prompt", about, _, _, shape, _, _):
        yield "started", about
        if shape not in ("bool", "int", "float", "str"):
          engine.close(None if shape == "None" else Refused(f"the operator answers no {shape}"), about)
      case ("stand", qid, *_):
        yield "done", qid, self.standing()
      case ("cd", qid, _, on, path):
        full = self.placed(on, path)
        yield "done", qid, Refused(f"No directory at {self.shown(full)}.") if full in self.gone else self.shown(full)
      case ("read", qid, _, _, path) if (door := re.fullmatch(r"(bash\d+)/(stdout|stderr)", path)) and engine.get(
        door[1]
      ) is not None:
        outs = [str(x[3]) for x in engine.transcript(door[1], "out") if x[1::3] == door.groups()]
        yield "done", qid, getattr(engine.peek(door[1]), door[2], Text(path, "".join(outs)))
      case ("read", qid, _, on, path) if (full := self.placed(on, path)) in self.files:
        yield "done", qid, Text(self.shown(full), self.files[full])
      case ("write", qid, _, _, Text(path=path, content=content) as took) if (
        re.fullmatch(r"bash\d+/std(in|out|err)", path) and engine.get(path.split("/")[0]) is not None
      ):
        yield "done", qid, self.door(path, content) or took
      case ("write", qid, _, on, Text(path=path, content=content)) if (
        "://" not in path and engine.get(path.split("/")[0]) is None
      ):
        self.files[full := self.placed(on, path)] = content
        yield "done", qid, Text(self.shown(full), content)
      case ("reply", about, _, on, to):
        yield "started", about
        yield from self.reply(about, on, to)
      case ("cancel" | "close", *_):
        for one in [x for x in self.outs if engine.covers(a, x)]:
          self.outs.pop(one)
      case ("keep", _, _, entry):
        self.record.append(entry)
      case ("clock" | "chance", qid, *_):
        self.tick += 1
        yield "done", qid, 1000.0 + self.tick if a[0] == "clock" else (self.tick % 7) / 7


class Dead(Sand):
  """A World that refuses everything: every question it hears is answered with a refusal, but a chain, which it hears
  at its birth and never takes.

  What a chain stands on is the one question it answers, since every chain asks it as it opens and no record holds
  it. It does no act, it answers no ask and it keeps nothing, so a life that reaches it for anything else fails
  where it reaches it.
  """

  def hears(self) -> World:
    """The World that answers a standing and refuses every other question."""
    while True:
      match a := (yield):
        case (kind, qid, *_) if engine.get(qid) == a and kind != "chain":
          self.calls.append(a)
          yield "done", qid, self.stands if kind == "stand" else Refused(f"a dead World answers no {kind}")


@dataclass
class Where(Sand):
  """A World that asks the chain where it stands at every path it is given and at every command it starts."""

  where: list[str] = field(default_factory=list)

  def hears(self) -> World:
    """The World that moves, reads, writes and starts a command, each against the directory it asks the chain for, or
    the directory of the standing when the chain ran no cd."""
    base = str(self.stands[1]) if isinstance(self.stands, list) else ""
    here = lambda on: engine.cwd(on=on) or base  # noqa: E731
    while True:
      match (yield):
        case ("stand", qid, *_):
          yield "done", qid, self.stands
        case ("cd", qid, *_, path):
          yield "done", qid, path
        case ("read", qid, _, on, path):
          full = f"{here(on)}/{path}"
          yield "done", qid, Text(full, self.files.get(full, ""))
        case ("write", qid, _, on, Text(path=path, content=content)):
          self.files[full := f"{here(on)}/{path}"] = content
          yield "done", qid, Text(full, content)
        case ("bash", about, _, on, *_):
          yield "started", about
          self.where.append(here(on))
          yield "done", about, Exit(0, Text(f"{about}/stdout"), Text(f"{about}/stderr"))


def seen(held: list[tuple]):  # noqa: ANN201
  """A filter of the suite that keeps every act and holds the acts it was given in the list it is made with."""

  def keeps(acts: list[tuple]) -> list[tuple]:
    held.extend(acts)
    return acts

  return keeps


def ran(log: Sequence[tuple]) -> list[str]:
  """Every word the Kernel ran in the life, in order, which the run of each rung says."""
  return [a[5] for a in said(log, "run")]


class Py:
  """The Kernel of this interpreter, outside the engine like the World: the Kernel of `furb.kernel`, which runs a word
  in the module of its chain."""

  def kernel(self) -> Kernel:
    """The Kernel as one generator for one life."""
    return furb.kernel.kernel(ENGINE)


def kept(inner: Kernel) -> Kernel:
  """A Kernel that keeps what each word left in the module of its chain, and answers a run that retells a rung it
  kept with that module again, so the word of a retold rung never runs a second time.
  """
  held: dict[str, dict[str, object]] = {}
  engine.lives(inner, None)
  while True:
    match a := (yield):
      case ("run", run, _, chain, _, _, whose) if whose in held:
        engine.module(chain).update(held[whose])
        with site.set(run):
          engine.say("started", run)
          engine.say("done", run, None)
      case ("done", run, *_) if engine.question(("run", run)):
        _, _, _, chain, rung, *_ = (str(x) for x in engine.get(run))
        held[rung] = dict(engine.module(chain))
        engine.lives(inner, a)
      case _:
        engine.lives(inner, a)


def watched(log: list[tuple]) -> Kernel:
  """A generator of the suite that says nothing and keeps every fact it hears, each act among them: an ear of the
  outside hears only an act that no ear before it took, so an act it did not hear it keeps before the first fact it
  hears about that act."""
  heard: set[str] = set()
  while True:
    if (a := (yield)) is not None:
      if a[1] not in heard and (made := engine.get(a[1])) is not None:
        heard.add(a[1])
        if made != a:
          log.append(made)
      log.append(a)


def kernel() -> dict[str, Kernel]:
  """The Kernel a life of the suite is given: the one that is python for the engine of this interpreter, and none for
  the engine of monty, which holds its own."""
  return {} if engine is not furb.python else {"kernel": Py().kernel(), "birth": furb.checkpoint.birth(ENGINE)}


def given(record: Sequence[tuple]) -> Sequence[tuple]:
  """A record as boot is given it, as a host gives it: the engine of monty takes it through the opening of its
  sandbox, and a host of the engine of this interpreter gives what recorded of the Kernel makes of it."""
  return furb.record.recorded(ENGINE, list(record)) if engine is furb.python else record


JOURNALS: list = []


def journaled(record: Sequence[tuple] = ()) -> Sequence[tuple]:
  """The record a life of the suite boots on, as a host gives it, which last_journal gives until the next."""
  JOURNALS[:] = [given(record)]
  return JOURNALS[0]


def last_journal() -> Sequence[tuple]:
  """The record that journaled gave last, which the last life of the suite booted on."""
  return JOURNALS[0]


def life(
  world: Sand, record: Sequence[tuple] = (), **ears: Generator[tuple | set[str] | None, tuple]
) -> tuple[list[tuple], str]:
  """A life: the engine opened from a record, with the Kernel it takes, a World in memory, a generator that keeps
  every fact said in it, and the ears it is given after them; it gives what was said and the id of the root.
  """
  log: list[tuple] = []
  ended = {fact[1] for (fact, *_) in record if fact[0] == "done"}
  left = {fact[1] for (fact, *_) in record if fact[0] == "started" and fact[1] not in ended}
  world.cut = {fact[1]: tuple(fact) for (fact, *_) in record if fact[0] == "bash" and fact[1] in left}
  # boot takes any iterable of entries, so each life of the suite boots on an iterator.
  return log, engine.boot(iter(journaled(record)), **kernel(), probe=watched(log), world=world.hears(), **ears)


def machine(directory: Path, record: Path | None = None) -> tuple[Live, str]:
  """A life on the World of this machine, in a directory, on a record that it keeps when it is given one, which asks
  no model and offers the operator alone: the World, which a test ends, and the root."""
  live = Live(str(directory), roster=[])
  return live, engine.boot(journaled(live.opened(record, skills=False)), world=live.hears(), **live.ears, **kernel())


async def scratched(on: str) -> Path:
  """The scratch directory of a life as a program of the machine names it, which the sh of Git for Windows names in a
  form of its own, as /tmp."""
  shown = "import os; print(os.environ['TMPDIR'])"
  got = await engine.bash(f"{shlex.quote(sys.executable)} -c {shlex.quote(shown)}", on=on)
  return Path(got.stdout.content.strip())


def world_says(kind: str, about: str, *words: object) -> tuple:
  """A fact the World says from its own loop, under its own name, as a command, a wait or a model answers later."""
  token = site.set(WORLD)
  try:
    return engine.say(kind, about, *words)
  finally:
    site.reset(token)


async def until(fact: Callable[[], object], turns: int = 100_000) -> None:
  """Room for the loop until the fact holds, so that a test reads a state once the step that makes it is done, never
  after a count of turns that a slower engine or machine can leave short. The bound fails a step that never comes."""
  for _ in range(turns):
    if fact():
      return
    await asyncio.sleep(0)
  said = f"the fact never held in {turns} turns of the loop"
  raise AssertionError(said)


async def settle(n: int = 80) -> None:
  """Room for the loop to do what it still owes, so that finding nothing done means something."""
  for _ in range(n):
    await asyncio.sleep(0)


async def chained(label: str, source: str = "", n: int = 80) -> str:
  """A chain of a label, and of a source when it is given one, once the loop gave it room to stand on its origin."""
  made = engine.chain(label, source)
  await settle(n)
  return made


HELD = [["held", "/w/held.py", "held()", False]]
"""The kits of a standing whose one life word makes an act that lives until a control ends it."""


HELD_FILES = {
  "/w/a.txt": "one\ntwo\n",
  "/w/DOCTRINE.md": "Read first.\nThen act.\n",
  "/w/held.py": "def held(on=''):\n  def ear(id):\n    yield 'started', id\n    while True:\n      yield {id}\n  return act('held', on, controlled(ear))\n",
}
"""The files of a World that gives HELD: the doctrine and the file that defines held."""


def sown(**world: object) -> Sand:
  """The World of the suite: one file and the roster of the suite, with what else a test gives it by keyword."""
  return replace(Sand(files={"/w/a.txt": "one\ntwo\n"}), **world)


def born(*script: str, **world: object) -> tuple[Sand, list[tuple], str]:
  """A life on the World of the suite, which a test changes by keyword, whose models answer the root with the words
  of the script: the World, what was said in the life, and the root."""
  sand = sown(**world)
  log, root = life(sand)
  sand.script[root] = [*script]
  return sand, log, root


def granting(*script: str, **world: object) -> tuple[Sand, list[tuple], str]:
  """A life on the World of the suite that runs the kit grant, whose models answer the root with the words of
  the script: the World, what was said in the life, and the root."""
  sand = sown(**world)
  kit = next(one for one in _monty.official() if one["name"] == "grant")
  kit["life"] = ""
  log, root = life(sand, (), **{"extensions": _monty.played([kit])})
  sand.script[root] = [*script]
  return sand, log, root


def grant(usd: float | None = None, share: float | None = None, on: str = "") -> Act[None]:
  """A grant that the operator makes on a chain, through the verb that the kit grant defines in its module."""
  return engine.Act(engine.module(on)["grant"](usd=usd, share=share, on=on))


async def waiting(**world: object) -> tuple[Sand, list[tuple], str, Act[int], str, str]:
  """A life whose prompt waits on the reply of its rung, which no model answers until the test does: the World, what
  was said, the root, the prompt, the rung of the prompt and its reply."""
  sand, log, root = born(**world)
  act = engine.prompt(int, "count", on=root)
  await settle()
  return sand, log, root, act, said(log, "rung")[0][1], said(log, "reply")[0][1]


def wrote(rung: str, part: str, before: int) -> tuple:
  """A writing of a part of the word of a rung, said as the World says one."""
  return world_says("writing", rung, part, before)


async def lived() -> tuple[Sand, list[tuple], str]:
  """A life that reads a file, runs a command and returns what it came to: the World, what was said and the root."""
  sand, log, root = born(WORD)
  assert await engine.prompt(int, "read and run", on=root) == 2
  await settle()
  return sand, log, root


def slow() -> tuple[Sand, list[tuple], str, Act[Exit]]:
  """A life on the World of the suite whose command runs on until the test ends it: the World, what was said, the
  root and the command."""
  sand, log, root = born(auto=False)
  return sand, log, root, engine.bash("slow", on=root)


async def posed(shape: object = int, message: str = "how many?") -> tuple[Sand, list[tuple], str, Act]:
  """A life on the World of the suite whose root prompts the operator, once the loop gave the World room to take the
  prompt: the World, what was said, the root and the prompt."""
  sand, log, root = born()
  act = engine.prompt(shape, message, to=OPERATOR, on=root)
  await settle()
  return sand, log, root, act


async def hushed(*script: str) -> tuple[Sand, list[tuple], str, Act[int]]:
  """A life whose root is paused as the operator prompts it to count, once the loop gave it room: the World, what
  was said, the root and the prompt."""
  sand, log, root = born(*script)
  act = engine.prompt(int, "count", on=root)
  engine.pause(root)
  await settle()
  return sand, log, root, act


async def stalled() -> tuple[Sand, list[tuple], str, Act[int], str, str]:
  """A life whose prompt waits on a command that does not end: the World, what was said, the root, the prompt, the
  rung of the prompt and the command."""
  sand, log, root = born("x = bash('slow')\nclose((await x).code)", auto=False)
  act = engine.prompt(int, "go", on=root)
  await settle()
  return sand, log, root, act, said(log, "rung")[0][1], said(log, "bash")[0][1]


async def counted() -> tuple[list[tuple], str, Act, Act[int], str]:
  """A life whose prompt counts on what a rung its caller wrote bound: what was said, the root, that rung, the
  prompt and the rung of the prompt."""
  _, log, root = born("close(k + 1)")
  laid = engine.rung("k = 1", on=root)
  await laid
  act = engine.prompt(int, "count", on=root)
  assert await act == 2
  (step,) = [a[1] for a in said(log, "rung") if a[2] == act]
  return log, root, laid, act, step


def viewed(root: str) -> dict[str, dict]:
  """What a word reads of a life: each view of each chain by kind and by speaker, the outcome of each act, and each
  plain name of each module, which a module fact holds with the functions of its life."""
  facts: dict[tuple[str, str], list[str]] = {}
  outcomes: dict[str, str] = {}
  modules: dict[str, dict[str, str]] = {}
  kinds = (str, int, float, tuple, list, dict, engine.Text, engine.Exit, type(None))
  for one in [root, *[a[1] for a in engine.transcript(root, "chain")]]:
    every = engine.transcript(one)
    for of in {"", *(x[0] for x in every), *(x[2] for x in every)}:
      facts[one, of] = [repr(x[:3] if x[0] == "module" else x) for x in engine.transcript(one, of)]
    outcomes |= {x[1]: repr(engine.peek(x[1], ...)) for x in every if engine.question(x)}
    held = engine.module(one).items()
    modules[one] = {k: repr(v) for k, v in held if not k.startswith("__") and isinstance(v, kinds)}
  return {"facts": facts, "outcomes": outcomes, "modules": modules}


async def relived(sand: Sand, record: Sequence[tuple]) -> tuple[list[tuple], str]:
  """A later life on a kept record, with the World it is given."""
  log, root = life(sand, record)
  await settle(300)
  return log, root


class Tables(TypedDict):
  """The tables of a life that boot gives its journal by name."""

  outside: dict[str, Generator]
  known: dict[str, tuple]
  taken: set[str]
  held: dict[tuple[str, str], list[tuple]]
  holds: Callable[[str, list[tuple]], None]
  log: list[tuple]
  top: dict[str, int]


class Bare:
  """A journal that keeps nothing, as boot takes one: it gives back the four names that boot binds again as boot gives
  them, then the ear that it is given, and keeps those names and the tables that boot gives it by name."""

  def __init__(self, ear: Generator[object, Never]) -> None:
    self.ear = ear

  def __call__(self, numbered: object, offers: object, drive: object, lives: object, **tables: Unpack[Tables]) -> tuple:
    self.names, self.tables = (numbered, offers, drive, lives), tables
    return (*self.names, self.ear)


class Wrapping(Bare):
  """A bare journal that binds drive and lives again, each to a function that calls the one that boot gave it."""

  def __call__(self, numbered: object, offers: object, drive: object, lives: object, **tables: object) -> tuple:
    numbered, offers, drive, lives, ear = super().__call__(numbered, offers, drive, lives, **tables)  # ty: ignore[invalid-argument-type]
    self.drive, self.lives = partial(drive), partial(lives)
    return numbered, offers, self.drive, self.lives, ear


def keeping(heard: list[tuple], say: tuple | None = None) -> Generator[tuple | None, tuple]:
  """A generator that says one fact of its own at its birth when it is given one, and keeps every fact it hears."""
  if say is not None:
    yield say
  while True:
    if (word := (yield)) is not None:
      heard.append(word)


def pair() -> Generator[tuple | None, tuple]:
  """A generator that says two facts of its own at its birth and nothing after."""
  yield "done", "none://one", None
  yield "done", "none://two", None
  while True:
    yield


def dones(log: Sequence[tuple], kind: str) -> list[tuple]:
  """Every done said in the life of an act of that kind, in order."""
  return [a for a in said(log, "done") if engine.question((kind, a[1]))]


def tip(name: str, root: str = "chain1", standing: list = STANDS) -> list[tuple]:
  """The facts that a life enters in the record at its tip when nothing else happens in it: the stand that boot makes,
  and the answer of the World."""
  return [("stand", name, OPERATOR, root), ("done", name, WORLD, standing)]


def lasting(facts: Sequence[tuple]) -> list[tuple]:
  """The facts as they compare wherever they are read: a module by its kind, the chain it is about and who said it,
  since a module is the living dict of a chain, which every rung fills, and the engine of monty gives a copy of it."""
  return [a[:3] if a[0] == "module" else a for a in facts]


def said(log: Sequence[tuple], kind: str) -> list[tuple]:
  """Every fact of that kind that was said in the life, in order."""
  return [a for a in log if a[0] == kind]


def ids(facts: Sequence[tuple]) -> list[str]:
  """The id of every act among the facts, in the order they were said."""
  return [a[1] for a in facts if engine.question(a)]


def acts(log: Sequence[tuple]) -> dict[str, tuple]:
  """Every act that was said in the life, under its name, as the life holds it."""
  return {a[1]: a for a in log if engine.question(a)}


def paragraphs(got: Sequence[tuple]) -> list[str]:
  """Every paragraph the user turns of a fold hold, in order: what one fact that tells stands as. A blank line ends a
  paragraph that starts with a header, and a blank line that a header follows ends any paragraph, since the word of a
  rung stands with no header and may hold a blank line of its own: two words told one after the other read as one
  paragraph, as the model reads them. A quote holds no header: its text may hold a blank line and a line that starts
  with #, as a heading of markdown does. The close mark of a quote is the first line after its open mark that ends
  with it, as the engine reads one."""
  found: list[str] = []
  for role, py, _, _ in got:
    if role != "user" or not py:
      continue
    lines: list[str] = []
    closing = ""
    for line in py.split("\n"):
      if not closing and lines and lines[-1] == "" and (re.match(r"#\S", line) or re.match(r"#\S", lines[0])):
        found.append("\n".join(lines[:-1]))
        lines = []
      lines.append(line)
      if closing:
        closing = "" if line.endswith(closing) else closing
      elif opened := re.fullmatch(r"<s:(\w+)>", line):
        closing = f"</s:{opened[1]}>"
    found.append("\n".join(lines))
  return found


def heads(got: Sequence[tuple]) -> list[str]:
  """The header of every paragraph the user turns of a fold hold, in order, which is the first line of each."""
  return [one.split("\n", 1)[0] for one in paragraphs(got)]


def named(got: Sequence[tuple]) -> list[str]:
  """What each header of the user turns of a fold names, in order: the id of an act, or the kind of a query."""
  return [one[1:].split(" ", 1)[0] for one in heads(got)]


def stood(id: str, standing: list = STANDS) -> str:
  """The paragraph that a stand from inside an act tells of its answer: its header, then the bindings of the roster
  and of the actor of the standing."""
  roster, _, actor, *_ = standing
  return f"#{id}\n{id}_roster = {roster!r}\n{id}_actor = {actor!r}"


def opened(id: str, label: str, source: str = "", actor: str = "m/low", via: str = "") -> str:
  """The paragraph a chain tells of its open: its header, the bindings of its label and of its source, and its own
  binding."""
  words = [
    f"{id}_{word} = {value!r}"
    for word, value in (
      ("label", label),
      ("source", source),
      *(() if source else (("actor", actor), ("actor_via", via or "stand"))),
    )
    if value
  ]
  return "\n".join([f"#{id}", *words, f"{id}: Act[Never] = Act({id!r})"])


def of(got: Sequence[tuple], name: str) -> list[str]:
  """Every paragraph of the user turns of a fold whose header names that act, or an act of that kind, in order: a
  name that ends with a number is an act, and any other name is a kind."""
  named = name if name[-1:].isdigit() else rf"{name}\d+"
  return [one for one in paragraphs(got) if re.fullmatch(f"#{named}", one.split("\n", 1)[0].split(" ", 1)[0])]


def prompted(id: str, shape: str, message: str = "", thread: str = "") -> str:
  """The paragraph a prompt tells of its open: its header, the binding of a message of one line, the binding of the
  thread it is on, and its own binding."""
  return "\n".join(
    [
      f"#{id}",
      *[f"{id}_message = {message!r}"] * bool(message),
      *[f"{id}_thread = {thread!r}"] * bool(thread),
      f"{id}: Act[{shape}] = Act({id!r})",
    ]
  )


def fresh(root: str, *told: str) -> str:
  """The text that a fresh root runs as the told rung of its first rung: the paragraph of its open, and each
  paragraph told after it, joined by blank lines."""
  return "\n\n".join([opened(root, "root"), *told])


def swapped(to: object) -> None:
  """Every name of the engine that a module of the suite bound at import, and its checkpointer, rebound to the engine
  under test and to its checkpointer.

  A test reads the engine through the module it imported and through the names it took from it, so both are
  rebound, by identity: a name that is the same object in both engines stays as it is.
  """
  fro = furb_monty.engine if to is furb.python else furb.python
  seen: set[int] = set()
  # pytest drops the name conftest before it loads each conftest outside a package, so this module may stand under
  # no name, and it rebinds its own names as well.
  for names in [globals(), *(vars(mod) for mod in list(sys.modules.values()) if getattr(mod, "__file__", None))]:
    if id(names) in seen or not names["__file__"].startswith(BOUND):
      continue
    seen.add(id(names))
    for key, value in list(names.items()):
      if value is fro:
        names[key] = to
      elif value is CHECKPOINTERS[fro]:
        names[key] = CHECKPOINTERS[to]
      elif key in SURFACE and value is getattr(fro, key):
        names[key] = getattr(to, key)


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
  """Every test of the suites runs once on each engine; the hygiene laws read the files and run once."""
  path = metafunc.definition.path
  if "engine_of" in metafunc.fixturenames and path.parent in SUITES and path.name != "test_hygiene.py":
    metafunc.parametrize("engine_of", list(ENGINES), indirect=True)


def pytest_configure(config: pytest.Config) -> None:  # noqa: ARG001
  """The suite runs at the lowest priority, which each worker inherits, as each task of `cargo xtask` does: three agents
  share one machine with its owner, whose window stays responsive. A run that `nice` started lower stays there."""
  if hasattr(os, "getpriority") and os.getpriority(os.PRIO_PROCESS, 0) < 19:
    os.setpriority(os.PRIO_PROCESS, 0, 19)


@pytest.fixture(autouse=True, scope="session")
def cached(tmp_path_factory: pytest.TempPathFactory) -> None:
  """The cache that the catalog of each life of the suite reads, of its own, and not the one of the machine, and no
  local server of the machine. uv keeps the cache of the machine, which holds the packages of each kit that runs on it:
  a cache of its own made each worker take them from the index again, in seconds, past the bound of a test under load.
  On Windows uv reads no XDG_CACHE_HOME and keeps its cache in LOCALAPPDATA, so there it finds the one of the machine."""
  if sys.platform != "win32":
    machine = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    os.environ.setdefault("UV_CACHE_DIR", str(Path(machine) / "uv"))
  os.environ["XDG_CACHE_HOME"] = str(tmp_path_factory.mktemp("cache"))
  for name in ("FURB_LOCAL_URL", "FURB_LOCAL_KEY", "FURB_LOCAL_WINDOW", "FURB_LOCAL_TOKENS", "MAX_THINKING_TOKENS"):
    os.environ.pop(name, None)


@pytest.fixture(autouse=True)
def engine_of(request: pytest.FixtureRequest) -> Generator[str]:
  """The engine a test runs on, bound under every name the suite reads it by for the length of the test, and the life of
  monty that the test boots goes with it, so no test reads the life of an earlier test on the same worker."""
  which = getattr(request, "param", "python")
  if which == "monty" and request.node.originalname in MONTY_SKIPS:
    pytest.skip("the test boots on a Kernel of this interpreter, and the engine of monty holds its own")
  swapped(ENGINES[which])
  yield which
  swapped(furb.python)
  life = furb_monty.engine.LIFE
  if life is not None:
    life.end()
    furb_monty.engine.LIFE = None


# pytest loads this file as its plugin under a name of its own; the tests and the probe import it as conftest. One
# module object under both names keeps isinstance true against the classes above.
HARNESS = sys.modules[__name__]
"""HARNESS is this module, which the tests import as conftest, whatever name pytest loaded it under."""
sys.modules.setdefault("conftest", HARNESS)


def pytest_collectstart(collector: pytest.Collector) -> None:  # noqa: ARG001
  """Every collector sees this module under the name conftest: pytest drops that name before it loads a conftest of a
  folder outside a package, as one under .furb/skills, and a test would then import a second copy."""
  sys.modules["conftest"] = HARNESS


QUOTES = json.loads((Path(__file__).parent / "quotes.json").read_text(encoding="utf-8"))
"""QUOTES is the table of the quotes, which the engine and the watch of the provider read alike: each word, the python
that unquoted makes of it, and whether a quote stands open at its end."""


async def verbs(root: str, *kinds: str) -> None:
  """Give the module of a chain a verb for each kind, so that a later life could make again an act of that kind that a test makes with an ear of its own."""
  await engine.rung(
    "".join(f"def {k}(*words, on=''):\n  return act({k!r}, on, None, *words)\n\n" for k in kinds), on=root
  )
