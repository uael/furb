"""The Kernel, which runs the word of a rung where the engine runs, in the module of its chain.

One Kernel serves both engines: this interpreter imports this module, and the sandbox of the crate loads it. Each
gives the Kernel the names of its engine, which it reads at each use and never holds, since boot binds the bus into
the engine and a name rebound is used from the next use on.

A word answers by a close and never by a return: a body of a module takes no return, so a word that holds one is no
python and its run is done with a SyntaxError.

A word runs in parts when the World says the statements of it that its model finished, each as a writing of its
rung, before the model wrote the rest. A writing is a fact and no act: the World says it and awaits nothing, so it
stands at a yield while the part runs and takes each reply that the part makes a chain ask. The Kernel runs the parts
of a word in their order, says that each ran, with what it raised, and the run of the rung then runs what the parts
left of the word, so a statement of a word runs once, wherever the word came from.
"""

import asyncio
import re
from ast import PyCF_ALLOW_TOP_LEVEL_AWAIT
from collections.abc import Callable, Coroutine, Generator
from contextvars import ContextVar

type Names = dict[str, object]
"""The names of the engine: its module, in which every word runs in the module of its chain."""
type Ear = Generator[tuple | set[str] | None, tuple | None]
"""An ear, as the engine hears one."""


CHECK = re.compile(
  r"(?:^|[;&|\n]\s*)(?:(?P<search>(?:[ef]?grep|rg|test|\[)\s|git\s[^;&|\n]*--(?:quiet|is-ancestor)\b)"
  r"|(?P<difference>(?:diff|cmp)\s|git\s[^;&|\n]*--exit-code\b))[^;&|\n]*\Z"
)


def accepted(command: str, ended: object) -> bool:
  """The default policy of the codes of a command: the code 0, and the code 1 of the check that ends the command, since
  sh gives the code of the last command of a pipeline. A search exits 1 and writes nothing, or a count of 0, when it
  finds nothing, so a search that wrote more failed before it, as a cd that failed in front of it. A difference
  exits 1 and writes the difference."""
  code = getattr(ended, "code")  # noqa: B009
  if code == 0:
    return True
  found = CHECK.search(command.strip()) if code == 1 else None
  if not found:
    return False
  wrote = getattr(ended, "stdout").content + getattr(ended, "stderr").content  # noqa: B009
  return bool(found["difference"]) or not wrote.strip().strip("0").strip()


def verb(names: Names, which: str) -> Callable[..., object]:
  """One name of the engine that is a verb."""
  got = names[which]
  assert callable(got), which
  return got


def refusing(names: Names, why: str) -> BaseException:
  """A refusal of the engine, with why it refuses."""
  made = verb(names, "Refused")(why)
  assert isinstance(made, BaseException)
  return made


def dangling(names: Names, lost: list[str]) -> None:
  """The refusal of the calls of the async functions that a step of a word lost with their bodies never started, each
  named once, with both ways to run one."""
  if lost:
    raise refusing(
      names,
      "; ".join(
        f"`{x}` is an async function, which runs nothing until it is awaited: write `await {x}(...)`, or run it in the"
        f" background with `asyncio.create_task({x}(...))`"
        for x in dict.fromkeys(lost)
      ),
    )


def unsettled(names: Names, rung: str, got: object) -> BaseException | None:
  """Why a wait for what is awaited cannot end, as the refusal that the awaiter raises where it waited, or nothing: a
  rung awaits an act, or a future of the loop of the words, as the bare yield of asyncio.sleep(0) is the next turn of
  that loop, and nothing else, a chain and a name of no act never settle, and the end of its own rung or of its own run
  depends on the word itself. The operator awaits from no rung, so its rung is empty."""
  if got is None or getattr(got, "_asyncio_future_blocking", None) is not None:
    return None
  if not isinstance(got, str):
    return refusing(names, f"a rung awaits an act, and {got!r} is none")
  made = verb(names, "get")(got)
  if verb(names, "question")(("chain", got)) or not isinstance(made, tuple):
    return refusing(names, got + " never settles")
  own = got == rung or (verb(names, "question")(("run", got)) and made[4] == rung)
  if own and not verb(names, "over")(got):
    return refusing(names, f"{rung} cannot await its own completion through {got}")
  return None


def ran_in(word: str, rung: str, module: dict[str, object]) -> object:
  """The word of a rung, run in the globals of its chain.

  A rung may await at its top level, so the word is compiled as a body of a module that takes one: a word that
  awaits gives back what carries it forward, and a word that does not is over where it began.
  """
  return eval(compile(word, rung, "exec", flags=PyCF_ALLOW_TOP_LEVEL_AWAIT), module)  # noqa: S307


class Future:
  """A future of the loop of the words of a life, which takes the methods of asyncio.Future that gather and a task
  read, so the asyncio of each engine takes it: a task waits on it, and gather settles one. The callbacks of a future
  that is done run on its loop, each in the order that it came."""

  _asyncio_future_blocking = False

  def __init__(self, loop: Loop) -> None:
    self._loop = loop
    self._cancel_message: object = None
    self.state = ""
    self.value: object = None
    self.callbacks: list[Callable[[Future], object]] = []

  def get_loop(self) -> Loop:
    return self._loop

  def done(self) -> bool:
    return self.state != ""

  def cancelled(self) -> bool:
    return self.state == "cancelled"

  def _make_cancelled_error(self) -> BaseException:
    return asyncio.CancelledError(*[x for x in [self._cancel_message] if x is not None])

  def result(self) -> object:
    if self.exception() is not None:
      raise self.value  # ty: ignore[invalid-raise]
    return self.value

  def exception(self) -> BaseException | None:
    if self.state == "":
      why = "the future is not done"
      raise RuntimeError(why)
    if self.state == "cancelled":
      raise self._make_cancelled_error()
    return self.value if self.state == "raised" else None  # ty: ignore[invalid-explicit-return]

  def add_done_callback(self, fn: Callable[[Future], object], *, context: object = None) -> None:  # noqa: ARG002
    if self.done():
      self._loop.call_soon(fn, self)
    else:
      self.callbacks.append(fn)

  def set_result(self, value: object) -> None:
    self.settle("result", value)

  def set_exception(self, raised: BaseException) -> None:
    self.settle("raised", raised)

  def cancel(self, msg: object = None) -> bool:
    if self.done():
      return False
    self._cancel_message = msg
    self.settle("cancelled", None)
    return True

  def settle(self, state: str, value: object) -> None:
    if self.done():
      why = "the future is done already"
      raise RuntimeError(why)
    self.state, self.value, done = state, value, self.callbacks
    self.callbacks = []
    for fn in done:
      self._loop.call_soon(fn, self)

  def __await__(self) -> Generator[Future, object, object]:
    if not self.done():
      self._asyncio_future_blocking = True
      yield self
    return self.result()


class Task(Future):
  """A coroutine that a word gave the loop of the words, as asyncio.create_task and asyncio.gather make one: the Kernel
  steps it as it steps the word, as a job of the rung of that word, and the task is done with what the coroutine gave.
  A task that is cancelled raises CancelledError where it waits at its next step, as in CPython; an act that it waits
  for goes on, since only a cancel that the transcript shows ends an act."""

  def __init__(self, loop: Loop, awaitable: object, rung: str) -> None:
    Future.__init__(self, loop)
    self.rung, self.gave, self.inner = rung, None, awaitable
    self.coro = self.ran(awaitable)
    self.waiting: object = None
    self.cancelling: BaseException | None = None
    loop.call_soon(loop.held.carry, self, None)

  async def ran(self, awaitable: object) -> None:
    """What the task awaits, whose value it keeps: monty gives the loop an act of a gather as it is, and its
    StopIteration carries no value."""
    self.gave = await awaitable  # ty: ignore[invalid-await]

  def cancel(self, msg: object = None) -> bool:
    """The task, cancelled at its next step: a future that it waits on is cancelled, and a task that waits for an act
    steps at the next turn of the loop."""
    if self.done():
      return False
    self.cancelling = asyncio.CancelledError(*[x for x in [msg] if x is not None])
    if getattr(self.waiting, "_asyncio_future_blocking", None) is not None:
      getattr(self.waiting, "cancel")(msg)  # noqa: B009
    elif self.waiting is not None:
      self.waiting = None
      self._loop.call_soon(self._loop.held.carry, self, None)
    return True


class Loop:
  """The loop of the words of a life, which the Kernel runs as the running loop of asyncio while it steps a word, so
  asyncio.gather and asyncio.create_task of a word make tasks that the Kernel steps. It runs what is ready at the end of
  each fact that the Kernel hears, in the order that it came, so the order in which the tasks of a word run is a
  function of the record alone, and a later life runs them in the same order. What an ear asks of the running loop
  while a word makes an act goes to the loop that ran before, which is that ear's own."""

  def __init__(self, held: Running) -> None:
    self.held = held
    self.ready: list[tuple[Callable[..., object], tuple]] = []
    self.outer: object = None

  def mine(self) -> bool:
    """Whether the Kernel or a word speaks, and not an ear that a word made an act of."""
    site = self.held.site.get()
    return site == self.held.me or bool(verb(self.held.names, "question")(("rung", site)))

  def get_debug(self) -> bool:
    return False

  def is_running(self) -> bool:
    return True

  def is_closed(self) -> bool:
    return False

  def call_exception_handler(self, context: object) -> None:
    """A future that no one read raised: the word that awaited nothing of it lost it, as CPython only logs it."""

  def call_soon(self, callback: Callable[..., object], *args: object, context: object = None) -> None:
    if not self.mine():
      return getattr(self.outer, "call_soon")(callback, *args, context=context)  # noqa: B009
    self.ready.append((callback, args))
    return None

  def create_future(self) -> object:
    return Future(self) if self.mine() else getattr(self.outer, "create_future")()  # noqa: B009

  def create_task(self, coro: object, *, name: object = None, context: object = None) -> object:
    if not self.mine():
      return getattr(self.outer, "create_task")(coro, name=name, context=context)  # noqa: B009
    task = Task(self, coro, self.held.site.get())
    self.held.tasks.append(task)
    return task

  def __getattr__(self, name: str) -> object:
    if self.outer is None or self.mine():
      why = f"the loop of a word has no {name}: a word awaits acts, as wait(seconds, act)"
      raise AttributeError(why)
    return getattr(self.outer, name)

  def rest(self) -> None:
    """What is ready, run in the order that it came, until nothing is."""
    while self.ready:
      callback, args = self.ready.pop(0)
      callback(*args)

  def enter(self) -> object:
    """The loop set as the running loop of asyncio for a step of a word, and the loop that ran before it, which leave
    sets again."""
    outer = getattr(asyncio, "_get_running_loop")()  # noqa: B009
    if outer is not self:
      self.outer = outer
    getattr(asyncio, "_set_running_loop")(self)  # noqa: B009
    return outer

  def leave(self, outer: object) -> None:
    getattr(asyncio, "_set_running_loop")(outer)  # noqa: B009


class Running:
  """The runs of one life: the word of each rung that stands, in the parts that the life runs it in.

  The Kernel takes a run as that run, and begins its word when it hears that it took it, in the globals of its chain
  and as its rung, which is what makes a fact of the word the rung's own. When the word waits for an act that is not
  done, it makes a wants as the run, and carries the word forward at the done of that wants. It says the run done,
  as the run, with what the word gave.

  A writing is a fact that holds a part of the word of a rung, which the World says as the model of the rung writes
  it, and the Kernel runs that part from when it hears the writing, as it runs a run. A job is a run, or the part of
  a writing, which is no act and so has a name of the Kernel alone. The jobs of one rung stand in a line, and the
  Kernel runs the job at the head of that line, so the statements of a word run in their order and a statement that
  waits holds the statements after it. It keeps the word of each rung as far as it ran it, so a run runs what the
  writings of its rung left, and what a part raised, which is the raise of the word: the run of the rung is done
  with it. When the part of a writing is over, the Kernel says that it ran, as its rung, with what it raised. A part
  that waits for an act while its model writes makes no wants, since its rung waits for the turn of its model, and
  goes on at the done of that act. Once a run of its rung stands, the part waits as that run, with a wants, as each
  job of the run does, so the chain knows each act that a word of it awaits.
  """

  def __init__(self, names: Names) -> None:
    site, hearer = names["site"], names["hearer"]
    assert isinstance(site, ContextVar)
    assert isinstance(hearer, ContextVar)
    self.site: ContextVar[str] = site
    self.hearer: ContextVar[str] = hearer
    # A name of the engine is read at each use and never held: boot binds the bus into the engine itself, and a
    # rebound name is used from the next use on, so a verb kept here would be the one that stood before it.
    self.names = names
    self.frames: dict[str, Coroutine[object, object, object]] = {}
    self.taken: set[str] = set()
    self.waits: dict[str, str] = {}
    self.cut: set[tuple[str, str]] = set()
    self.ran: dict[str, str] = {}
    self.modules: dict[str, dict[str, object]] = {}
    self.line: dict[str, list[str]] = {}
    self.broke: dict[str, BaseException] = {}
    self.driving: set[str] = set()
    self.awaits: dict[str, list[str]] = {}
    self.parts: dict[str, tuple[str, str, int]] = {}
    self.heard = 0
    # The Kernel speaks as its ear when it runs what its loop holds, and a word speaks as its rung.
    self.me = self.site.get()
    self.loop = Loop(self)
    self.tasks: list[Task] = []
    self.holding: dict[str, tuple[str, BaseException | None]] = {}

  def rung_of(self, job: str | Task) -> str:
    """The rung of a job or of a task."""
    return job.rung if isinstance(job, Task) else self.of(job)[2]

  def first(self, rung: str) -> str:
    """The rung that a rung retells, or nothing for a rung that retells none, as a told rung, which is no act."""
    made = verb(self.names, "get")(rung)
    return str(made[5]) if isinstance(made, tuple) else ""

  def of(self, job: str) -> tuple[str, str, str, str, int]:
    """The job, as the life holds it: its kind, its chain, its rung, its word, and how many characters of the word
    of its rung stand before that word, which no run counts, since a run carries the word whole."""
    if job in self.parts:
      rung, part, before = self.parts[job]
      return "writing", str(verb(self.names, "scope")(rung)), rung, part, before
    got = verb(self.names, "get")(job)
    assert isinstance(got, tuple)
    kind, _, _, chain, rung, word, *_ = got
    return str(kind), str(chain), str(rung), str(word), 0

  def wrote(self, rung: str, part: str, before: int) -> str:
    """A writing heard, as a job of its rung, under a name of the Kernel that no act takes."""
    self.heard += 1
    job = f"{rung} part {self.heard}"
    self.parts[job] = (rung, part, before)
    return job

  def took(self, run: str) -> None:
    """The run, taken as that run, which is what the Kernel says of it first."""
    with self.site.set(run):
      verb(self.names, "say")("started", run)
    self.taken.add(run)

  def ended(self, run: str, got: BaseException | None) -> None:
    """The word, or the part of it that a writing holds, is over: a run is done with what the word gave, as that
    run, and the rung says that the part of a writing ran, with what it raised. The frame of the job and the wants it
    waits on are dropped, so no done that comes later carries a word that is gone. What a part raised is the raise of
    the word, which the run of its rung is done with, and the job after it in the line of its rung runs."""
    kind, _, rung, _, before = self.of(run)
    self.frames.pop(run, None)
    self.cuts(rung, lambda one: one == run)
    self.awaits = {made: kept for made, ones in self.awaits.items() if (kept := [x for x in ones if x != run])}
    if isinstance(got, BaseException):
      self.broke[rung] = got
    line = self.line.get(rung) or []
    if run in line:
      line.remove(run)
    if kind == "run":
      self.close(run, rung, got)
    else:
      del self.parts[run]
      with self.site.set(rung):
        verb(self.names, "say")("ran", rung, before, got)
    self.drives(rung)

  def close(self, run: str, rung: str, got: BaseException | None) -> None:
    """The word of a run is over: the run is done once each task that the word made is over too, and it stands until
    then, so each task waits through a wants of it. The run of a crafted rung is done with its word, since every
    other word and prompt of its chain waits for that rung: its tasks go on and wait with no wants."""
    crafted = verb(self.names, "crafted")(rung)
    assert isinstance(crafted, list)
    if rung not in crafted and any(x.rung == rung and not x.done() for x in self.tasks):
      self.holding[rung] = (run, got)
    else:
      for made, job in self.let_go(lambda one: isinstance(one, Task) and one.rung == rung):
        self.awaits.setdefault(made, []).append(job)  # ty: ignore[invalid-argument-type]
      self.finish(run, rung, got)

  def let_go(self, picks: Callable[[str | Task], bool]) -> list[tuple[str, str | Task]]:
    """Each wants through which a job that picks names waits, said done with CancelledError, as that wants, since that
    job waits through it no more; gives the act that each awaited, with its job."""
    gone = [(wants, job) for wants, job in self.waits.items() if picks(job)]
    for wants, _ in gone:
      del self.waits[wants]
      with self.site.set(wants):
        verb(self.names, "over")(wants) or verb(self.names, "say")("done", wants, self.cancelled())
    return [(self.made(wants), job) for wants, job in gone]

  def cuts(self, rung: str, picks: Callable[[str | Task], bool]) -> None:
    """Each wants of the jobs of a rung that picks names, let go since a cancel or a close cut the word where it waits,
    and the act that each awaited, kept, so a rung that retells that word ends at the same place."""
    self.cut |= {(rung, made) for made, _ in self.let_go(picks)}

  def made(self, wants: str) -> str:
    """The act that a wants waits for."""
    asked = verb(self.names, "get")(wants)
    assert isinstance(asked, tuple)
    return str(asked[4])

  def answer(self) -> None:
    """Each wants whose act is done and whose rung no pause covers, said done with what that act came to, as that
    wants, so a pause over the rung holds the word and a wake lets it go on. The job that waits through it goes on
    when the Kernel hears that done, at a later turn of the bus."""
    over, paused, peek = (verb(self.names, x) for x in ("over", "paused", "peek"))
    for wants, job in list(self.waits.items()):
      made = self.made(wants)
      if not over(wants) and over(made) and not paused(self.rung_of(job)):
        with self.site.set(wants):
          verb(self.names, "say")("done", wants, peek(made))

  def finish(self, run: str, rung: str, got: BaseException | None) -> None:
    """The run of a word, said done with what the word gave, as that run, unless the record ended it already. A
    TimeoutError is said as no act: the bound of a turn raises it, which a later life does not meet again, so the
    record keeps it, and a later life says it at its place in the record."""
    with self.site.set("" if isinstance(got, TimeoutError) else run):
      verb(self.names, "over")(run) or verb(self.names, "say")("done", run, got)
    self.line.pop(rung, None)
    self.broke.pop(rung, None)
    self.modules.pop(rung, None)

  def carry(self, job: str | Task, given: object) -> None:
    """The word, or a task of it, stepped as its rung with what it waited for, and stepped again while what it waits
    for is done. A run that is over, as one whose end the record keeps, steps no more, and nor does a task that is
    done. A word waits for an act, for a future of the loop of the words, or, with a bare yield, for the next turn of
    that loop."""
    task = job if isinstance(job, Task) else None
    if (task.done() if task else job not in self.frames) or (task and task.waiting is not None):
      return None
    if task and task.cancelling is not None:
      given, task.cancelling = task.cancelling, None
    peek, rung = verb(self.names, "peek"), self.rung_of(job)
    frame = task.coro if task else self.frames[job]  # ty: ignore[invalid-argument-type]
    outer = self.loop.enter()
    try:
      with self.site.set(rung), self.hearer.set(rung):
        while True:
          if not task and peek(job, ...) is not ...:
            frame.close()
            return self.ended(job, self.cancelled())  # ty: ignore[invalid-argument-type]
          try:
            before = self.before(rung)
            try:
              got = self.stepped(self.stepping, frame, rung, given)
            finally:
              self.bound(rung, before)
          except StopIteration:
            return self.over(job, None)
          except BaseException as raised:
            # A word is over where it raises, and a frame that a refusal of its step left suspended closes here.
            frame.close()
            return self.over(job, raised)
          if not isinstance(got, str):
            self.waits_on(job, got)
            return None
          # A word goes on at the done of a wants even for an act that is over, so it never holds the bus: each ear
          # hears between two of its steps, and the journal keeps each fact in its order. A word that retells says
          # nothing that an ear waits for, so it goes on at once.
          if not (first := self.first(rung)) and self.wait(job, got):
            return None
          ended = first and ((first, got) in self.cut or peek(got, ...) is ...)
          given = self.cancelled() if ended else self.given(got, peek(got))
    finally:
      self.loop.leave(outer)

  def stepping(self, frame: Coroutine[object, object, object], rung: str, given: object) -> object:
    """One step of the frame of a word, given what it waited for, up to what it waits for next, which a rung refuses
    where it waits when it can never settle."""
    got = frame.throw(given) if isinstance(given, BaseException) else frame.send(given)
    while (no := unsettled(self.names, rung, got)) is not None:
      got = frame.throw(no)
    return got

  def stepped(self, step: Callable[..., object], *args: object) -> object:
    """A step of a word, which gives what the step gives, or raises a refusal at its end when it freed the coroutine of
    a call of an async function with its body never started, since that call ran nothing and nothing awaited it. This
    interpreter warns of each such coroutine as it frees it, which the step shows no more, and the sandbox of the crate
    steps by a stepped of its own, which monty tells each such coroutine."""
    # The sandbox of the crate has neither module, and gives Running a stepped of its own.
    from types import CoroutineType  # noqa: PLC0415
    from warnings import catch_warnings, filterwarnings, warn_explicit  # noqa: PLC0415

    heard = []
    try:
      with catch_warnings(record=True) as heard:
        filterwarnings("always", "coroutine .* was never awaited", RuntimeWarning)
        return step(*args)
    finally:
      for x in heard:
        isinstance(x.source, CoroutineType) or warn_explicit(x.message, x.category, x.filename, x.lineno)
      dangling(self.names, [x.source.__name__ for x in heard if isinstance(x.source, CoroutineType)])

  def waits_on(self, job: str | Task, got: object) -> None:
    """A job that waits on a future of the loop goes on with nothing once it is done, as asyncio steps a task, and
    one that yields bare goes on at the next turn of the loop."""
    if isinstance(job, Task):
      job.waiting = got
    if got is None:
      self.loop.call_soon(self.resume, job, None, None)
      return
    setattr(got, "_asyncio_future_blocking", False)  # noqa: B010
    getattr(got, "add_done_callback")(lambda done: self.resume(job, done, None))  # noqa: B009

  def resume(self, job: str | Task, made: object, value: object) -> None:
    """A job stepped with what it waited for, which a task takes only while it still waits for it."""
    if isinstance(job, Task):
      if job.waiting != made:
        return
      job.waiting = None
    self.carry(job, value)

  def over(self, job: str | Task, raised: BaseException | None) -> None:
    """A word or a task is over: a task is done with what its coroutine gave, as in CPython, and the run whose word is
    over and that waited for its tasks is done once the last of them is."""
    if not isinstance(job, Task):
      return self.ended(job, raised)
    if isinstance(raised, asyncio.CancelledError):
      # A task cancelled before its first step never awaited its coroutine, which is closed so that nothing says so.
      getattr(job.inner, "close", lambda: None)()
      Future.cancel(job, raised.args[0] if raised.args else None)
    elif raised is not None:
      job.set_exception(raised)
    else:
      job.set_result(job.gave)
    self.tasks.remove(job)
    held = self.holding.get(job.rung)
    if held and not any(x.rung == job.rung for x in self.tasks):
      del self.holding[job.rung]
      self.close(held[0], job.rung, held[1])
    return None

  def wait(self, job: str | Task, made: str) -> bool:
    """A job that waits for an act: through a wants, as through says, else with no wants while the act is not over.
    Nothing waits when the act is over and no wants can take it."""
    if isinstance(job, Task):
      job.waiting = made
    if self.through(job, made):
      return True
    if verb(self.names, "peek")(made, ...) is ...:
      self.awaits.setdefault(made, []).append(job)  # ty: ignore[invalid-argument-type]
      return True
    if isinstance(job, Task):
      job.waiting = None
    return False

  def through(self, job: str | Task, made: str) -> bool:
    """A wants for the act that a job waits for, made as the run of its rung once that run stands, or nothing, so the
    chain knows each act that each job of the run awaits. The wants takes itself as it is made, as the Kernel takes a
    run, so no other ear answers it, and the run is its hearer, so no wants counts as an act of the word."""
    run = self.standing(job)
    if not run:
      return False
    with self.site.set(run), self.hearer.set(run):
      wants = verb(self.names, "act")("wants", "", taken, made)
    assert isinstance(wants, str)
    self.waits[wants] = job  # ty: ignore[invalid-assignment]
    return True

  def standing(self, job: str | Task) -> str:
    """The run that stands for the rung of a job, or nothing while the model of the rung writes."""
    return self.stands(self.rung_of(job))

  def stands(self, rung: str) -> str:
    """The run that stands for a rung: the run in its line, or the run whose word is over and whose tasks live, or
    nothing while the model of the rung writes."""
    return next((x for x in self.line.get(rung, []) if x not in self.parts), "") or self.holding.get(rung, ("",))[0]

  def settle(self, rung: str) -> None:
    """Each job of a rung that waits for an act with no wants, in the order that it came, waits through a wants once
    a run of the rung stands."""
    for made, ones in list(self.awaits.items()):
      for one in [x for x in ones if self.rung_of(x) == rung and self.through(x, made)]:
        ones.remove(one)
      if not ones:
        del self.awaits[made]

  def given(self, made: str, value: object) -> object:
    """What a word that awaits the act made is given of what that act came to: a Refused in the place of the Exit of a
    command whose code it does not accept, which the command keeps for peek, and else that value. The codes come from
    the ok of the command, and with none from accepts, the policy that the module of its chain binds, which is None
    until a word binds it, so the default policy rules. A command that a checkpoint carries holds no command, so the
    policy reads its code alone."""
    asked, shape = verb(self.names, "get")(made), self.names["Exit"]
    assert isinstance(shape, type)
    if not (isinstance(asked, tuple) and asked[0] == "bash" and isinstance(value, shape)):
      return value
    code, ok = getattr(value, "code"), next(iter(asked[7:]), None)  # noqa: B009
    try:
      if ok is None:
        held = verb(self.names, "module")(verb(self.names, "scope")(made))
        assert isinstance(held, dict)
        ok = (held.get("accepts") or accepted)(str((*asked[4:], "")[0]), value)
      elif ok is not True:
        ok = code in ok
    # An accepts of the word is the word's own code, so what it raises is what the word awaited, and the Kernel, which
    # serves every chain, goes on.
    except Exception as raised:
      return raised
    if ok:
      return value
    ended = f"timed out after {asked[6]}s" if code is None else f"exited {code}"
    return refusing(self.names, f"{made} {ended}")

  def begin(self, run: str) -> None:
    """A job taken, put in the line of its rung: it runs when the jobs of that rung before it are over. The job of a
    rung that is done already, or of a run that is over, as one whose end the record keeps, is done with
    CancelledError, since its word never begins. Once a run stands in the line, a job of its rung that waits for an act
    with no wants waits through a wants of that run, as settle says."""
    rung, peek = self.of(run)[2], verb(self.names, "peek")
    self.taken.discard(run)
    if peek(rung, ...) is not ... or peek(run, ...) is not ...:
      return self.ended(run, self.cancelled())
    self.line.setdefault(rung, []).append(run)
    self.settle(rung)
    return self.drives(rung)

  def drives(self, rung: str) -> None:
    """Each job at the head of the line of a rung, run, while the job at that head waits for nothing."""
    if rung in self.driving:
      return
    self.driving.add(rung)
    try:
      while (line := self.line.get(rung)) and line[0] not in self.frames:
        self.starts(line[0])
    finally:
      self.driving.discard(rung)

  def starts(self, run: str) -> None:
    """The job at the head of the line of its rung, run: the statements of the word that are new to the life run in
    the globals that the first of them ran in, since a jump or a write of a door gives the chain a new module while a
    part waits, and a job that holds no such statement is over at once. A job of a word that a part of
    it raised in is done with that raise, since a word is over where it raises. A job whose part follows another
    word than the one that ran is refused, since the Kernel runs no statement twice."""
    _, chain, rung, _, _ = self.of(run)
    held = self.ran.get(rung, "")
    part = self.broke.get(rung) or self.part(run, held)
    if isinstance(part, BaseException):
      return self.ended(run, part)
    self.ran[rung] = held + part
    if not part.strip():
      return self.ended(run, None)
    module = self.modules.setdefault(rung, self.module(rung, chain))
    # A word that awaits nothing runs whole here, so the loop of the words is its running loop here too, and a task
    # that it makes is a job of its rung.
    outer = self.loop.enter()
    try:
      with self.site.set(rung), self.hearer.set(rung):
        # The part keeps the line it stands on in the word, so a traceback of it names the line its model wrote.
        before = self.before(rung)
        try:
          ran = self.stepped(ran_in, "\n" * held.count("\n") + part, rung, module)
        finally:
          self.bound(rung, before)
    except BaseException as raised:
      return self.ended(run, raised)
    finally:
      self.loop.leave(outer)
    if not isinstance(ran, Coroutine):
      return self.ended(run, None)
    self.frames[run] = ran
    return self.carry(run, None)

  def module(self, rung: str, chain: str) -> dict[str, object]:
    """The globals that the word of a rung runs in, which module of the engine gives for that rung: the module of the
    kits of its chain for a rung of a text and for a rung that retells one, and the module of its chain for any
    other, as for a told rung, which is no act."""
    module = verb(self.names, "module")(rung if verb(self.names, "get")(rung) else chain)
    assert isinstance(module, dict)
    return module

  def before(self, rung: str) -> dict[str, object] | None:
    """What the module of the kits held before a step of the word of a rung of a text, which bound reads, and
    nothing for any other rung, whose word binds in the module of its chain itself."""
    made = verb(self.names, "get")(rung)
    if not isinstance(made, tuple):
      return None
    module = self.module(rung, str(made[3]))
    return None if module is verb(self.names, "module")(verb(self.names, "scope")(rung)) else dict(module)

  def bound(self, rung: str, before: dict[str, object] | None) -> None:
    """Each name but a name of the engine that a step of the word of a rung of a text bound in the module of the
    kits of its chain, bound in the module of its chain too, as an import of each name of a module binds them.
    So the chain calls what a kit defines, a name of the engine stays as a word of the chain binds it, which
    never reaches the module of the kits, and a name that the step left as it was, as a name of state that a
    reload keeps through globals().setdefault, stays as the chain binds it."""
    if before is None:
      return
    made = verb(self.names, "get")(rung)
    assert isinstance(made, tuple)
    chain = verb(self.names, "module")(verb(self.names, "scope")(rung))
    assert isinstance(chain, dict)
    module = self.module(rung, str(made[3]))
    chain.update({k: v for k, v in module.items() if k not in self.names and before.get(k, before) is not v})

  def part(self, run: str, held: str) -> str | BaseException:
    """What a job runs of the word of its rung, given what ran of it: what a run holds past what ran, and the part of
    a writing that follows what ran; or the refusal of a job that does not follow it."""
    kind, _, rung, whole, before = self.of(run)
    if kind != "run":
      ok = before == len(held)
      return (
        whole
        if ok
        else refusing(self.names, f"a part of {rung} follows {before} characters of it, and {len(held)} ran")
      )
    if whole.startswith(held):
      return whole[len(held) :]
    # A turn ends with no blank at its end, so the word may hold what ran less the blank lines after it.
    if held.startswith(whole) and not held[len(whole) :].strip():
      return ""
    return refusing(self.names, f"{held!r:.100} of the word of {rung} ran, and its run holds another")

  def cancelled(self) -> BaseException:
    """The CancelledError of the engine, which a run is done with when its word is dropped or never begins."""
    got = verb(self.names, "CancelledError")()
    assert isinstance(got, BaseException)
    return got

  def dropped(self, control: tuple) -> None:
    """Every run that a control is over, or whose rung it is over, dropped, with each task of its word: the frame of a
    word that is mid step is never closed."""
    covers = verb(self.names, "covers")

    def hit(rung: str) -> bool:
      # A close that a word says goes past the rung of that word, whose word runs on to its end.
      own = control[0] == "close" and control[2] == rung
      return not own and bool(covers(control, rung) or covers(control, self.stands(rung)))

    for task in [x for x in self.tasks if hit(x.rung) and not getattr(x.coro, "cr_running", False)]:
      self.cuts(task.rung, lambda one, task=task: one is task)
      self.tasks.remove(task)
      task.coro.close()
      Future.cancel(task)
    for rung in [x for x in self.holding if hit(x)]:
      self.finish(self.holding.pop(rung)[0], rung, self.cancelled())
    for one in [x for x in self.frames if hit(self.of(x)[2])]:
      if not getattr(self.frames[one], "cr_running", False):
        self.frames[one].close()
        self.ended(one, self.cancelled())


def lost(names: Names) -> Generator[tuple, object]:
  """What a Kernel says at its birth of each run that an earlier Kernel took and that is not over, whose frame it holds
  not: the end of each wants of that run that is not over and of the run, each with a refusal that says the word was
  lost, which the rung of the run hears as the done of its run."""
  get, over, transcript = verb(names, "get"), verb(names, "over"), verb(names, "transcript")
  refused = names["Refused"]
  assert isinstance(refused, type)
  why = refused("the Kernel that ran the word of the rung of this run raised, so the word was lost and runs no more")
  n = 1
  while get(on := f"chain{n}"):
    n += 1
    facts = transcript(on)
    assert isinstance(facts, list)
    for run in [x[1] for x in facts if x[0] == "run" and get(x[1]) is x and not over(x[1])]:
      wants = [x[1] for x in facts if x[0] == "wants" and get(x[1]) is x and x[2] == run and not over(x[1])]
      for one in wants:
        yield "done", one, why
      yield "done", run, why


def taken(wants: str) -> Generator[tuple, object]:
  """The ear of a wants, which takes it at once: the Kernel says it done, as that wants."""
  yield "started", wants


def kernel(names: Names) -> Ear:
  """The Kernel: it takes each run and begins its word when it hears that it took it, runs the part of each writing
  of a rung that the life holds when it hears the writing, and carries the word at the done of each wants it made.

  A Kernel holds the frame of each word that it runs, so a Kernel that starts again in the place of one that raised
  holds none of the runs that the other took. At its birth it ends each run that is not over, each wants of that run
  that is not over, and the rung of a run that awaited, with a refusal that says the word was lost, so each chain
  takes its next act. A Kernel born with its life finds no run."""
  held, heard = Running(names), {"run", "writing", "wants", "cancel", "close"}
  yield from lost(names)
  while True:
    # The done of each act that a wants waits for, heard by its kind: the act itself may be a rung, whose name each
    # act that it makes carries, and a busy ear of the outside that listens to an act defers the refusal of that act.
    match (yield heard | set(held.awaits) | ({"done"} if held.waits else set())):
      case ("run", run, *_):
        # This Kernel runs every word, retold or not, so it reads no donor off the run.
        held.took(run)
      case ("writing", str(rung), _, str(part), int(before)) if verb(names, "get")(rung):
        held.begin(held.wrote(rung, part, before))
      case ("started", run, *_) if run in held.taken:
        held.begin(run)
      case ("done", wants, _, value) if wants in held.waits:
        one = held.waits.pop(wants)
        made = held.made(wants)
        held.resume(one, made, held.given(made, value))
      case ("done", made, _, value) if made in held.awaits:
        for one in held.awaits.pop(made):
          held.resume(one, made, held.given(made, value))
      case ("cancel" | "close", *_) as control:
        held.dropped(control)
    held.answer()
    held.loop.rest()
