import asyncio  # noqa: F401
import json  # noqa: F401
import re
from asyncio import CancelledError, get_running_loop
from collections import Counter
from contextvars import ContextVar
from dataclasses import dataclass
from string.templatelib import Template
from typing import Any, Callable, Generator, Literal, Never  # noqa: UP035

WINDOW = 200000
OPERATOR = "operator"
TIMEOUT = 120.0
LARGEST = 524288
ROOT = "chain1"
site = ContextVar("site", default=OPERATOR)
hearer = ContextVar("hearer", default="")
actor = ""
accepts = None
type Show = tuple | str | list | Callable[[list[str]], list[int]]
type Filter = Callable[[list[tuple]], list[tuple]]


def ask(kind, on, *words):
  if isinstance(got := peek(a := act(kind, on, None, *words), Refused(a + " not done")), Refused):
    raise got
  return got


def span(lo: int, hi: int) -> Show:
  return lo, hi


def grep(pattern: str) -> Show:
  return pattern


def differs(old: list[str]) -> Show:
  return old


def picked(show: Show, lines: list[str]) -> list[int]:
  match show:
    case int() as lo, int() as hi:
      return list(range(1, len(lines) + 1)[lo - (lo > 0) : hi if hi >= 0 else hi + 1 or None])
    case str():
      return [i for i, line in enumerate(lines, 1) if re.search(show, line)]
    case list():
      return [i for i, line in enumerate(lines, 1) if show[i - 1 : i] != [line]]
  return show(lines)  # ty: ignore[not-callable]


HEAD, TAIL, HIDDEN = span(1, 2000), span(-250, -1), span(0, 0)


def take(*ids: str, inside=True) -> Filter:
  return lambda facts: [a for a in facts if any(under(a[1], one) for one in ids) == inside]


def read(path: str, show: Show = HEAD, on="") -> Text:
  got = ask("read", on, path)
  if acting() and isinstance(got, Text) and (size := len(shown(got, show).encode())) > LARGEST:
    raise Refused(f"{path} shows {size} bytes, over {LARGEST}")
  show == HIDDEN or tell(on, path, got, show)
  return got


def write(text: Text, on="") -> Text:
  got = ask("write", on, Text(text.path, text.content))
  tell(on, text.path, got, differs(text.lines))
  return got


def turns(on="") -> list[tuple]:
  past, user, sent = [], [], []
  for it in transcript(on):
    match it:
      case ("reply", *_):
        sent += user
        user = []
      case ("done", about, _, [*_] as turn) if question(("reply", about)):
        past += [("user", "\n\n".join(sent), None, None), turn]
        sent = []
      case ("tell", *_, notes):
        user.append("\n".join(notes))
  return [*past, ("user", "\n\n".join(sent + user), None, None)]


def module(on="") -> dict:
  m, a = (transcript(on, "module") or [[{}] * 4])[-1][3], get(on)
  if a and a[0] == "rung" and isinstance((get(a[5]) or a)[4], Text):
    return m.setdefault("__kits__", {**globals()})
  return m


def program(on="") -> dict[str, str]:
  words = {}
  for x in transcript(on):
    match x:
      case ("module", *_):
        words = {}
      case ("run", *_, which, word, donor):
        words[donor or which] = word
  return words


def standing():
  return answer("stand", scope(ROOT), [])


def operated(where):
  return where.split("/")[0] == OPERATOR


def stand(on=""):
  isinstance(got := peek(a := act("stand", on, None)), list) and tell(on, roster=got[0], actor=got[2])
  return a


def clock(on="") -> float:
  return ask("clock", on)


def chance(on="") -> float:
  return ask("chance", on)


def cd(path: str, on=""):
  path = ask("cd", on, path)
  tell(on, path)
  return path


def cwd(on="") -> str:
  return answer("cd", scope(on), "")


def pause(id: str, why=None):
  if question(("rung", who := acting())) and covers(("pause", id), who):
    raise Refused(f"{who} cannot pause itself through {id}")
  control("pause", "paused", id, why)


def wake(id: str):
  control("wake", "woke", id)


def cancel(id: str, why=None):
  for x in listening():
    if question(("rung", acting())) and prompted(x) and operated(get(x)[2]) and covers(("cancel", id), x):
      raise Refused(x + " waits for your answer")
  control("cancel", "cancelled", id, why)


def jump(drop=(), word="", on="") -> Act[str]:
  return act("jump", on, None, [*drop], word)


def close(value: object, id=""):
  match get(who := acting()):
    case ("rung", _, by, _, _, back, *_):
      if back:
        raise CancelledError()
      id = id or by * prompted(by)
  match get(id := id or who):
    case ("prompt", _, _, on, shape, *_) if not isinstance(value, BaseException):
      try:
        s = eval(shape, module(on)) or object
        assert any(
          value in [a for a in x.__args__ if type(a) is type(value)]  # ty: ignore[missing-union-attribute]
          if (origin := getattr(x, "__origin__", x)) is Literal
          else isinstance(value, origin)
          for x in (s.__args__ if isinstance(s, type(int | str)) else [s])
        )
      except Exception:
        raise Refused(repr(value) + " not " + shape) from None
  for shut in transcript(id, "close"):
    if shut[1] == id and question(("rung", who)):
      raise Refused(f"{id} closed with {shut[3]!r}")
  left = [
    x
    for x in listening()
    if prompted(id)
    and x != id
    and covers(("cancel", id), x)
    and get(x)[0] in ("bash", "prompt")
    and scope(x) == scope(id)
    and not (over(x) or any(covers(c, x) for c in transcript(x, "cancel") + transcript(x, "close")))
  ]
  if left and question(("rung", who)):
    raise Refused(f"{id} runs {left}: answer, await or cancel each")
  [cancel(x) for x in left]
  control("close", "closed", id, value)
  if who == id:
    raise CancelledError()


def debug(template: Template):
  text = "".join(
    x if isinstance(x, str) else format(("%" + x.conversion) % (x.value,) if x.conversion else x.value, x.format_spec)
    for x in template
  )
  (who := acting()) and tells(who) and text and say(*told(who, "debugged", debug=text))


def wait(seconds: float = 0, *acts: str, on="") -> Act[str | None]:
  if not acts:
    raise Refused("no act: await the act, or wait(seconds, act)")

  def ear(id):
    while not (got := list(filter(over, acts))):
      yield {id, *acts}
    yield "done", id, got[0]

  return act("wait", on, controlled(ear), seconds, *acts)


def rung(word="", retells="", to="", on="") -> Act:
  text, word = word, getattr(word, "content", word)
  if not isinstance(word, str):
    raise Refused(f"no word: {word!r:.80}")

  def ear(id):
    yield "started", id
    mine = {retells, scope(id)}
    if word:
      while (c := crafted(id)) and c[0] not in lineage(id):
        while (yield {c[0]})[:2] != ("done", c[0]):
          pass
      if to:
        act("reply", "", lambda r: (yield "done", r, ("assistant", word, None, None)), to)
      elif tells(id) and (text is word or not question(("rung", get(id)[2]))):
        path = getattr(text, "path", "")
        yield "tell", id, [f"rung(read({path!r}, HIDDEN))" if "://" in path else word]
      while not over(retells) and get(retells) if retells else paused(get(id)[2]):
        yield mine
      yield "ready", id, word
    while True:
      match (yield mine):
        case ("done", about, _, [_, said, *_]) if question(("reply", about)) and get(about)[2] == id and not word:
          yield "ready", id, said
        case ("done", about, _, value) if (
          question(("run", about)) or (question(("reply", about)) and not word)
        ) and id in get(about)[2:5:2]:
          if isinstance(value, CancelledError):
            if retells:
              value = None
            elif tells(id):
              yield told(id, "cancelled")
          elif isinstance(value, BaseException) and tells(id):
            yield told(id, "raised", raised=value)
          yield "done", id, value

  return act("rung", on, controlled(ear), text, retells, to if word or to else module(on).get("actor", ""))


def prompt[T](shape: type[T] | object, message="", to="", on="") -> Act[T]:
  named = (
    shape if isinstance(shape, str) else re.sub(r"""<class '|'>|('[^']*'|"[^"]*")|[\w.:/]*\.""", r"\1", repr(shape))
  )
  thread = on * prompted(on)
  if thread and not get(thread):
    raise Refused("no thread " + thread)
  to = to or (thread and "".join(get(thread)[6:]))
  asks = (to or module(on).get("actor")) != OPERATOR
  named += " | str" * ((named[:8] == "Literal[") > asks + (named[-6:] == " | str"))
  says = asks and thread and named == "None" and not over(thread)

  def ear(id):
    if asks:
      yield "started", id
      while c := crafted(id):
        while (yield {c[0]})[:2] != ("done", c[0]):
          pass
    yield opened(id, named, message=message, thread=thread)
    ready = asks
    while not says:
      if ready and not paused(id):
        rung(to=to)
        ready = False
      yield {id}
    yield "done", id, None

  return act("prompt", on, controlled(ear), named, message, to)


def chain(label="", source="", filter: Filter | list[str] | None = None, on="") -> Act[Never]:
  if scope(source) != source or over(source):
    raise Refused("no chain " + source)
  kept = (
    filter
    if filter is None or isinstance(filter, list)
    else [one[1] for one in filter([x for x in transcript(source or ROOT) if question(x)])]
  )

  held, due, barren, wrote, awaited, did, asked = {}, {}, {}, {}, {}, {}, {}

  def ear(id):
    parent, *selection = get(id)[5:]
    t = transcript(parent or ROOT)
    h = [x[3:] == (["chain()"],) or x[0] for x in t] + [True, "setup"]
    hi = h.index("setup", lo := h.index(True))
    hi *= hi < len(t)
    copied = "stand" in h[lo:hi]
    hi *= get(id)[2] != parent
    running, waiting, last, bound, seen = set(), {}, standing(), 0, {}
    step = reply = note = to = ""
    leaps, dropped, plan, rests = [], [], [], []
    stood = module(parent or get(id)[3]).get("actor", last and last[2])

    def own(x):
      return get(x[2]) and all(get(x[2])[4::2])

    def stands(prior, given):
      went = given[1] * (prior[1:2] != given[1:2]) * all(map(own, transcript(id, "cd")))
      taught = [*given[3:4], ""][0] if prior[3:4] and prior[3:4] != given[3:4] else ""
      return "stand()" + (went and f"\ncd({went!r})") + (taught and f"\nread({taught!r})")

    def setup(given):
      e = given[4:] and given[4]
      files = [
        [
          "\n".join([f"rung(read({x[1]!r}, HIDDEN))", *(f"read({y!r})" for y in x[4:])])
          for x in e
          if x[1] and x[3] == k
        ]
        for k in (0, 1)
      ]
      lives = [[x[2] for x in e if x[2] and x[3] == k] for k in (0, 1)]
      return [
        ['debug(t"{standing()[4]=}")'] * bool(given[4:]) + [f"read({given[3]!r})", *files[0], stands([], given)],
        lives[0],
        *[("setup", id), files[1] + lives[1]] * (id == ROOT),
        None,
      ]

    def staged():
      while plan and not crafted(id):
        if isinstance(it := plan.pop(0), list):
          for code in it:
            rung(code, to=stood)
        else:
          yield it or opened(
            id,
            "Never",
            label=label,
            source=parent,
            actor=stood * (not parent),
            actor_via=(not parent) * (get(id)[3] or "stand"),
          )

    def thread(of):
      return next((g for g in lineage(of) if prompted(g)), "")

    def heed(of, then=0):
      if of in barren:
        due[of], barren[of] = then, 0
        wrote.pop(of, 0)
        over(q := asked.pop(of, "")) or (q and cancel(q))

    def heard(x):
      return x[0] == "tell" and (x[2] != x[1] or (x[3][0].startswith("#" + x[1]) and x[3] != [*(get(x[1]) or ())[4:5]]))

    def bind(whose):
      nonlocal bound
      since = transcript(id, "", bound)
      bound += (k := since.index(a) + 1)
      w = "\n\n".join("\n".join(x[3]) for x in since[:k] if heard(x))
      return w and act("run", id, None, n := whose + "_told", unquoted(ladder.setdefault(n, w)), "")

    def replay(of="", words=""):
      fresh = not of
      for whose, said in list(ladder.items()):
        if under(whose, of):
          if (words + "\n").startswith(said + "\n"):
            words = words[len(said) + 1 :]
          else:
            fresh = True
            del ladder[whose]
            cancel(whose)
      if fresh:
        src = id if of else parent * (get(id)[2] == parent)
        kits = src and module(src).get("__kits__")
        yield "module", id, {**globals(), "__name__": id, "actor": stood, **({"__kits__": kits} if kits else {})}
        for whose, said in ladder.items():
          said and rung(said, whose)
      if words:
        with site.set(of):
          rung(words)

    if parent or copied:
      ids = selection[0] if selection else [x[1] for x in t]
      kin = {*lineage(parent), id, ROOT, *(n for one in ids for n in lineage(one))}
      bound = len(
        (
          yield (
            "prefix",
            id,
            [
              it
              for n, it in enumerate(t)
              if (lo <= n <= hi and (ROOT in lineage(it[1]) or not get(it[1])))
              or (parent and (b[2] if (b := get(it[1])) and b[0] == "reply" else it[1]) in kin)
            ],
          )
        )[3]
      )
    ladder = {x: w for x, w in program(parent or id).items() if over(x) or not get(x)}
    ran = len(transcript(id, "ready"))
    yield "started", id

    if last:
      was = answer("stand", id, [])
      plan = (
        [[stands(was, last)]] * (copied and was != last) + [None] if parent or copied or not last[3:] else setup(last)
      )
    yield from staged()
    yield from replay()
    for word in (last[3:] and (parent or copied) and get(id)[2] != parent and setup(last)[1]) or ():
      any((get(g) or ())[4:5] == (word,) for x in listening() for g in lineage(x)) and rung(word)
    while (a := (yield {id, "stand", "reply"})) and id not in jumped:
      kind, name, by = a[:3]
      r = get(name) or a
      ran += kind == "ready" and scope(name) == id
      verb, _, maker = r[:3]
      if a in transcript(id, "", -1) and not question(a) and verb != "run":
        running.clear()
      try:
        match a:
          case ("done", *_) if verb == "stand" and (now := standing()) != last:
            word = last and now[3:] and not plan and stands(last, now)
            made = not last and plan is not None and (setup(now) if now[3:] else [None])
            if now[2:3] != last[2:3]:
              stood = module()["actor"] = now[2]
            last = now
            if word:
              rung(word, to=stood)
            elif made:
              last[3:] and (yield "tell", id, ["chain()"])
              plan = made
              yield from staged()
          case ("done", _, _, str()) if (
            verb == "cd"
            and scope(r[3]) == id
            and (m := get(r[2]))
            and m[2] == id
            and all(m[4::2])
            and (moved := [x for x in transcript(id, "cd") if x is not r][-1:])
            and not own(moved[0])
            and peek(moved[0][1]) != a[3]
          ):
            plan = [[f"cd({peek(moved[0][1])!r})"], *(plan or [])]
          case ("done", _, by, Refused() as why) if (
            verb == "reply"
            and r[3] != id
            and (paused(r[3]) or not by)
            and scope(caller := (get(p := get(maker)[2]) or a)[2]) == id
          ):
            yield "tell", caller, [headed(p, "paused", why=why)]
            heed(thread(caller), True)
          case ("prompt", _, by, p, "None", *_) if thread(by) != p:
            heed(p)
          case ("pause", about, by, _) if scope(by) != id == scope(about):
            heed(thread(maker))
          case ("close" | "cancel", about, by, *_) if maker in running or thread(by) == held.get(about):
            held.pop(about, 0)
          case ("done", about, _, str()) if asked.get(r[3]) == about:
            heed(r[3])
          case ("done", about, _, value) if (
            about in held
            and scope(maker) == id
            and not prompted(maker)
            and not any(about in (c, *get(c)[5:]) and held[about] == awaited[c] for c in awaited)
          ):
            if maker in running or (maker in waiting and not isinstance(value, Exception)):
              value is None or did[maker].add("tell")
            else:
              scope(about) != id and (yield "tell", maker, [headed(about, "done", value=value)])
              heed(held[about], True)
        kind == "wake" and [heed(x) for x in barren if covers(a, x)]
        if by in did:
          did[by].add(kind)
        if kind in ("prompt", "rung") or (kind == "started" and not get(by) and verb != "reply"):
          held[name] = thread(maker)
        elif kind == "done":
          held.pop(name, 0)
          awaited.pop(name, None)
        if scope(name) != id:
          continue
        if kind in ("ready", "done"):
          waiting.pop(name, None)
        if kind == "rung":
          did[name] = set()
        if kind == "done" and name in did and maker in barren and not isinstance(a[3], CancelledError):
          waited, word = "wants" in (acted := did[name]), ladder.get(name)
          written = wrote.setdefault(maker, [])
          barren[maker] = (barren[maker] + 1) * (
            "ready" not in acted
            or (
              not waited
              and (
                word in written
                or (
                  acted <= {"started", "ready", "done", "reply", "tell", "ran", "wait"} and seen.get(maker) == module()
                )
              )
            )
          )
          written.append(word)
          if "ready" not in acted and get(maker)[6]:
            close(a[3], maker)
          elif not barren[maker] // 3:
            due[maker] = not isinstance(a[3], Exception)
          elif barren[maker] == 3:  # noqa: PLR2004
            asked[maker] = prompt(str, "three steps changed nothing", to=OPERATOR, on=maker)
        match a:
          case ("jump", leap, _, _, list(out), str()):
            leaps.append(leap)
            dropped += out
            yield "started", leap
          case ("carried", *_, rests):
            plan = None
          case ("read", about, by, _, path) if prompted(path) and scope(path) == id:
            yield "done", about, Text(path, "\n".join(w for x, w in ladder.items() if x != by and under(x, path)))
          case ("write", about, by, _, Text(path, str(content)) as text) if prompted(path) and scope(path) == id:
            under(by, path) and ladder.pop(by, None)
            yield from replay(path, content.rstrip("\n"))
            yield "done", about, text
          case ("done", *_) if plan and verb == "rung":
            yield from staged()
          case ("rung", rid, by, _, "", *_) if by in rests and by not in barren:
            barren[by] = 3
            asked[by] = next(
              (x[1] for x in transcript(id, "prompt") if x[3] == by and x[6] == OPERATOR and not over(x[1])), ""
            )
            cancel(rid)
          case ("rung", rid, by, _, "", *_):
            waiting[rid] = ""
            prompted(by) and not over(by) and barren.setdefault(by, 0)
          case ("tell", *_) if a is note:
            note = bind(step)
          case ("prefix", _, by, _) if by != id:
            bound = len(transcript(id)) - next(
              (n for n, x in enumerate(reversed(a[3])) if x[0] == "reply" or (x[0] == "tell" and not heard(x))), 0
            )
            ran += sum(x[0] == "ready" for x in a[3])
          case ("done", about, *_) if about == note and not over(step):
            if (p := get(step)[2]) in barren:
              due.pop(p, None)
              seen[p] = {**module()}
            with site.set(step):
              waiting[step] = reply = act("reply", id, controlled(idle), to)
          case ("ready", rid, _, word):
            rid == step or bind(rid)
            act("run", id, None, rid, unquoted(word), donor := r[5])
            ladder[donor or rid] = word
            running.add(rid)
          case ("done", _, "", Refused() as why) if verb == "reply":
            pause(id, why)
          case ("done", _, _, Exception()) if (
            verb == "rung" and prompted(maker) and over(maker) and maker not in barren
          ):
            prompt(None, on=maker)
          case ("done", about, *_) if about in barren:
            for fold in (due, barren, wrote, seen, asked):
              fold.pop(about, None)
            thread(maker) != r[3] and heed(r[3])
        if verb == "wants" and (rid := get(maker)[4]) in did:
          running.discard(rid) if kind == "started" else running.add(rid)
          if kind == "wants" and not over(r[4]):
            awaited[r[4]] = thread(rid)
            get(r[4])[0] == "wait" or did[rid].add("wants")
        elif kind == "done":
          running.discard(name)
          did.pop(name, None)
        if running:
          continue
        if leaps and not any(waiting.values()) and ran == len(transcript(id, "ready")):
          j = act(
            "chain",
            id,
            ear,
            label,
            id,
            [*dict.fromkeys(x[1] for x in transcript(id) if x[1] not in dropped or x[0] in ("stand", "cd"))],
          )
          if j not in listening():
            for leap in leaps:
              yield "done", leap, peek(j) or Refused(j)
            leaps, dropped = [], []
            continue
          jumped[id] = j
          for leap in leaps:
            with site.set(leap):
              get(leap)[5] and rung(get(leap)[5])
            yield "done", leap, j
          for rid in waiting:
            cancel(rid)
            heed(get(rid)[2])
          return
        if (step not in waiting or paused(step)) and (
          got := next((x for x in waiting if not (paused(x) or over(x) or waiting[x])), "")
        ):
          maker, to = get(step := got)[2::4]
          note = yield told(step, "advance on " + maker, share=filled(reply) or None, waits=[*awaited] or None)
        for lone in [
          x for x in due if not (over(x) or paused(x) or x in {get(y)[2] for y in (did if due[x] else waiting)})
        ]:
          del due[lone]
          with site.set(lone):
            waiting[rung(to=get(lone)[6])] = ""
      except Exception as fault:
        for lost in name, step * (waiting.get(step) == ""):
          scope(lost) == id != lost and not over(lost) and (yield "done", lost, Refused(f"{id} raised {fault!r}"))

  return act("chain", on, ear, label, source, *[kept] * (kept is not None))


def bash(
  command: str, stdin: str | None = "", timeout=TIMEOUT, ok=None, show: Show = TAIL, show_err: Show | None = None, on=""
) -> Act[Exit]:
  if any(map(callable, (ok, show, show_err))):
    raise Refused("no callable")

  def ear(id):
    yield opened(id, "Exit", command="" if show == HIDDEN else command)
    while True:
      match (yield {id, "merged"}):
        case ("merged", qid, *_, about) if about == id:
          yield "done", qid, show_err is None
        case ("done", about, _, got) if about == id:
          match got:
            case Exit(code, out, err) if show != HIDDEN:
              yield told(
                id,
                f"timed out after {timeout}s" if code is None else f"exited {code}",
                stdout=shown(out, show or TAIL),
                stderr=show_err and shown(err, show_err),
              )
          return

  return act(
    "bash",
    on,
    controlled(ear, True),
    command,
    stdin,
    timeout,
    ok,
    *(show, show_err) * ((show, show_err) != (TAIL, None)),
  )


@dataclass
class Text:
  path: str
  content: str = ""
  before = None

  @property
  def lines(self) -> list[str]:
    return self.content.splitlines()

  def edit(self, lo: int, hi: int, text: str) -> Text:
    now = (self.content + "\n").splitlines(True)[: len(self.lines)]
    if not 1 <= lo <= hi + 1 <= len(now) + 1:
      raise Refused(f"{self.path} no lines {lo}:{hi}")
    now[lo - 1 : hi] = [text and text.removesuffix("\n") + "\n"]
    return self.replace(self.content, "".join(now))

  def replace(self, old: str, new: str, count=-1) -> Text:
    if old not in self.content:
      raise Refused(self.path + " no " + repr(min(old.splitlines(), key=lambda line: self.content.count(line))))  # noqa: PLW0108
    (made := Text(self.path, self.content.replace(old, new, count))).before = self
    return made

  def undo(self, n=1) -> Text:
    for _ in range(n):
      self = self.before or self  # noqa: PLW0642
    return self

  def append(self, text: str) -> Text:
    return self.insert(len(self.lines) + 1, text)

  def insert(self, line: int, text: str) -> Text:
    return self.edit(line, line - 1, text)

  def delete(self, lo: int, hi: int) -> Text:
    return self.edit(lo, hi, "")


@dataclass
class Exit:
  code: int | None
  stdout: Text
  stderr: Text


class Act[T = object](str):
  def __await__(self) -> Generator[object, Any, T]:
    return (yield self)


class Refused(Exception): ...


class Overflow(Refused): ...


class Drift(BaseException): ...


def lineage(name):
  yield name
  while a := get(name):
    yield (name := a[2])


def under(name, of):
  return "" != of in lineage(name)


def acting():
  return site.get() * bool(get(site.get()))


def prompted(name):
  return question(("prompt", name))


def question(a):
  return a[1].removeprefix(a[0]).isdecimal()


def scope(name):
  while (a := get(name)) and a[0] != "chain":
    name = a[3]
  while name in jumped:
    name = jumped[name]
  return name if a else ""


def tell(on, path="", got=None, show=HEAD, **words):
  (who := acting()) and tells(who) and say(
    *told(
      transcript(on, who)[-1][1],
      path=path,
      **words,
      **{
        "numbers": at if (at := picked(show, got.lines)) and at[-1] - at[0] >= len(at) else None,
        "text": shown(got, show),
      }
      if isinstance(got, Text)
      else {"value": got},
    )
  )


def answer(kind, on, empty):
  return next((got for x in reversed(transcript(on, kind)) if isinstance(got := peek(x[1]), type(empty))), empty)


def filled(about):
  match peek(about):
    case (_, _, (tokens, *_), _):
      return round(tokens / (offered(standing()[0], get(about)[4]) or WINDOW), 2)


def over(id):
  return peek(id, ...) is not ...


def tells(id):
  retold = question(("rung", word := hearer.get())) and get(word)[5]
  return not retold and (get(id)[2] != scope(id) or all(get(id)[4::2]))


def crafted(id):
  return [x[1] for x in transcript(id, "rung") if all(x[4::2]) and not over(x[1])]


def told(id, what="", *notes, **words):
  return "tell", id, [headed(id, what, **words), *notes]


def control(kind, name, id, *words):  # noqa: RET503
  if not get(id):
    raise Refused("no act " + repr(id))
  if not (who := acting()) or tells(who):
    over(id) or scope(who) == scope(id) or (kind == "wake" and not paused(id)) or say(
      *told(id, name + " by " + site.get(), value=(*words, None)[0])
    )
    return say(kind, id, *words)


def headed(id, what="", **words):
  text = f"#{id} {what}".rstrip()
  for word, value in words.items():
    name, most = id + "_" + word, LARGEST // (2 if word in ("text", "message") else 16)
    if len(said := value if isinstance(value, str) else repr(value)) > 2 * most:
      value = said[:most] + f"\n... ({len(said)} chars)\n" + said[-most:]  # noqa: PLW2901
    if isinstance(value, str) and "\n" in value:
      while "</s:" + name + ">\n" in value + "\n":
        name += "_"
      text += f"\n<s:{name}>\n{value}</s:{name}>"
    elif value not in (None, ""):
      text += f"\n{name} = " + re.sub(r"^[\w.]+\.(?=[A-Z]\w*\()", "", repr(value))
  return text


def opened(id, of, **words):
  return told(id, "", id + ": Act[" + of + "] = Act(" + repr(id) + ")", **words)


def shown(text, show):
  lines = text.lines
  return "\n".join(lines[i - 1] for i in picked(show, lines))


def unquoted(word):
  made, at, odd = [], 0, set()
  for o in re.finditer(r"(?m)^<s:(\w+)>\n?", word):
    if o.start() >= at and o[1] not in odd:
      if m := re.compile("(?m)</s:" + o[1] + ">$").search(word, o.end()):
        made += [
          word[at : o.start()],
          o[1] + " = " + repr(word[o.end() : m.start()]) + "\n" * word.count("\n", o.start(), m.end()),
        ]
        at = m.end()
      else:
        odd.add(o[1])
  return "".join(made) + word[at:]


def offered(roster, to):
  return next((x[2] for x in roster if to in (x[0], *[x[0] + "/" + e for e in x[1]])), None)


def covers(a, id):
  kind, of, *_ = a

  def on(name):
    while name != of and prompted(name):
      name = get(name)[3]
    return name == of

  if kind == "close":
    if question(("reply", id)):
      id = get(id)[2]
    return on(id) or (question(("rung", id)) and on(get(id)[2]))
  return any(map(on, lineage(id))) or (question(("chain", of)) and scope(id) == scope(of))


def paused(id):
  return next((x[0] == "pause" for x in reversed(transcript(id, "pause")) if covers(x, id)), False)


def idle(id):
  while True:
    yield {id}


def controlled(ear, lasting=False):
  def lived(id):
    g, later, halt = ear(id), [], paused(id)
    lasting and lasts.add(id)
    w = lives(g, None)
    while w is not False and (lasting or not over(id)):
      a = later.pop(0) if later and not halt else (yield w)
      match a:
        case ("pause" | "wake", *_) if covers(a, id) and (halt := a[0] == "pause"):
          pass
        case ("cancel" | "close", about, by, *_) if covers(a, id) and not (
          over(id)
          or (halt and under(by, id))
          or (a[0] == "close" != about != id and question(("rung", by)) and under(id, by))
        ):
          yield (
            "done",
            id,
            CancelledError(*filter(None, a[3:])) if a[0] == "cancel" else a[3] if a[1] == id else CancelledError(),
          )
        case _ if halt and get(a[1]) is not a:
          later.append(a)
        case _:
          w = lives(g, a)

  return lived


def boot(record=(), **outside):
  global say, act, drive, get, peek, transcript, listening, lives, feed, flying, jumped, lasts
  get_running_loop()
  made, known, done, held, log, alive, busy, heed, taken, top, upto, jumped = (
    {},
    {},
    {},
    {},
    [],
    {},
    set(),
    {},
    set(),
    Counter(),
    {},
    {},
  )
  due, again, owned, owing, lasts, pending, broke, n, tip, queued = [], {}, set(), set(), set(), {}, [], 0, -1, 0
  onward = False

  def lives(g, a):
    if a and a[2] and again.get(id(a)) is a and site.get() in outside:
      a = (*a[:2], "journal", *a[3:])
    try:
      while isinstance(a := g.send(a), tuple):
        a = say(*a)
    except StopIteration:
      return False
    return a

  def feed(entries):
    due[:0] = [*entries][::-1]
    dispatch()

  def drift(ours=None):
    e = due[-1][0]
    for x, *_ in due:
      question(x) and counted(x)
    broke.append(Drift(f"{e[1]} drifts: the life made {ours!s:.300}, the record holds {e!r:.300}"))
    due.clear()
    return broke[0]

  def play(resting=False, making=None):
    nonlocal tip, onward
    went = False
    while due and ready(*due[-1], resting=resting):
      kind, name, by, *words = e = due[-1][0]
      on = words[0] if words else None
      if question(e) and (
        making == (kind, *e[2:])
        or by in busy
        or (get(by) and on and name not in known)
        or (by in outside and any(id(o) in busy and by not in h and waits(by, g) for o, h, g, _ in log))
      ):
        break
      busy.add(id(e))
      with site.set(by), hearer.set(by):
        if not question(e):
          tip = n
          due.pop()
          a = say(kind, name, *words)
          again[id(a)] = a
          held.setdefault((scope(name), "journal"), []).append(a)
          for b, heard, k, _ in reversed(log):
            if b is a:
              by in outside and waits(by, k) and not heard.add(by) and hear(by, alive.get(by), a)
              break
        elif name in known or get(by) or by == "journal" or (on and not get(on)):
          due.pop()
          counted(e)
          name in known or get(by) or not get(on) or holds(scope(on), [known.setdefault(name, e)])
        else:
          try:
            if callable(verb := ((by not in outside and module(on)) or globals()).get(kind)):
              verb(*words[1:], on=on)
            else:
              act(kind, on, None, *words[1:])
          except Refused:
            pass
          if name not in known:
            raise drift()
      busy.discard(id(e))
      if onward:
        resting, making, went, onward = False, None, True, False
      elif not (busy or went):
        return True
    return went

  def ready(e, at=None, rested=True, *_, resting=False):
    return (at == n or (at is None and (rested or e[1] in taken))) and (resting or not rested)

  def counted(x):
    top[x[0]] = max(top[x[0]], int(x[1][len(x[0]) :]))

  def flying():
    for x in known:
      if x in taken and not over(x) and any(f[1] == x and f[2] in outside for f in transcript(x, "started")):
        pending[x] = ()
    return [*pending]

  def placed(a):
    nonlocal n, queued
    n += 1
    queued += 1
    by = a[2]
    question(a) and counted(a)
    if due and (at := (*due[-1], n)[1]) is not None and at < n:
      drift(a)
    elif (
      not (due or broke)
      and n > tip + 1
      and (question(a) or (by not in known and by not in owned and get(a[1]) and (not by or hearer.get() in ("", by))))
    ):
      return a, n - 1, not busy, queued - 1
    return None

  def say(kind, about, *words):
    life = kind != "keep"
    life and play() and dispatch()
    a = (kind, about, site.get(), *words)
    if about in known and kind in ("started", "done"):
      taken.add(about)
      kind == "done" and done.setdefault(about, words[0])
    holds(scope(about), words[0] if kind == "prefix" else [a])
    log.append((a, set(), heeding(a), life and placed(a)))
    woke = kind == "wake" and not due
    for name in [x for x in pending if woke and covers(a, x) and not over(x)]:
      del pending[name]
      taken.discard(name)
      offers(known[name])
    life and dispatch()
    return a

  def act(kind, on, ear, *words):
    nonlocal tip, onward
    speaker = site.get()
    word = hearer.get()
    teller = word if question(("rung", word)) else speaker
    on = on or scope(speaker)
    if not isinstance(on, str) or ((home := scope(on)) not in alive and (on or kind != "chain")):
      raise Refused("no chain for " + kind)
    by = (question(("rung", speaker)) and known[speaker][5]) or speaker
    if by and not (get(by) or by in outside or callable((module(on) or globals()).get(kind))):
      raise Refused(f"no verb {kind} on {on}, so a later life cannot make the act again")
    if question(("rung", teller)) and (first := known[teller][5]):
      left = made.setdefault((teller, kind), [*made.get((first, kind), ())])
      if not left:
        raise CancelledError()
      at = next((i for i, x in enumerate(left) if known[x][4:] == words), 0)
      left[:], name = left[at + 1 :] + left[:at], left[at]
      return Act(name)
    recorded = False
    play(making=(fact := (kind, by, on, *words))) and dispatch()
    if due and ((e := due[-1][0])[:3:2] == fact[:2] or (*due[-1], None)[1] is not None):
      if (e[0], *e[2:]) != fact or due[-1][1:2] not in ((n,), ()):
        if by in outside:
          took = e[:3:2] == fact[:2] and e[1] not in owing
          took and owing.add(e[1])
          return Act(e[1] * took)
        raise drift((kind, e[1], *fact[1:]))
      tip = n
      name = due.pop()[0][1]
      recorded = bool(due)
    elif due and by in outside:
      return Act("")
    else:
      while (name := kind + str(top[kind] + 1)) in alive or name in known:
        top[kind] += 1
    made.setdefault((teller, kind), []).append(name)
    a = (kind, name, by, on, *words)
    if known.setdefault(name, a) is a:
      holds(home, [a])
      # A nested act can put the log to the outside as soon as the ear starts. The record already answers this act.
      answered = recorded and kind not in ("run", "chain")
      heard = set(outside) - busy if answered else set()
      log.append((a, heard, k := heeding(a), placed(a)))
      busy.add(id(a))
      try:
        for m, g in ears(k):
          ear or m in outside or m in busy or name in taken or hear(m, g, a) or heard.add(m)
        if ear:
          heard.add(name)
          drive(ear, name)
        offers(a)
        # An act that the journal makes returns to the loop of play for the next entry, so a burst grows no stack.
        onward = answered and id(e) in busy
        answered and not onward and play()
        heard.update(set(outside) - busy)
        if not recorded and name not in taken and not busy & set(outside) & set(dict(ears(k))):
          with site.set(""):
            say("done", name, Refused("nothing takes " + kind))
      finally:
        busy.discard(id(a))
      dispatch()
    return Act(name)

  def offers(a):
    for m, g in outside.items():
      if free(a) and m not in busy:
        at = len(log)
        while at and log[at - 1][0] is not upto.get(m):
          at -= 1
        upto[m] = a
        for b, heard, k, _ in log[at:]:
          m in heard or not (free(b) if id(b) in busy else waits(m, k)) or heard.add(m) or hear(m, g, b)
          if b is a:
            break
        else:
          id(a) in busy or hear(m, g, a)

  def free(a):
    return a[1] not in taken or a[0] == "chain"

  def heeding(a):
    q = get(a[1]) or a[:1] * 4
    return a[0] in ("pause", "wake", "cancel", "close") or {a[0], *q[:4], *map(scope, q[2:4])}

  def waits(m, k):
    return k is True or k & (heed.get(m) or k)

  def ears(k):
    return sorted((x for x in alive.items() if waits(x[0], k)), key=lambda x: (x[0] not in known, x[0] in outside))

  def holds(on, facts):
    for x in on and facts:
      for k in {"", x[0].replace("wake", "pause"), x[2]}:
        held.setdefault((on, k), []).append(x)

  def dispatch():
    nonlocal queued
    while not busy:
      if broke and broke[-1]:
        broke.append(None)
        raise broke[0]
      if log:
        a, heard, k, entry = log[0]
        for m, g in ears(k):
          if m in outside and due and ready(*due[-1]) and not question(due[-1][0]) and due[-1][3:] in ((len(log),), ()):
            break
          m in heard or heard.add(m) or hear(m, g, a)
        else:
          log.pop(0)
          queued -= entry is not False
          if entry:
            with site.set("journal"):
              say("keep", "", entry)
          continue
      if not play(not log):
        return

  def hear(name, g, a):
    if name not in busy and alive.get(name) is g:
      with site.set(name), hearer.set(name):
        busy.add(name)
        try:
          if a is None and callable(g):
            alive[name] = g = g(name)
          heed[name] = w = lives(g, a)
          (w is False or (name not in lasts and over(name))) and alive.pop(name)
        except (Exception, CancelledError) as fault:
          alive.pop(name)
          stop = isinstance(fault, CancelledError)
          if not (stop and over(name)):
            shut = [x[3] for x in transcript(name, "close") if stop and x[1] == name]
            say(
              "done" if get(name) and not over(name) else "dropped",
              name,
              (*shut, Refused(f"{name} raised {fault!r}"))[0],
            )
        finally:
          busy.discard(name)

  def drive(g, name):
    if name in alive:
      raise Refused(name + " hears")
    acting() and owned.add(name)
    alive[name] = g
    hear(name, g, None)
    dispatch()

  def listening():
    return {name: g for name, g in alive.items() if name in known}

  def get(about):
    return known.get(about)

  def peek(at, waiting=None):
    return done.get(at, waiting)

  def transcript(on="", of="", at=0):
    return held.get((on if on in jumped else scope(on or site.get()), of), [])[at:]

  for who, listener in [(OPERATOR, idle(OPERATOR)), *outside.items()]:
    drive(listener, who)
  feed(record)
  flying()
  root = Act(ROOT) if known else chain("root")
  stand(ROOT)
  return root
