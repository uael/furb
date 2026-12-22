from furb.engine import (
  HEAD,
  WINDOW,
  Act,
  Filter,
  Overflow,
  Refused,
  Text,
  act,
  acting,
  ask,
  cancel,
  controlled,
  differs,
  get,
  headed,
  jump,
  module,
  offered,
  operated,
  over,
  peek,
  program,
  prompt,
  prompted,
  question,
  read,
  rung,
  scope,
  shown,
  standing,
  take,
  tell,
  told,
  transcript,
  under,
  wait,
)

compaction = """Compaction jumps this chain to a new chain that holds the work that it still needs, and each name of
this chain then names the new one, so the work goes on there, and the turns of this chain stay as its model read them.
- supersede(keep) jumps this chain to a chain that keeps what the filter keep kept, the setup with each file of it
  as it is now, and each stand and cd. compact() supersedes this chain with a filter that applies FILTERS in order
  and keeps the last load of each skill, and its first word there binds the summary that it is given and reads again
  each file whose read it kept, showing what changed. Its prompts, its threads and its module go on there. A jump
  waits until no step of a word of the chain runs; a word that still awaits goes on, and binds its later names on
  this chain, not on the new one.
- A filter drops acts. latest() keeps the last read or write of each path, quiet() drops the commands, recent(n)
  keeps the acts of the last n replies, and await chosen() asks the model of this chain which acts to keep.
  together(*filters) applies filters in order.
- choice() asks on this chain the model that wrote its last reply, which reads the chain from its cache, which acts
  the work still needs, and what the rest holds, as ids and a summary, in the message briefed(), which names each
  skill that the chain loaded. The turn of that answer stays in the chain.
- await condense() compacts this chain at once to what choice() chose, with the summary of the model, as compacted()
  does once.
- clear() jumps this chain to a chain with the setup alone, with no summary: its model reads from zero, and its
  prompts and its threads go on there.
- compacted() wraps a chain: after an answer that reads more than SHARE of the window, it asks choice(), and at the
  next reply once that came, it compacts the chain to what the model chose. It asks again only once an answer reads
  AGAIN more of the window than the first answer after that compaction. When the chain waits IDLE seconds after a
  reply that read IDLE_TOKENS or more, it compacts it at once, before the cache of the provider ends. It stops and
  pauses nothing. A stand that changes the actor measures the last answer against the window of the new actor.
- fitted() watches a chain: when its model refuses a reply because the prompt passes its window, it compacts the
  chain at once to its open prompts, so the next reply reads less and the chain goes on with no pause.
- The life word wraps each chain with compacted() and fitted(), so a chain compacts with a summary of the model
  before it passes its window, and the compaction of fitted() is the last resort.
- compacted() serves chain://, the definitions that the words of the chain bound: read("chain://", defined(name)) shows
  one, and a write of that text plays each definition that it changed. A jump of supersede() lists the first line of
  each, so the new chain knows what its module holds.
- A project changes the defaults in a skill of its own, whose word rebinds SHARE, AGAIN, IDLE, IDLE_TOKENS, FILTERS or BRIEF."""
SHARE = 0.6
AGAIN = 0.15
IDLE = 270
IDLE_TOKENS = 150_000
OVERFLOWED = """The model refused the last reply of this chain, since its prompt passed the window of the model,
so compaction kept of the chain its open prompts: read again what the work still needs."""
BRIEF = """The chain grows past its window, and it goes on with what the work still needs.
Choose what it keeps: each act that holds a decision or a ruling of the operator, a brief, a finding that the work
still needs, and the last state of each command that matters. A step keeps all that it made, and an act keeps the
step that made it. The chain keeps its module, its prompts and its steps, so keep no act for a value that the module
holds. It reads again each file whose read you keep and shows what changed since, and a write that you keep stays as
it was told, so keep the last read of each file that the work still needs, and no other.
Close this prompt with one call, close((ids, summary)): the ids to keep, as list[str], as ["read3", "bash7"], and a
summary, in a few short lines, of what the acts that you drop hold and the work still needs to know. Do no other work
in this word."""


def together(*filters: Filter) -> Filter:
  def keep(acts: list) -> list:
    for one in filters:
      acts = one(acts)
    return acts

  return keep


def latest() -> Filter:
  def keep(acts: list) -> list:
    last = {t.path: a[1] for a in acts if a[0] in ("read", "write") and isinstance(t := peek(a[1]), Text)}
    return [
      a for a in acts if a[0] not in ("read", "write") or a[1] in last.values() or not isinstance(peek(a[1]), Text)
    ]

  return keep


def quiet() -> Filter:
  return lambda acts: [a for a in acts if a[0] != "bash"]


def recent(n: int) -> Filter:
  def keep(acts: list) -> list:
    rungs = [a[2] for a in acts if a[0] == "reply"][-n:] if n > 0 else []
    return [a for a in acts if any(under(a[1], one) for one in rungs)]

  return keep


def loads(on: str = "") -> dict[str, str]:
  here = on or scope(acting())
  told_text = {
    x[1] for x in transcript(here) if x[0] == "tell" and question(("skill", x[1])) and f"{x[1]}_text" in str(x[3])
  }
  return {str(a[4]): a[1] for a in transcript(here, "skill") if a[1] in told_text}


def briefed(on: str = "") -> str:
  named = ", ".join(f"{one} {name}" for name, one in loads(on).items())
  return (
    BRIEF
    + f"\nThe chain loaded these skills, each by its last load: {named}. Keep the id of each that the work still needs."
    * bool(named)
  )


def choice(on: str = "") -> Act:
  here = on or scope(acting())
  wrote = [str(a[4]) for a in transcript(here, "reply") if isinstance(peek(a[1]), tuple) and not operated(str(a[4]))]
  return prompt("tuple", briefed(here), to=wrote[-1] if wrote else module(here)["actor"], on=here)


def retained(ids: list[str], before: set[str] | None = None, asked: str = "") -> Filter:
  def keep(acts: list) -> list:
    alone = {i for i in ids if question(("prompt", i))}
    whole = [i for i in ids if i not in alone]
    if before is not None:
      whole += [a[1] for a in acts if a[1] not in before and not under(a[1], asked)]
    held = {a[1] for a in take(*whole)(acts)} | alone
    return [a for a in acts if a[1] in held]

  return keep


async def chosen(on: str = "") -> Filter:
  got = await choice(on)
  assert isinstance(got, tuple)
  return retained([i for i in got[0] if isinstance(i, str)])


FILTERS: list[Filter] = [latest(), recent(8)]


def reground(on: str = "") -> None:
  here = on or scope(acting())
  voiced = {x[1] for x in transcript(here) if x[0] == "tell"} - opening(here)
  held: dict[str, tuple[Text, bool]] = {}
  for a in transcript(here):
    if (
      a[0] == "read"
      and a[1] in voiced
      and isinstance(t := peek(a[1]), Text)
      and "://" not in t.path
      and get(t.path.split("/")[0]) is None
    ):
      whole = t.content.removesuffix("\n")
      part = all(whole not in "".join(map(str, x[3])) for x in transcript(here) if x[:2] == ("tell", a[1]))
      held[t.path] = (t, part and "reground(" in str((get(a[2]) or ("", "", "", "", ""))[4]))
  for path, (text, again) in held.items():
    try:
      read(path, HEAD if again else differs(text.lines), on=on)
    except Refused:
      continue


def opening(on: str) -> set[str]:
  facts = transcript(on)
  opens = (n for n, x in enumerate(facts) if x[0] == "tell" and f"{x[1]}: Act[Never] = " in str(x[3]))
  again = {x[1] for x in facts if x[0] == "tell" and question(("read", x[1])) and f"{x[1]}_setup = True" in str(x[3])}
  return again | {x[1] for x in facts[: next(opens, 0)] if not prompted(x[1])}


def renew(*paths: str, on: str = "") -> None:
  for path in paths:
    try:
      tell(on, path, ask("read", on, path), setup=True)
    except Refused:
      continue


def texts(here: str, held: set[str], doctrine: str) -> tuple[dict[tuple[str, str], list[str]], dict[str, str]]:
  places: dict[tuple[str, str], list[str]] = {}
  notes: dict[str, str] = {}
  for x in transcript(here):
    match x:
      case ("tell", name, _, [str() as note, *_]) if name in held:
        head, _, value = note.partition("\n")[2].partition("\n")[0].partition(" = ")
        if question(("read", name)) and head == f"{name}_path":
          got, asked = peek(name), eval(value)  # noqa: S307
          place = got.path if isinstance(got, Text) and asked != doctrine else asked
          places.setdefault(("read", place), []).append(name)
        elif question(("skill", name)) and head == f"{name}_name":
          places.setdefault(("skill", eval(value)), []).append(name)  # noqa: S307
        if f"{name}_text" in note:
          notes[name] = note
  return places, notes


def renewed(here: str, kept: set[str]) -> tuple[set[str], list[str]]:
  fixed, doctrine = opening(here), str([*standing()[3:4], ""][0])
  held, paths, skills = kept | fixed, [], []
  places, notes = texts(here, held, doctrine)

  for (kind, place), names in ({("read", doctrine): []} | places if doctrine else places).items():
    if place != doctrine and not (fixed if kind == "read" else notes.keys()) & {*names}:
      continue
    now = ""
    if place == doctrine or kind == "skill" or leaf(place) != leaf(doctrine):
      try:
        now = shown(got, HEAD) if isinstance(got := ask(kind, here, place), Text) else ""
      except Refused:
        now = ""
    whole = [n for n in names if now and notes.get(n, "").endswith(headed(n, text=now).removeprefix(f"#{n}"))][:1]
    held -= {n for n in names if n not in whole and (n in notes or not whole)}
    if now and not whole:
      (paths if kind == "read" else skills).append(place)
  again = [f"renew({', '.join(map(repr, paths))})"] * bool(paths)
  return held, [*again, *(f"skill({one!r})" for one in skills)]


def leaf(path: str) -> str:
  return path.replace("\\", "/").rsplit("/", 1)[-1]


def supersede(keep: Filter | None = None, on: str = "", word: str = "") -> Act[str]:
  here = on or scope(acting())
  acts = [(x[0], x[1], x[2], str(x[3]), *x[4:]) for x in transcript(here) if question(x)]
  held, again = renewed(here, {x[1] for x in (keep(acts) if keep else transcript(here))})
  listed = "read('chain://', grep('^(async def|def|class) '))" * bool(definitions(here))
  drop = [*dict.fromkeys(x[1] for x in transcript(here) if x[1] not in held)]
  return jump(drop, "\n".join(one for one in (*again, word, listed) if one), here)


def compact(filters: list[Filter] | None = None, summary: str = "", on: str = "") -> Act[str]:
  name = "summary"
  while f"</s:{name}>" in summary:
    name += "_"
  quoted = f"<s:{name}>\n{summary}</s:{name}>\n" if summary else ""
  filtered, here = together(*(FILTERS if filters is None else filters)), on or scope(acting())

  def keep(acts: list) -> list:
    kept, last = filtered(acts), loads(here)
    wanted = {*last.values()} if filters is None else {last.get(str(a[4])) for a in kept if a[0] == "skill"}
    return [*kept, *[a for a in acts if a[1] in wanted and a not in kept]]

  return supersede(keep, here, f"{quoted}reground()")


def clear(on: str = "") -> Act[str]:
  return supersede(lambda _: [], on)


def defining(word: str) -> dict[str, str]:
  lines, found, at = word.split("\n"), {}, 0
  while at < len(lines):
    first, head = at, lines[at].removeprefix("async ")
    while lines[at].startswith("@") and at + 1 < len(lines):
      at += 1
      head = lines[at].removeprefix("async ")
    at += 1
    while at < len(lines) and (not lines[at] or lines[at][0] in " \t)]}"):
      at += 1
    if head.startswith(("def ", "class ")):
      name = head.split(None, 1)[1].split("(")[0].split(":")[0].split("[")[0]
      found.pop(name, None)
      found[name] = "\n".join(lines[first:at]).rstrip()
  return found


def definitions(on: str = "") -> dict[str, str]:
  here = on or scope(acting())
  carried = [
    d
    for x in transcript(here, "carried")[-1:]
    for d in (x[5] if isinstance(x[5], list) else [])
    if d not in next((one["definitions"] for one in x[9:10] if isinstance(one, dict)), [])
  ]
  ran = [w for r, w in program(here).items() if (made := get(r)) and isinstance(made[4], str)]
  found: dict[str, str] = {}
  for word in [*carried, *ran]:
    for name, text in defining(word).items():
      found.pop(name, None)
      found[name] = text
  return found


def served(news: tuple, here: str) -> tuple | None:
  match news:
    case ("read", about, _, on, "chain://") if scope(on) == here:
      return "done", about, Text("chain://", "\n\n".join(definitions(here).values()))
    case ("write", about, _, on, Text("chain://", str(content)) as text) if scope(on) == here:
      held = definitions(here)
      for name, one in defining(content).items():
        if one != held.get(name):
          rung(one, on=here)
      return "done", about, text
  return None


class Compacting:
  def __init__(self, id: str) -> None:
    self.id, self.pending, self.timer, self.last, self.jumping = id, "", "", "", ""
    self.seen: set = set()
    self.refused, self.waited, self.big, self.floor, self.read = False, False, False, 0.0, 0
    self.stood = str(standing()[2])
    self.chose: tuple | None = None

  def here(self) -> str:
    return scope(self.id)

  def consult(self) -> str:
    here = self.here()
    self.seen = {fact[1] for fact in transcript(here) if question(fact)}
    return str(choice(on=here))

  def picking(self, got: object, asked: str) -> tuple:
    match got:
      case ([*listed], str() as summary):
        ids = [i for i in listed if isinstance(i, str) and scope(i)]
        return [retained(ids, set(self.seen), asked), latest()], summary
    return None, ""

  def due(self) -> bool:
    here, made = self.here(), get(self.last)
    match peek(self.last):
      # A reply on the chain that a jump left says nothing of the size of this one.
      case (_, _, (int() as tokens, *_), _) if (
        tokens >= IDLE_TOKENS and not self.refused and made is not None and made[3] == here
      ):
        # A word that awaits an act runs no step, and a jump lets it go on, so it keeps no chain from its compaction.
        waits = {str(x[2]) for x in transcript(here, "wants") if not over(x[1])}
        acts = [x[1] for kind in ("reply", "run", "jump") for x in transcript(here, kind)[-20:]]
        return all(over(one) or one in waits for one in acts)
    return False

  def arm(self, reply: str) -> None:
    old, here = self.timer, self.here()
    self.last, self.timer = reply, str(wait(IDLE, here, on=here)) if reply else ""
    if old and not over(old):
      cancel(old)

  def shrink(self) -> None:
    if self.chose is None:
      return
    filters, summary = self.chose
    self.jumping = str(compact(filters, summary.strip(), self.here()))
    self.arm("")
    self.pending, self.chose, self.waited, self.big = "", None, False, False

  def window(self, who: str = "") -> int:
    roster = standing()[0]
    return offered(roster, who or module(self.here()).get("actor", "")) or WINDOW  # ty: ignore[invalid-argument-type]

  def judge(self, window: int) -> None:
    if not self.jumping and self.read > max(SHARE * window, self.floor):
      self.pending = self.consult()

  def measured(self, about: str) -> None:
    match peek(about):
      case (_, _, (int() as tokens, *_), _):
        window = self.window()
        if self.jumping and isinstance(peek(self.jumping), str):
          self.jumping, self.floor = "", tokens + AGAIN * window
        self.read = tokens
        self.judge(window)

  def stood_on(self) -> None:
    if (who := str(standing()[2])) != self.stood:
      self.stood, self.floor = who, 0.0
      self.judge(self.window(who))

  def sized(self, news: tuple) -> None:
    match news:
      case ("done", about, _, (_, _, (int() as size, *_), _)) if (
        question(("reply", about)) and scope(about) == self.here()
      ):
        self.big = size >= IDLE_TOKENS
        if self.big and self.last != about and not self.refused:
          self.arm(about)

  def heard(self, news: tuple) -> tuple | None:
    here = self.here()
    mine = question(("reply", news[1])) and scope(news[1]) == here
    match news:
      case ("done", about, _, Refused() as why) if about in (self.pending, self.jumping):
        if about == self.pending:
          self.pending, self.refused = "", True
        else:
          self.jumping = ""
        return told(self.id, "kept the chain as it is", why=why)
      case ("done", about, _, value) if about == self.pending:
        self.chose = self.picking(value, about)
        if self.waited:
          self.shrink()
      case ("done", about, *_) if about == self.timer and self.chose and self.due():
        self.shrink()
      case ("done", about, *_) if about == self.timer and self.due():
        self.waited, self.pending = True, self.pending or self.consult()
      case ("done", about, _, list()) if question(("stand", about)) and not (
        self.pending or self.chose or self.refused
      ):
        self.stood_on()
      case ("done", about, *_) if mine and not (self.pending or self.chose or self.refused):
        self.measured(about)
      case ("reply", *_) if mine and self.chose:
        self.shrink()
      case ("reply", about, *_) if mine and self.big and not self.refused:
        self.arm(about)
    return None


def compacted(on: str = "") -> Act:
  def ear(id):
    yield "started", id
    state = Compacting(id)
    while True:
      news = yield {id, state.here(), "stand"} | {x for x in (state.pending, state.timer, state.jumping) if x}
      state.sized(news)
      if said := served(news, state.here()) or state.heard(news):
        yield said

  return act("compacted", on, controlled(ear))


def unfinished(held: set) -> Filter:
  return lambda acts: [a for a in acts if (a[0] == "prompt" and not over(a[1])) or a[1] in held]


def fitted(on: str = "") -> Act:
  def ear(id):
    yield "started", id
    row = False
    while True:
      match (yield {id, (here := scope(id))}):
        case ("done", about, _, Refused() as why) if question(("reply", about)) and scope(about) == here:
          if isinstance(why, Overflow) and not row:
            compact([unfinished(set(loads(here).values()))], OVERFLOWED, here)
          row = isinstance(why, Overflow)
        case ("done", about, _, tuple()) if question(("reply", about)) and scope(about) == here:
          row = False

  return act("fitted", on, controlled(ear))


async def condense(on: str = "") -> Act[str]:
  here = on or scope(acting())
  before = {fact[1] for fact in transcript(here) if question(fact)}
  asked = choice(here)
  match await asked:
    case ([*listed], str() as summary):
      ids = [i for i in listed if isinstance(i, str) and scope(i)]
      return compact([retained(ids, before, asked), latest()], summary.strip(), here)
  return compact(on=here)
