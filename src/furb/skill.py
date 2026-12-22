"""The client of the process of a kit, in Python, as `@uael/furb/skill` is in TypeScript.

A life starts the process of a kit at the first act of a kind that the manifest of the kit names under `furb-acts`,
with `FURB_LIFE` and `FURB_SKILL`, and speaks to it on its stdin and its stdout, one frame of JSON for each line.
`Skill.attach` says its hello and attaches the life. The kit then answers the acts of its kinds, hears the facts of
the kinds that it asks, and says verbs that the life takes, as a fact that it learned of its own accord. The welcome of
the life names the folders of the life and each verb past those of the first protocol of a kit. The process of a kit draws
nothing: its word draws its views, and its window part, which `Part.attach` serves, draws the view of the window
that starts it. A kit whose manifest names `furb-models` answers each request of one of its models with
`asks`.

    skill = await Skill.attach(kinds=[])
    skill.answers("note_add", lambda fact: f"added {fact[4]}")
    await skill.closed

The types of the protocol stand in `furb.protocol`, which the schema of the daemon makes.
"""

import asyncio
import contextlib
import inspect
import json
import os
import sys
import threading
from collections.abc import Awaitable, Callable, Collection, Mapping
from typing import Protocol

from furb.protocol import PROTOCOL, Answer, Bill, Data, Failure, Frame, Kind, Peer

LIFE = "FURB_LIFE"
SKILL = "FURB_SKILL"
"""The variables that the life gives the process of a kit: the record of the life that it serves, and the name of its
kit."""

LIMIT = 1 << 30
"""The longest line that a connection reads: a frame of the life is one line, and a fact can hold a large text."""

type Fact = list[object]
"""A fact of the life as the life tells it: its kind, the act that it is about, who said it, and its words."""


class Write(Protocol):
  """What a kit tells as one of its models writes: the text and the thought that the model added, and the bill of the
  request so far, `{"usage": [read, wrote, cached, kept, dollars]}` with the `account` that serves it and whether a
  `subscription` pays it. Each bill takes the place of the one before it, and the life pays the last one when it ends
  the reply before the turn. An older life takes no bill, so the kit tells it none."""

  def __call__(self, text: str, thinking: str, bill: Bill | None = None) -> Awaitable[None]: ...


type Asking = Callable[[Mapping[str, object], Write], object]
"""The answer of a kit to a request of one of its models, with the `actor`, the `chain`, the `system` prompt, the
`messages` and the `settings`, which hold the `session` of the chain and the `max_thinking_tokens` of the turn: the word
of the turn, or the whole turn as `["assistant", word, usage, blocks]`, awaited when it is awaitable."""


class Refused(Exception):
  """A refusal of the life, named by its kind, as `closed` or `role`, and `refused` when it says no more."""

  def __init__(self, why: str, kind: str = "refused") -> None:
    super().__init__(why)
    self.kind = kind


class Closed(Exception):
  """A request that the life left with no answer when its stream closed, as when it ends."""


class Failed(Exception):
  """A failure of a model that a kit answers, which its `asking` raises in its own words with the kind of it, which says
  what the life does: `{"kind": "limit", "until": 1760000000}` waits for the end of a usage limit, a second of the
  epoch, or five minutes when it names none; `{"kind": "transient"}` asks again after a backoff;
  `{"kind": "signed_out"}` asks again every minute; and `{"kind": "overflow"}` refuses the turn as an Overflow. The life
  reads any other exception by its words alone."""

  def __init__(self, why: str, failure: Failure) -> None:
    super().__init__(why)
    self.failure = failure


class Writer(Protocol):
  """Where a connection writes its lines: a stream of asyncio, or the stdout of this process."""

  def write(self, data: bytes) -> object: ...

  def close(self) -> object: ...


class Stdout:
  """The stdout of this process, written whole for each line, which the life reads."""

  def write(self, data: bytes) -> None:
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()

  def close(self) -> None:
    sys.stdout.close()


def stdin() -> asyncio.StreamReader:
  """The stdin of this process as a stream, fed by a thread, since asyncio reads no pipe of stdin on Windows."""
  loop = asyncio.get_running_loop()
  reader = asyncio.StreamReader(LIMIT)

  def fed() -> None:
    for line in sys.stdin.buffer:
      loop.call_soon_threadsafe(reader.feed_data, line)
    loop.call_soon_threadsafe(reader.feed_eof)

  threading.Thread(target=fed, daemon=True).start()
  return reader


class Connection:
  """One connection to the life, after its hello. Each verb takes a number and its answer, in any order, and each
  frame that the life pushes goes to each listener of `pushed`. `closed` is done when the stream ends, from either
  side, and each verb that waits then raises `Closed`."""

  peer: Peer
  welcome: Data
  closed: asyncio.Future[None]

  def __init__(self, reader: asyncio.StreamReader, writer: Writer) -> None:
    self.reader, self.writer = reader, writer
    self.next = 0
    self.waiting: dict[int, asyncio.Future[Answer]] = {}
    self.listeners: list[Callable[[Frame], object]] = []
    self.closed = asyncio.get_running_loop().create_future()
    self.reading = asyncio.ensure_future(self.read())

  async def hello(self, kind: Kind, name: str | None = None) -> None:
    """The hello of this connection, as a peer of a kind, with the name of its kit, and the peer that the life
    welcomes."""
    hello: dict[str, object] = {"verb": "hello", "protocol": PROTOCOL, "kind": kind, "name": name}
    welcome = await self.ask(hello)
    if welcome["answer"] != "welcome":
      self.close()
      why = f"The life gave {welcome['answer']}, and no welcome."
      raise Refused(why)
    self.welcome = welcome["data"]
    self.peer = self.welcome["peer"]

  async def ask(self, verb: Mapping[str, object]) -> Answer:
    """The answer of the life to a verb, or its refusal as a `Refused`. A field that is None is not said."""
    if self.closed.done():
      why = "This connection holds no stream to the life."
      raise Closed(why)
    number, self.next = self.next, self.next + 1
    waits = self.waiting[number] = asyncio.get_running_loop().create_future()
    said = {"id": number, **{key: value for key, value in verb.items() if value is not None}}
    self.writer.write(json.dumps(said).encode() + b"\n")
    return await waits

  def pushed(self, listener: Callable[[Frame], object]) -> Callable[[], None]:
    """Each frame that the life pushes from now on, heard until the call that this gives."""
    self.listeners.append(listener)
    return lambda: self.listeners.remove(listener)

  def close(self) -> None:
    self.writer.close()

  async def read(self) -> None:
    try:
      # A life that resets the stream ends it as one that closes it.
      with contextlib.suppress(ConnectionError):
        while line := await self.reader.readline():
          if line.strip():
            self.heard(json.loads(line))
    finally:
      for waits in self.waiting.values():
        waits.done() or waits.set_exception(Closed("The life closed the connection."))
      self.waiting.clear()
      self.writer.close()
      self.closed.set_result(None)

  def heard(self, frame: Frame) -> None:
    if frame["frame"] in ("reply", "refused"):
      waits = self.waiting.pop(frame.get("id") or 0, None)
      if waits is None or waits.done():
        return
      if frame["frame"] == "reply":
        waits.set_result(frame["answer"])
      else:
        waits.set_exception(Refused(frame["why"], frame["error"]["error"]))  # ty: ignore[invalid-typed-dict-key]
      return
    for listener in list(self.listeners):
      listener(frame)


class Skill:
  """The process of a kit as a peer of its life: it attaches the life under the name of its kit, hears the facts of the
  kinds that it asked, answers the acts of its kinds, and says verbs to the life, which the life takes."""

  def __init__(self, connection: Connection, name: str, life: str, kinds: Collection[str] | None) -> None:
    self.connection, self.name, self.life, self.kinds = connection, name, life, kinds
    self.facts: list[Callable[[Fact, int], object]] = []
    self.answering: dict[str, Callable[[Fact], object]] = {}
    self.running: dict[str, asyncio.Task[None]] = {}
    self.asking: Asking | None = None
    self.held: list[tuple[int, Mapping[str, object]]] = []
    self.turns: dict[int, asyncio.Task[None]] = {}
    connection.pushed(self.pushed)

  @classmethod
  async def attach(
    cls,
    kinds: Collection[str] | None = None,
    start: int = 0,
    env: Mapping[str, str] = os.environ,
    streams: tuple[asyncio.StreamReader, Writer] | None = None,
    answering: Callable[[Mapping[str, object]], Mapping[str, Callable[[Fact], object]]] | None = None,
  ) -> Skill:
    """The kit of this process attached to its life, on the stdin and the stdout of this process unless `streams`
    names others, from the variables that the life gave it. It hears the facts of the kinds that it names, each kind
    when it names none, from the place `start` of the life. `answering` makes, from the welcome of the life, the answer
    of each kind of act that the kit answers, as answers takes it: the life gives the acts that wait for the kit as
    soon as it attaches, so a kit answers each of them only when its answers stand before it attaches."""
    life, name = env.get(LIFE), env.get(SKILL)
    if life is None or not name:
      why = f"A process of a kit needs {LIFE} and {SKILL}, which its life gives it."
      raise LookupError(why)
    reader, writer = streams or (stdin(), Stdout())
    connection = Connection(reader, writer)
    await connection.hello("skill", name)
    skill = cls(connection, name, life, kinds)
    for kind, answer in (answering(connection.welcome) if answering else {}).items():
      skill.answers(kind, answer)
    await connection.ask({"verb": "attach", "life": life, "from": start})
    return skill

  @property
  def closed(self) -> asyncio.Future[None]:
    """Done when the stream of the life ends, as at the end of the life."""
    return self.connection.closed

  def heard(self, listener: Callable[[Fact, int], object]) -> Callable[[], None]:
    """Each fact of a kind that the skill asked, with its place in the log, in the order of the log, from now on."""
    self.facts.append(listener)
    return lambda: self.facts.remove(listener)

  def answers(self, kind: str, answer: Callable[[Fact], object]) -> Callable[[], None]:
    """Each act of a kind that the life gives the kit, and that is not done, answered from now on, whatever kinds the
    kit hears: the kit closes it with what `answer` gives for its fact, awaited when it is awaitable, or with a refusal
    that names what it raised. An act that is done already gets no answer, and the done of an act that a control
    ended cancels its answer."""
    self.answering[kind] = answer

    def unanswered() -> None:
      self.answering.pop(kind, None)

    return unanswered

  async def answered(self, fact: Fact, answer: Callable[[Fact], object]) -> None:
    act = str(fact[1])
    try:
      await self.say({"verb": "peek", "act": act})
    except Refused:
      try:
        got = answer(fact)
        value = json.dumps(await got if inspect.isawaitable(got) else got)
      except Exception as no:
        value = json.dumps({"is": "Refused", "args": [str(no) or type(no).__name__]})
      await self.say({"verb": "close", "act": act, "value": value})

  def asks(self, asking: Asking) -> None:
    """Each request of a model that the kit provides answered from now on with what `asking` gives for it, and its
    `write` tells the life what the model adds to its text and to its thought as it writes. An `asking` that raises
    gives no turn, and a `Failed` says what the life does of it. A request that came before waits for it. A life that
    ends a reply before its turn cancels its `asking`, and takes no turn of it."""
    self.asking = asking
    held, self.held = self.held, []
    for ask, request in held:
      self.taken(ask, request, asking)

  def taken(self, ask: int, request: Mapping[str, object], asking: Asking) -> None:
    task = self.turns[ask] = asyncio.ensure_future(self.asked(ask, request, asking))
    task.add_done_callback(lambda _: self.turns.pop(ask, None))

  async def asked(self, ask: int, request: Mapping[str, object], asking: Asking) -> None:
    async def write(text: str, thinking: str, bill: Bill | None = None) -> None:
      told: dict[str, object] = {"verb": "wrote", "ask": ask, "text": text, "thinking": thinking}
      # An older life refuses a field that it does not know.
      if bill is not None and "bill" in self.connection.welcome.get("capabilities", []):
        told["bill"] = bill
      await self.say(told)

    try:
      got = asking(request, write)
      got = await got if inspect.isawaitable(got) else got
      turn = ["assistant", got, None, None] if isinstance(got, str) else got
      verb: dict[str, object] = {"verb": "answered", "ask": ask, "turn": turn}
    except Exception as no:
      verb = {"verb": "answered", "ask": ask, "why": str(no) or type(no).__name__}
      # An older life refuses a field that it does not know, and reads the failure by its words.
      if isinstance(no, Failed) and "failure" in self.connection.welcome.get("capabilities", []):
        verb["failure"] = no.failure
    await self.say(verb)

  async def say(self, verb: Mapping[str, object]) -> Answer:
    """The answer of the life to a verb that the kit says."""
    return await self.connection.ask({**verb, "life": self.life})

  async def fact(self, kind: str, about: str, *words: object) -> None:
    """A fact said to the life of its own accord, of a kind, about a chain or an act, with words of JSON, which a life
    that names the capability `fact` in its welcome takes."""
    if "fact" not in self.connection.welcome.get("capabilities", []):
      why = "This life takes no fact from a kit: it is older than the capability fact."
      raise Refused(why)
    said = [json.dumps(one) for one in words]
    await self.say({"verb": "fact", "kind": kind, "about": about, "words": said})

  async def settings(self) -> dict[str, object]:
    """The value of each key of the kit, as the configs give it, else the default of its file of keys, which a life
    that names the capability `config` in its welcome gives. The life says a fact `configured` at each change of a
    key through the configs of its window, with the key and the value that wins for it, which a kit hears."""
    if "config" not in self.connection.welcome.get("capabilities", []):
      why = "This life gives no config to a kit: it is older than the capability config."
      raise Refused(why)
    return valued(await self.say({"verb": "config", "config": {"action": "get"}}), self.name, "life")

  async def run(self, word: str, on: str | None = None) -> str:
    """A word run on a chain, the root unless it names one: the name of its rung."""
    return named(await self.say({"verb": "run", "word": word, "on": on}))

  async def prompt(self, shape: str, message: str, to: str | None = None, on: str | None = None) -> str:
    """A prompt on a chain, of a shape, with a message, to an actor: the name of the prompt."""
    return named(await self.say({"verb": "prompt", "shape": shape, "message": message, "to": to, "on": on}))

  def close(self) -> None:
    self.connection.close()

  def pushed(self, frame: Frame) -> None:
    match frame:
      case {"frame": "ask", "life": self.life, "ask": int(ask), "request": dict(request)}:
        if self.asking is None:
          self.held.append((ask, request))
        else:
          self.taken(ask, request, self.asking)
      case {"frame": "unasked", "life": self.life, "ask": int(ask)}:
        self.held = [one for one in self.held if one[0] != ask]
        if (turn := self.turns.get(ask)) is not None:
          turn.cancel()
      case {"frame": "event", "life": self.life, "seq": int(seq), "event": {"event": "fact", "data": list(fact)}}:
        if (answer := self.answering.get(str(fact[0]))) is not None:
          task = self.running[str(fact[1])] = asyncio.ensure_future(self.answered(fact, answer))
          task.add_done_callback(lambda _: self.running.pop(str(fact[1]), None))
        elif fact[0] == "done" and (task := self.running.get(str(fact[1]))) is not None:
          task.cancel()
        if self.kinds is None or fact[0] in self.kinds:
          for listener in list(self.facts):
            listener(fact, seq)


class Part:
  """The window part of a kit as the view of its window: the window that starts it tells it the mount of its view,
  each gesture of the operator on a node of the view and its end, and takes the tree and each effect of the view that
  the part says. No record keeps them, and the part runs on the machine of the window, so what it reaches, as the
  microphone, is the one of the operator."""

  def __init__(self, connection: Connection) -> None:
    self.connection = connection
    self.mount: asyncio.Future[None] = asyncio.get_running_loop().create_future()
    self.viewer, self.slot, self.skill = "", {}, ""
    self.version = 0
    self.events: list[Callable[[Frame], object]] = []
    connection.pushed(self.pushed)

  @classmethod
  async def attach(cls, streams: tuple[asyncio.StreamReader, Writer] | None = None) -> Part:
    """The window part of this process, on its stdin and its stdout unless `streams` names others, once its window
    mounted its view, or `Closed` when the window ends first."""
    reader, writer = streams or (stdin(), Stdout())
    part = cls(Connection(reader, writer))
    await asyncio.wait([part.mount, part.closed], return_when=asyncio.FIRST_COMPLETED)
    if not part.mount.done():
      why = "The window ended before it mounted the view of its part."
      raise Closed(why)
    return part

  @property
  def closed(self) -> asyncio.Future[None]:
    """Done when the stream of the window ends, as when the window ends."""
    return self.connection.closed

  def heard(self, listener: Callable[[Frame], object]) -> Callable[[], None]:
    """Each gesture of the operator on a node of the view from now on, as the frame `view.event` gives it, with the
    node, the kind and the value."""
    self.events.append(listener)
    return lambda: self.events.remove(listener)

  async def draw(self, tree: Mapping[str, object], slot: Mapping[str, object] | None = None) -> None:
    """The tree of the view, a node of the protocol as a dict, which takes the place of the tree before it, in the slot
    of the window that it names, as `{"slot": "overlay"}`, or in the one of the mount."""
    self.version += 1
    await self.connection.ask(
      {"verb": "view.tree", "viewer": self.viewer, "slot": slot or self.slot, "version": self.version, "tree": tree}
    )

  async def effect(self, effect: Mapping[str, object]) -> None:
    """An effect that the part asks of its window, as `{"effect": "spoken", "text": "open the", "done": False}`."""
    await self.connection.ask({"verb": "view.effect", "viewer": self.viewer, "effect": effect})

  async def settings(self) -> dict[str, object]:
    """The value of each key of the kit, as the configs of the project of the window and of its machine give it, else
    the default of its file of keys, which the window gives as a life gives them to the process of a kit. A part hears
    no fact `configured`, so it asks again for a value that the operator may have changed since."""
    answer = await self.connection.ask({"verb": "config", "life": "", "config": {"action": "get"}})
    return valued(answer, self.skill, "window")

  async def turns(self) -> list[list[object]]:
    """The turns of the chain of the thread that the operator reads in the window, as its model reads them, each as
    `[role, text, usage, blocks]`, or `Refused` when no thread is open."""
    answer = await self.connection.ask({"verb": "turns", "life": ""})
    if answer["answer"] != "values":
      why = f"The window gave {answer['answer']}, and no turns."
      raise Refused(why)
    return [one for one in answer["data"] if isinstance(one, list)]

  def close(self) -> None:
    self.connection.close()

  def pushed(self, frame: Frame) -> None:
    match frame:
      case {"frame": "view.mount", "viewer": str(viewer), "slot": dict(slot), "skill": str(skill)} if (
        not self.mount.done()
      ):
        self.viewer, self.slot, self.skill = viewer, slot, skill
        self.mount.set_result(None)
      case {"frame": "view.event"}:
        for listener in list(self.events):
          listener(frame)


def valued(answer: Answer, skill: str, peer: str) -> dict[str, object]:
  """The value of each key of a kit, as the answer `values` of a verb `config` of a peer gives each key of the
  configs."""
  if answer["answer"] != "values":
    why = f"The {peer} gave {answer['answer']}, and no values."
    raise Refused(why)
  keys = [one for one in answer["data"] if isinstance(one, dict) and one.get("skill") == skill]
  return {one["key"][1]: one["value"] for one in keys}


def named(answer: Answer) -> str:
  """The act that a verb made, as the answer of the daemon names it."""
  if answer["answer"] != "act":
    why = f"The life gave {answer['answer']}, and no act."
    raise Refused(why)
  return answer["data"]


__all__ = [
  "LIFE",
  "SKILL",
  "Asking",
  "Closed",
  "Connection",
  "Fact",
  "Part",
  "Refused",
  "Skill",
  "Stdout",
  "Write",
  "Writer",
  "stdin",
]
