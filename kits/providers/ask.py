"""The one program that asks models for furb, as kits/PROVIDER.md says. A maker beside it only translates:

  KEEPS                          for how many seconds it keeps what it cached, or 0 when it does not say
  accounts(service, settings)    those that answer here with nothing set
  begin(t)                       asks, and gives the lines that come. t.stop() ends them
  hear(t, event)                 what a line means: ("text", str), ("thinks", str), ("thought", {}), ("used", {}), ("end", None)
  refuses(t, status, body, headers)   the fault of an answer that is no reply, or None once t.way was changed for another try
  models(account, settings)      what it has, as listed() of common.py gives it
  tends(t)                       what it looks up beside a reply
  login(name, account, settings)   signs in, and gives the account as the settings name it
  first(), cheap(names), signed_in(account)   if it has them: the model set elsewhere, that for small work, who is signed in
"""
import ast, base64, codeop, contextlib, copy, fcntl, fnmatch, hashlib, importlib.util, io, itertools, json, keyword, os, queue, re, signal, socket, sys, threading, time, tokenize, types, urllib.error
import afar, anthropic, chatgpt, openai
from common import CLASSES, CLOCK, HOME, Account, Fault, changes, far, listed, load, room, save, say, side_by_side, stands, their_models, tidy, touched

FINAL = {"too long": "", "too much": "", "refused": ". Another model may take it, by /model or in another agent"}
EFFORTS = "none minimal low medium high xhigh max ultra persistent".split()
START = "%d %f" % (os.getpid(), time.time())  # by which an agent knows its newest reply
IMAGE = re.compile(r'''(?:^|["'])\[image ([\w-]+\.(?:png|jpeg|jpg|gif|webp))\](?=$|["'])''', re.M)
MADE_UP = re.compile(r"history\.append\(\[|# by the hand of |# furb ended|</?(?:antml:)?(?:function|tool)_(?:result|output)|(<(?:antml:)?invoke name=)")
IDLE = re.compile(r"[ \t]*(#[#\s]*\w*[.!]?|(?:# )?(?:_ = None|print\(\W{0,3}\))|pass|None|True|False|__doc__|\.+( [^(=]*)?|\d)?\s*$|[ \t]+(\w+|print\(.{0,4}\))\s*$|[^\x00-\x7f\w]")  # a model that is done finds no end, as GPT without a tool or Claude while a command runs
# What inside of a stream surely refuses the request. Any other words can tell a failure that passes, so only once they come twice it goes on without what they name
REFUSED = r'invalid[ _]request|"(code|status)": "?4(00|04|22)\b'
KEY = r"(?:%s|match)\b" % "|".join(keyword.kwlist[3:])
CODE = KEY + r"|(?:[^\s,]+, ?)*\S+ ?\S?=(?!=)|[\w.]+\("
GLUED = re.compile(r"[.:!?`](?=# |%s)" % CODE)
PROSE = re.compile(r"""[^"'#]*?(?:`|\b(?!KEY)\w+ +(?!KEY)\w|^(?!CODE)\w)""".replace("CODE", CODE).replace("KEY", KEY))
PYTHON = codeop.CommandCompiler(); PYTHON.compiler.flags |= ast.PyCF_ALLOW_TOP_LEVEL_AWAIT
def takes(line):
  """Whether Python takes a line or waits for more."""
  try: PYTHON(line, symbol="exec")
  except (SyntaxError, ValueError): return False
  return True
def prose(line):
  """How much of a line is words: they look so too, as this Python can be older than the program. Code can follow, never in backticks."""
  if line[:1] == "[" or takes(line) or not PROSE.match(line): return 0
  return next((m.end() for m in GLUED.finditer(line) if line.count("`", 0, m.end()) % 2 == 0 and takes(line[m.end():])), len(line))


MAKERS, BROUGHT = {}, {}  # by service: the maker of a kit once it is loaded, and what furb tells of it


def brings(settings):
  """The settings, with what other kits bring. Of two for one service the last counts, and of two rows for one account."""
  for one in settings.get("makers") or (): BROUGHT[os.path.basename(one["path"])[:-3]] = one
  for one in settings.get("accounts") or (): one.setdefault("of", one["name"])
  return dict(settings, accounts=[*{(one["of"], one["name"]): one for one in settings.get("accounts") or ()}.values()])


def whole(service, name): return name if any("/" not in one for one in BROUGHT.get(service, {}).get("models", ())) else f"{service}/{name}"


def named(model):
  """The service, the name there and the effort of a model, as codex/gpt-6-luna/low."""
  name, _, effort = model.rpartition("/")
  name, effort = (name, effort) if effort in EFFORTS and name else (model, "")
  service = max(((len(one), at, service) for at, (service, told) in enumerate(BROUGHT.items()) for one in told["models"] if "/" not in name and fnmatch.fnmatchcase(name, one)), default=[""])[-1]
  return (service, name, effort) if service else (*name.partition("/")[::2], effort)


def maker(service):
  """Who translates for a service. Where one of another kit does not begin its accounts say so, and all others go on."""
  one = BROUGHT.get(service)
  if one and service not in MAKERS:
    sys.path.append(os.path.dirname(one["path"]))
    try:  # by its path, since it can bear the name of one here
      it = importlib.util.spec_from_file_location(service, one["path"])
      made = importlib.util.module_from_spec(it)
      it.loader.exec_module(made)
    except Exception as no:
      def fails(*_, why="the kit %s does not begin (%s: %s)" % (one["kit"], type(no).__name__, no)): raise Fault("person", why)
      made = types.SimpleNamespace(KEEPS=0, accounts=lambda service, _: [{"name": service}], begin=fails, models=fails, login=fails)
    made.OWN, MAKERS[service] = one["settings"], made
  return MAKERS.get(service, {"codex": chatgpt, "chatgpt": chatgpt, "anthropic": anthropic}.get(service, openai))


def accounts(service, settings):
  named_so = [one for one in settings["accounts"] if one["of"] == service]
  return [Account(service, one, "key" in one or service in openai.SERVICES.keys() - BROUGHT and not one.get("url")) for one in named_so or maker(service).accounts(service, settings) if not one.get("off")]


def serving(settings): return [*dict.fromkeys([*BROUGHT, "codex", *(one["of"] for one in settings["accounts"]), *openai.here(), *openai.machines(settings)])]


def ways(models, settings):
  """Each way to a reply: an account for the model that was asked, then those for each one that goes on in its place."""
  for rank, model in enumerate(models):
    service, name, effort = named(model)
    own = listed(service).get(name) or {}
    for account in accounts(service, settings):
      yield types.SimpleNamespace(rank=rank, model=model, service=service, name=name, effort=effort or own.get("effort"), own=own, account=account, maker=maker(service), without=set(), unseen={})


def instead(ask, asked):
  """Who gives one reply for a model that a safety check stopped twice: those that he named, else of each maker the dearest model that is no dearer, that of another maker first. What is billed by use only he names."""
  settings, names, size = ask["settings"], ask["settings"]["fallback"], len(str(ask["history"])) / 2.3  # letters for a token, at the least
  if not settings.get("steps_in"): return []
  own, cost = asked.own, lambda one: (one.get("price") or [0, 0])[1]
  for service in () if names else sorted(serving(settings), key=asked.service.__eq__):
    fit = sorted((cost(one), whole(service, name) + ("/" + asked.effort if asked.effort in (one.get("efforts") or ()) else "")) for name, one in listed(service).items() if maker(service) is not openai and one.get("model", name) != own.get("model", asked.name) and size <= (one.get("reads") or size) and cost(one) <= (cost(own) or 1e9))
    names = names + [name for _, name in fit[-1:]]
  return [one for one in ways([asked.model, *names], settings) if one.rank and one.account.ready(one.name, 60) and (settings["fallback"] or not one.account.billed or asked.account.billed)]


def turns(history):
  """The past as [what the model wrote, what it read then]: a pair for each row `turn`, and before the first one for each program."""
  made, words, read, asked = [("", [("first", "#start")])] * history[0][0].startswith("program "), {}, [], False  # makers want a user first
  for name, code in history:
    wrote = name.startswith("program ")
    if not wrote: read.append((name, code))
    if name == "turn" or wrote and read and name not in words and (not asked or any(one[:13] == "program first" for one in (name, *words))):
      made.append(("".join(words.values()) or "pass\n" * bool(made), read))
      words, read, asked = {}, [], asked or name == "turn"
    if wrote: words[name] = words.get(name, "") + (code if code.endswith("\n") else code + "\n")  # two can be written side by side
  return made


MOST = 20 << 20
def named_in(turns): return dict.fromkeys(name for _, read in turns for _, code in read for name in IMAGE.findall(code))


def digest(*said): return hashlib.sha256(json.dumps(said).encode()).hexdigest()[:32]


def worth(used, price): return sum(used.get(word, 0) * one for word, one in zip(("new", "out", "read", "written"), price))


class Try:
  """One ask of one account, with all that its maker needs."""
  def __init__(self, ask, way):
    vars(self).update(vars(way), way=way, **ask)
    self.turns, self.places, sofar = turns(ask["history"]), [], digest(5, way.service, way.name, ask["system"])  # 5: the form of a past
    for pair in self.turns:
      sofar = digest(sofar, pair)
      self.places.append(stands("said", sofar))  # where stands what followed on this very past: who has it in the cache, and the thought
    setup = [read[0][0] for _, read in itertools.takewhile(lambda pair: all(name.startswith("first") for name, _ in pair[1]), self.turns)]
    ends = {name: n for n, name in enumerate(setup)}
    self.heads = {stands("said", digest(self.account.name, self.places[ends[name]])): ends[name] for name in ("first-first", "first-here") if name in ends}  # what agents of this machine begin with, and those of a folder
    self.ended = [n for n, (_, read) in enumerate(self.turns[:-1]) if read[-1][0] == "turn"][-1:]  # where the ask before this one ended
    self.marked = sorted(self.heads, key=touched)[:1 if self.ended else 2]  # four marks at most, so a later reply renews the older one
    self.shared = [self.places[n] for n in self.ended] or self.marked  # what others begin with too: forks all but the last turn
    warm = self.warm()
    self.model = warm.get("model") if warm.get("account") == self.account.name else None  # whole, as a newer model reads none of the cache
    self.used, self.thought, self.kept, self.since, self.first, self.shown, self.stop = {}, [], 0, time.time(), None, set(), lambda: None
    self.blind = stands("unseen", "%s %s" % (way.service, way.name))
    self.unseen = dict(load(self.blind), **way.unseen)
    self.read, self.pictures, self.left, total = self.since, {}, {}, 0
    for name in named_in(self.turns):
      path = os.path.join(ask["images"], name)
      if name in self.unseen: self.left[name] = "it was refused"
      elif os.path.exists(path):
        with open(path, "rb") as file: self.pictures[name] = base64.b64encode(file.read()).decode()
        total += len(self.pictures[name])
      while total > MOST:  # a request holds 32 MB. The oldest go 10 MB at once, so the cache is lost seldom
        for old in [*self.pictures]:
          if total <= MOST // 2: break
          total -= len(self.pictures.pop(old))
          self.left[old] = "a request holds only the newest"

  def warm(self):
    """The newest reply on this past that the maker still has in its cache."""
    return next((load(place) for place in reversed(self.places) if self.stays(place)), {})

  def stays(self, place): return time.time() - touched(place) < (self.maker.KEEPS or 3600)

  def waits(self):
    """Of agents that begin alike and find nothing in the cache, one writes what they share, and the others ask once it was heard."""
    waited = False
    while not self.warm() and (place := next((one for one in self.shared if not self.stays(one)), None)):
      self.first = alone(place + ".first")
      if self.first or time.time() > self.since + self.settings["quiet"] or os.path.exists(stands("down", self.service)): return
      waited = True
      time.sleep(0.2)
    return waited

  def shares(self):
    """It was heard, so what others share with it stands in the cache from this ask on."""
    for place in {*self.marked, *self.shared}:
      with changes(place, {}) as kept: kept.update({"model": self.used.get("model"), **kept, "account": self.account.name})
      os.utime(place, (self.read, self.read))
    if self.first: self.first.close()

  def before(self, n, *more):
    """What the model thought before its words in turn n. It holds only behind the same images. `by` is the account that thought it, and `account` the one that has this past in its cache by now."""
    kept = load(at := self.places[n - 1]) if n and "thought" not in self.without else {}
    if kept: tidy(lambda: time.time() - os.stat(at).st_atime > 86400 and os.utime(at, (time.time(), touched(at))))  # used, for sweep(), of which another one can take it in this moment. When it was written says whether the cache holds it
    return kept if kept.get("beside") == self.beside(n, *more) and ("others" not in self.without or kept.get("by") == self.account.name) else {}

  def marks(self):
    """Behind which pieces a maker marks the past for its cache, as (turn, piece): the end, the turn before, and what others begin with. A mark finds what was marked up to 20 pieces before it, and lets that live on, so many images in one turn lose no past."""
    return [(n, -1) for n in (len(self.turns) - 1, *self.ended, *[self.heads[one] for one in self.marked])]

  def beside(self, n, *more): return digest([name for name in named_in(self.turns[:n]) if name in self.pictures], *more)

  def pieces(self, rows):
    """What the model reads: Python and (kind, base64) of each image, behind the row that names it first: a maker asks once for each row."""
    text = ""
    for at, (_, code) in enumerate(rows):
      names = dict.fromkeys(IMAGE.findall(code))
      shows = [one for one in names if one in self.pictures and one not in self.shown]
      text += "\n" * bool(at) + code + "".join("\n# You do not see %s: %s" % (one, self.left[one]) for one in names if one in self.left)
      if shows or at + 1 == len(rows):
        yield text
        text = ""
      for one in shows:
        self.shown.add(one)
        data = self.pictures[one]
        yield {"iVBO": "png", "/9j/": "jpeg", "R0lG": "gif", "UklG": "webp"}.get(data[:4], "png"), data

  def unsees(self, why):
    """Whether an image was refused: the last ones go no more to this model, and after one more refusal none."""
    names = [name for name in named_in(self.turns[-1:]) if name in self.pictures] or [*self.pictures]
    if not names or not re.search("image", why, re.I): return False
    with changes(self.blind, self.way.unseen) as known: known.update(dict.fromkeys(names, why))
    tells("%s does not see %s: %s" % (self.name, ", ".join(names), why))
    return True

  def cost(self):
    one, known, used = listed(self.service).get(self.name) or {}, self.account.known(), dict(dict.fromkeys(("read", "written", "new", "out"), 0), **self.used)
    was, price = one.get("model"), one.get("price")
    if used.get("usd") is None: used["usd"] = (worth(used, price) + self.kept * price[0]) / 1e6 if price and None not in price else None
    who, keeps = known.get("who"), self.maker.KEEPS
    return dict(used, kept=round(self.kept), lasts=round(self.read + keeps + (keeps - 50) * self.settings["keep"] - time.time()) if keeps else None, plan=not self.account.billed and not known.get("billed"),
      by=self.account.name + (" (%s)" % who if who else ""), model=used.get("model") or self.name, was=was if used.get("model", was) != was else None, reads=used.get("reads") or one.get("reads"), limits=known.get("limits") or {})


class Program:
  """The reply by whole lines, a say() as it comes, with no fence around it, and over before what a model can only make up."""
  text = rest = over = held = ""
  fenced = begun = False
  def __init__(self, head=""): self.head, self.words = head, []

  def add(self, words, last=False):
    self.rest += words
    while self.rest and not self.over and ("\n" in self.rest or last or self.rest[24:] and re.search(r"(?ms)^ *say\(((?!\)$).)+\Z", self.text + self.rest)):  # so much shows what MADE_UP looks for
      line, end, self.rest = self.rest.partition("\n")
      self.line(line + (end or "\n" * last))
    if last and self.words and not self.begun and not self.over:  # with no program behind them they are its answer
      said, self.words = "\n".join(self.words), []
      self.line("say(%r)\n" % said)
    if last:  # filler at the end would teach the model to write more
      self.held = self.whole(-1)
      if re.search(r"(?m)^\s*[^\s#]", self.held) or self.quotes(): self.says("")

  def quotes(self):
    """Whether the next line stands in a long text."""
    try: return not [*tokenize.generate_tokens(io.StringIO(self.text).readline)]  # an older ast takes no new syntax
    except (tokenize.TokenError, SyntaxError) as no: return re.search("line string|triple", str(no))

  def broken(self, more):
    try: ast.parse(self.text + more)
    except Exception as no: return str(no)

  def whole(self, step):
    """What is held, up to a line behind which the program is whole: the last such with -1, the first with 1."""
    rows = self.held.splitlines(True)
    return next((one for n in range(len(rows) + 1)[::step] if not self.broken(one := "".join(rows[:n]))), self.held)

  def says(self, line):
    line, self.held = self.held + line, ""
    self.text += line
    if line: say(text=line)

  def again(self, line):
    """Whether the last twelve lines are four at most, over and over, call nothing but print() and count nothing: in whatever words a model that is done fills up."""
    last = re.findall(r"\S.*", (self.text + self.held)[-4000:] + line)[-12:]
    return line.strip() and len(last) == 12 and len({*last}) < 5 and not re.search(r"(?m)\w(?<!print)\(|^[^#'\"]*[-+*/%&|^@]", "\n".join(last)) and not self.broken(self.held)

  def line(self, line):
    found, fence = MADE_UP.match(line), self.fenced and line.strip() == "```"
    if not (self.begun or found):
      if line.startswith("```"): self.fenced = True
      if re.match(r"```|(:|-+|<\S*)?\s*$", line): return
      if at := prose(line):
        self.words.append(line[:at].strip())
        return self.line(line[at:])
      self.begun = line[0] != "#"
      line = re.sub(r"^\s*:?(?=[=,])", "_ ", line)  # `= await read(..)`
    if (found or fence) and self.text[-1:] in "\n" and not self.quotes():
      self.over = "fence" if fence else "made up"
      if fence or self.begun and not found[1]: return  # a note in its program would teach the model to write it
      line = "raise Refused('You have no tools: write Python, such as await bash(command)')\n" if found[1] else "raise Refused('A result comes from the world alone: write a program')\n"
    if self.begun or found: line, self.words = "".join("# %s\n" % one for one in self.words) + line, []
    if self.text[-1:] == "\n" == line[-1:]:
      base = self.held and self.whole(-1)
      before = re.search(r"([ \t]*)\S.*\s*\Z", self.text + base)
      stray = (by := re.match(r"([ \t]+)[^\s#]", line)) and by[1] != (before and before[1]) and re.search("unexpected indent|unindent", str(self.broken(base + line)))  # nothing from here on runs
      odd = stray and len(by[1]) % 2 and re.match(r"\s*(?:print\([\W\d]{0,4}\)|(\w+)( ?= ?(None|\d+))?)\s*$", line)  # no person indents so, and GPT does behind a finished program
      if odd and odd[1] and (keyword.iskeyword(odd[1]) or re.search(r"\b%s\b" % odd[1], self.text + base)): odd = None  # it can be meant, so the fault says it
      if stray and stray[0] == "unexpected indent" and by[1] == " " and re.search(r"""\w\((?!.{0,4}\)\s*$)|[\[({\\]\s*$|\'\'\'|\"{3}""", line): line, stray, odd = line.lstrip(), None, 0  # it was meant to run
      none = IDLE.match(line)  # [3] can be a name or a print() that is meant
      idle = odd or none and not none[3] or self.again(line)
      n = len(re.findall(r"(?m)\S.*$|^\s{9}", self.held + line))
      if odd and n < 4 or none and not stray and (n < 4 or n < 200 and self.quotes()):  # code behind it says that it was meant
        self.held += line
        return
      if stray or idle and not self.quotes():
        self.over = "made up"
        if idle:
          if not stray: self.held = self.whole(1)
          return
    was = self.text.count("\n") // 40
    self.says(line if self.text else self.head + line)
    if self.text.count("\n") // 40 > was and re.search(r"(.{20,400}?)\1{15}\Z", re.sub(r"([^\w\n])\1+", r"\1", self.text[-7000:]), re.S):  # also what only grows, as a line with one star more each time
      self.over = "loop"
      raise Fault("cut", "the reply wrote the same again and again. What of it stands as a comment never ran")


def here():
  """The address of this machine to others, "" with no network or when a person asks again. It sends nothing."""
  with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as one:
    try: at = one.connect(("192.0.2.1", 9)) or one.getsockname()[0]
    except OSError: at = ""
  return at, touched(stands("again"))


def alone(path):
  """This file while no other process holds it, else None. A kill lets go of it."""
  room(path)
  file = open(path, "a")
  try: return fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB) or file
  except BlockingIOError: file.close()


def seat(account):
  """One of the requests that an account takes at once from all sessions of this machine."""
  most = int(account.given.get("at_once") or 0)
  while most:
    if file := next(filter(None, (alone("%s.%d.seat" % (account.path, n)) for n in range(most))), None): return file
    tells("%s takes %d at once, and others came first" % (account.name, most))
    time.sleep(0.2)
  return contextlib.nullcontext()


def patient(t):
  """Each line that comes. A silence is told. It is a fault once nothing came for `stall`, at the start for 4 times `quiet`, or no word for 6 times `stall`, since a hidden thought looks the same, and once here() changed."""
  box, told, quiet, stall = queue.Queue(), False, t.settings["quiet"], t.settings["stall"]

  def pump():
    try:
      t.shown = set()  # what is read again names each image anew
      for line in t.maker.begin(t): box.put(line)
      box.put(None)
    except Exception as no: box.put(no)
  threading.Thread(target=pump, daemon=True).start()
  came = t.spoke = time.time()
  t.stall, sign = stall, 4 * quiet
  try:
    while True:
      end = min(came + min(t.stall, sign), t.spoke + 6 * stall)
      if time.time() >= came + quiet: told = not tells("No word from %s for %d seconds" % (t.account.name, quiet), end, turn=True)
      elif told: told = tells("")
      try: line = box.get(timeout=max(0.01, min(0.2 if told else 1, end - time.time())))
      except queue.Empty:
        if time.time() >= end or told and here() != t.at: raise Fault("hangs", "no word for %.0f seconds" % (time.time() - t.spoke))
        continue
      came, sign = time.time(), stall
      if line is None: return
      if isinstance(line, Exception): raise line
      if line.startswith(b"{"): yield line
  finally: t.stop()


def listen(t, program):
  """Say one reply as it comes, or raise why it did not."""
  over = threading.Event()
  try:
    for line in patient(t):
      try: event = json.loads(line)
      except ValueError: raise Fault("cut", "a part of the reply was lost")
      for what, value in t.maker.hear(t, event):
        t.spoke = time.time()
        if over.is_set(): break
        if what == "text":
          tells("")
          t.stall = min(t.stall, 2 * t.settings["quiet"])
          program.add(value)
        elif what == "thinks": say(thinks=value)
        elif what == "thought": t.thought.append(value)
        elif what == "used":
          begins, t.used = not t.used, dict(t.used, **value)
          say(used=t.cost())
          if begins:
            tidy(lambda: t.account.answers(t.since, t.name), t.shares)
            tells("")
            if t.maker.KEEPS and t.settings["keep"]: threading.Thread(target=keeps, args=(t, None, over), daemon=True).start()
        if what == "end" or program.over == "made up":
          program.add("", last=True)
          if not program.text: raise Fault("cut", "the reply ended with no text")  # asked once more, as Ollama ends one after thoughts alone
          over.set()
          tidy(lambda: save(t.places[-1], {"account": t.account.name, "by": t.account.name, "model": t.used.get("model"), "thought": t.thought, "beside": t.beside(len(t.turns), *getattr(t, "context", ()))}), lambda: os.utime(t.places[-1], (t.read, t.read)))
          say(used=t.cost())
          t.kept = 0
          say(done="")
          threading.Timer(5, t.stop).start()
      if program.over == "made up": return
    if not over.is_set(): raise Fault("cut", "the connection broke off")
  except Exception:
    if not over.is_set(): raise
  finally:
    over.set()
    if t.first: t.first.close()


def keeps(t, left, over):
  """Read the past again before its maker lets go of it: while a reply is written, and `left` times after it."""
  agent = stands("agents", t.agent)
  while left != 0 and not over.is_set() and load(agent).get("ask") == START and time.time() <= t.read + t.maker.KEEPS:  # the machine slept
    if time.time() < t.read + t.maker.KEEPS - 50:
      time.sleep(min(1, t.maker.KEEPS / 50))
      continue
    left, again, at = left and left - 1, copy.copy(t), time.time()
    try: used = next(value for line in patient(again) for what, value in t.maker.hear(again, json.loads(line)) if what == "used")
    except (StopIteration, ValueError, Fault, OSError) as no: return print("note: the past was not kept: %s" % no, file=sys.stderr)
    price = (listed(t.service).get(t.name) or {}).get("price") or [1, 5, 0.1, 1.25]
    t.read, t.kept = at, t.kept + worth(used, price) / price[0]
    if left is not None:  # the next reply tells what this cost
      tidy(lambda: os.utime(t.places[-1], (at, at)))
      with changes(agent, {}) as known: known.update({"kept": t.kept} if known.get("ask") == START else {})


SAID = [None]

def tells(why, until=None, **more):
  """Say why nothing comes, unless that was the last word."""
  if SAID[0] != (line := dict(waits=why, until=until, **more)): say(**line)
  SAID[0] = line


def wait(why, until, sooner, **more):
  """Say it, then wait by the clock of the wall, which goes on while the machine sleeps."""
  tells(why, until, **more)
  while not sooner():
    if not os.path.exists("ask.json"): sys.exit()  # nobody reads it now
    time.sleep(0.5)


def so(why, *names):
  be = ": " if not re.match("(at|not) ", why) else " are " if names[1:] else " is "
  return " and ".join(names) + be + (why.replace("its", "their") if be == " are " else why)


def helps(account, why):
  """The command that a person presses when only he can bring it back."""
  return "/kits" if why.startswith("the kit ") else "/model" if re.search("has no effort|no model|selected model|tokens there", why) else " ".join(dict.fromkeys(("/login", account.of, account.name)))


def pick(all_, settings, ask, soonest):
  """The first model that can answer, there the account that has this past in its cache, else the one of the list, or the one whose rest is lost first, and last where nobody is signed in. One at its limit is tried each half hour, and after `soonest` while nothing else answers."""
  cold = lambda way: way.account.name != warm.get(way.model)
  listing, warm = settings["order"] == "list", {way.model: Try(ask, way).warm().get("account") for way in {way.model: way for way in all_}.values()} if len(all_) > 1 else {}
  for pause in 1800, soonest:
    for way in sorted(all_, key=lambda way: (way.rank, cold(way) and way.account.lacks(way.name), not listing and (way.account.billed, cold(way)), 0 if listing else way.account.lost())):
      if way.account.takes(way.name, pause): return way


def main():
  with open("ask.json") as file: ask = json.load(file)
  settings, agent = brings(ask["settings"]), stands("agents", ask["agent"])
  with changes(agent, {}) as known: kept, known["ask"], (stops, why, back) = known.pop("kept", 0), START, (*known.pop("stopped", {}).get(ask["model"], (0, "")), None)[:3]  # back: True at the first reply after another one stood in, then the row of the past with which that one stays
  own, tries, before, lost, heard, soonest, full = [*ways([ask["model"], *settings["fallback"]], settings)], 0, None, "", "", 10, 0
  if isinstance(back, list) and back not in ask["history"]: stops, back = 0, None  # the past was cut
  tells("")  # before what costs, since furb begins one with no line anew for ever
  lent, spare = lambda: time.time() > full and afar.near(ask["model"], settings.get("machines") or ()), lambda: any(way.account.ready(way.name, 60) for way in own)  # of a model that only another machine has, `own` holds the fallbacks alone
  all_ = stops > 1 and own and instead(ask, own[0]) or own
  while True:
    if (at := lent()) and not (full := afar.relay(ask, at, named_in(turns(ask["history"])), spare, tells)): return
    way, soonest = pick(all_, settings, ask, soonest) or pick(own, settings, ask, soonest), 60
    if not way:
      # With no `until` he has to act, so his command stands first
      till = lambda: [one.account.ends(one.name) for one in own]
      were = till()
      ends, whys, does = [end for end in were if end > time.time()], {}, ""
      for one, end in sorted(zip(own, were), key=lambda each: each[1] if each[1] in ends else 9e9):  # first why he waits until then
        why = one.account.why()
        his, why = "" if end in ends else helps(one.account, why), re.split("[.,] /login", why)[0]
        whys.setdefault(why + (", " + his if his and ends else ""), {})[one.account.name], does = 1, does or his + ". "
      why = "; ".join(so(why, *names) for why, names in whys.items()) or ("/login. No account" if named(ask["model"])[1] else "/kits. No kit that is on") + " answers for " + ask["model"]
      wait(why + ". Go on now by /model" if ends else does + why, min(ends, default=None), lambda: till() != were or lent() or spare(), none=True, **{"down": round(min(ends) / 600) * 600} if ends else {})
      lost = ""
      continue
    program, t = Program("# %s gives this one reply, since %s was stopped twice: %s\n" % (way.model, ask["model"], why) if stops > 1 and way.rank and not isinstance(back, list) else ""), Try(ask, way)
    t.at = here()
    try:
      if t.waits(): continue
      if lost and before is not way: tells(f"{way.account.name} goes on with {way.model}. {so(lost, before.account.name)}", turn=True)
      before, t.kept, efforts = way, kept, (listed(way.service).get(way.name) or {}).get("efforts")
      if way.effort and efforts and way.effort not in efforts: raise Fault("person", "%s has no effort %s. There are: %s" % (way.name, way.effort, ", ".join(efforts)))
      with seat(way.account): listen(t, program)
      if stops > 1 and way.rank:
        with changes(agent, {}) as known: known["stopped"] = {ask["model"]: (stops, why, back) if isinstance(back, list) else (0, why, True)}
      tidy(lambda: t.maker.tends(t), sweep, lambda: t.maker.KEEPS and keeps(t, settings["keep"], threading.Event()))
      return
    except (Fault, OSError) as fault:
      told = isinstance(fault, urllib.error.HTTPError)
      status, heads, body = (fault.code, fault.headers, fault.read().decode(errors="replace")) if told else (400, {}, getattr(fault, "body", ""))
      no, heard, last = None if told else far(way.service, fault), (way, re.sub(r"\S*\d\S*", "", body)), heard  # a number of the request differs each time, and another way says it for the first
      sure = told or re.search(REFUSED, body, re.I)
      if told or body and not program.text and (sure or heard == last):
        less = t.maker.refuses(t, status, body, heads)
        if not less: continue
        if sure: no = less
    way.account.learns(said=no.said)
    if no.kind == "again" or no.kind in ("refused", "person") and not program.text and t.unsees(str(no)): continue
    if no.kind not in ("limit", "person", "shut") or way.account.fails(no, way.name): lost = str(no)
    if no.kind == "refused" and (settings["fallback"] or re.search(dict(CLASSES)["refused"], no.said or "flagged", re.I)):
      stops, why = stops + 1 + (back is True), " ".join(str(no).split())  # by the same once more, since the reason in the past helps 9 of 10, but not at the first reply back
      others = [one for one in instead(ask, own[0]) if one.rank > way.rank] if stops > 1 and way in all_ else []
      if back is True and others:
        back = ask["history"][-1]
        tells("%s stays here until the past is cut or you pick a model: the first reply back was stopped too" % others[0].model, turn=True)
      if others and not program.text:
        all_ = others
        continue
      with changes(agent, {}) as known: known["stopped"] = {ask["model"]: (stops, why, back)}
      if others: no.kind = "cut"  # what ran stays, and the next reply is of the other one
    gone = ("This machine is offline" if not t.at[0] else way.service + " doesn't answer") if no.kind == "no network" else so(str(no), way.service)
    if program.text or no.kind in FINAL:
      say(used=t.cost())
      return say(done="%s: %s%s" % (no.kind, no, FINAL[no.kind]) if no.kind in FINAL else "cut: " + gone)
    if no.kind in ("limit", "person", "shut"): continue
    tries += 1
    until, path = time.time() + min(60, 2 ** tries), stands("down", way.service)
    known = load(path)
    since = known["since"] if time.time() - known.get("last", 0) < 900 else t.since  # one for all that this host leaves alone
    tidy(lambda: save(path, {"since": since, "last": time.time()}))
    if here() == t.at: wait("%s (since %s)" % (gone, CLOCK(since)), until, lambda: time.time() > until or here() != t.at or lent(), down=round(since))
    if here() != t.at: tells("")


def sweep():
  """Once a day, what no reply used for a month goes."""
  mark = os.path.join(HOME, "swept.json")
  if time.time() - touched(mark) < 86400: return
  save(mark, {})
  for folder in "said", "agents":
    for one in os.scandir(os.path.join(HOME, folder)):
      if time.time() - max(one.stat().st_atime, one.stat().st_mtime) > 30 * 86400: tidy(lambda: os.remove(one.path))


def twin(account, own):
  """The account before it that is the same subscription, by what their maker tells."""
  return next((one.name for one in own[:own.index(account)] if one.known().get("whose") and one.known()["whose"] == account.known().get("whose")), None)


def models():
  """Print which models there are, who would answer for each, and what is known of each account."""
  settings, told, rows = brings(json.load(sys.stdin)["settings"]), {}, []

  def look(service):
    own, found, its = accounts(service, settings), {}, maker(service)
    helped = lambda account, no: "%s. %s" % (no.rstrip("."), helps(account, no)) if no and not re.search(r"(^| )/[a-z]", no) else no

    def asks(account):
      try: found[account.name] = its.models(account, settings)
      except (Fault, ValueError, KeyError, OSError) as no:
        no = far(account.name, no)
        account.out = 1, time.time(), helped(account, str(no)) if no.kind == "person" else str(no)
        account.learns(said=no.said)
    side_by_side(asks, own, 13)  # one that is slow shows its older numbers, and hides no other
    all_ = {name: one for account in own for name, one in found.get(account.name, {}).items()}
    if settings["order"] != "list": own.sort(key=Account.lost)
    down = load(stands("down", service))
    down = "no reply since %s" % CLOCK(down["since"]) if time.time() - down.get("last", 0) < 90 else None
    for account in own:
      known, end = account.known(), account.ends("")
      limits = {name: [share, to] if (to or end) > time.time() else [0, None] for name, (share, to) in (known.get("limits") or {}).items()}
      if account.free(): limits["free reset"] = 0, min(account.free())
      no, afar = helped(account, known.get("no") or ""), "at" in account.given
      if afar and not no and not listed(service): continue  # it has none to lend
      why = account.out[2] or max(end, known.get("shut", 0)) > time.time() and known.get("why") or no or down or known.get("locked") or None
      late = "no list of its models yet" if not why and account.name not in found and not listed(service) else None  # no fault: it answers all the same
      if late and service in BROUGHT and "who" not in known and account.given not in settings["accounts"]: why, late = late, None  # perhaps nobody ever signed in there
      rows.append({"name": account.name, "of": "local" if afar else service, "who": late or known.get("who") or why and afar and account.name or None, "why": why, "said": known.get("said"), "until": end if end > time.time() else None, "limits": {} if twin(account, own) else limits, "told": known.get("told"), "twin": twin(account, own)})
    for name, one in (all_ if found else own and listed(service) or {}).items():
      full = whole(service, name)
      if named(full)[0] != service: continue  # only another furb knows it
      able = next((account.name for account in own if account.ready(name, 1e9)), None)
      told[full] = {**{key: one.get(key) for key in ("takes", "reads", "model", "price", "efforts", "effort")}, "by": able, "why": "; ".join(so(account.why(), account.name) if own[1:] else account.why() for account in own if not able)}
  services = serving(settings)
  openai.looks_round(settings)
  side_by_side(look, services, 15)
  rows += [{"name": at, "of": "local", "who": "your other machine", "why": "something else has this name. Give the machine a new one, in ~/.ssh/config and /config"} for at in settings.get("machines") or () if at not in {*openai.machines(settings), *(one["of"] for one in settings["accounts"])}]
  told = {name: told[name] for name in sorted(told, key=lambda name: services.index(named(name)[0]) if named(name)[0] in services else len(services))}  # one order, for the cache of starts
  able = [name for name in told if told[name]["by"]]
  serve = [maker(service) for service in services if any(named(name)[0] == service for name in able)]
  says = lambda word, *of: next(filter(None, (getattr(one, word, lambda *_: "")(*of) for one in serve)), None)
  first = says("first") or next((name + "/%s" % effort * (effort in (told[name]["efforts"] or ())) for name, effort in their_models() if name in able), None) or next((name for name in able if named(name)[0] in ("codex", "chatgpt", "local", *openai.machines(settings))), able[0] if len(able) == 1 else None)  # of several that he pays by use he picks one
  theirs = afar.adds(openai.machines(settings), told)
  first, able = first or theirs, [name for name in told if told[name]["by"]]
  cheap = says("cheap", able) or first
  say(**(out := {"first": first, "names": {"cheap": cheap} if cheap else {}, "models": told, "accounts": sorted(rows, key=lambda row: services.index(row["of"]))}))
  tidy(lambda: afar.offers(settings, out, openai.machines(settings)))


def login(service, name=""):
  """Sign in, or take a key, and say what the settings then hold. -NAME signs out: a row that is off stands against this machine's own."""
  settings = brings(stood := json.loads(sys.stdin.readline())["settings"])
  if service == "local" and (on := re.fullmatch(r"(\d+) on (.+)", name)): return say(done="type /login local %s on %s itself" % on.groups())
  if service == "local" and name.lstrip("-").isdigit():
    try: return say(done="", says=openai.unlocks(name))
    except (Fault, OSError) as no: return say(done=str(no))
  own = [dict(one.given, of=service) for one in accounts(service, settings)]
  if service == "claude" and service not in BROUGHT and name[:1] != "-": return say(done="Claude signs in by Claude Code, whose kit is off or not here yet. Open furb and type /login claude")
  out, asked, name = name[:1] == "-", name, name.lstrip("-") or (own[0]["name"] if own else service)
  others = [one for one in settings["accounts"] if one["of"] != service or one.get("off") and one["name"] != name]
  known = next((one for one in own if one["name"] == name), {"name": name, "of": service})
  if out and known not in own: return say(done="no account is named " + name)
  same = next((one["name"] for one in own if one is not known and stands(one["name"]) == stands(name)), None)
  if same and not out: return say(done="%s differs from %s in signs alone, and both would share one sign-in. Take a name with another letter or number" % (name, same))
  was = (his := Account(service, known)).known().get("looked")
  try:
    who = own and not asked and his.ready("", 0) and not his.known().get("no") and getattr(maker(service), "signed_in", lambda _: "")(his)
    if who: return say(done="", says="%s is signed in already, as %s. /login %s NAME adds another account" % (name, who, service))
    given = {"name": name, "of": service, "off": True} if out else maker(service).login(name, his, settings)
    found = out or maker(service) not in (openai, anthropic) or openai.proves(Account(service, given), settings)
  except Exception as no:  # kept with the account, since he may not read it in time
    no = far(service, no) if isinstance(no, (Fault, OSError)) else Fault("refused", f"furb failed: {type(no).__name__} {no}")
    his.learns(failed=(why := ": ".join(filter(None, (str(no), no.said)))))
    return say(done=why)
  own = [given if one is known else one for one in own] if known in own else own + [given]
  if own + others != stood.get("accounts"): say(set={"accounts": own + others})
  for place in known.values() if out else ():
    if isinstance(place, dict) and place.get("file", "").startswith(HOME + "/keys/"): tidy(lambda: os.remove(place["file"]))
  (mine := Account(service, given)).learns(signed=time.time(), full={}, shut=0, why="", no="", failed="")
  if not out and mine.known().get("looked") == was:  # nobody asked yet whose subscription this is
    mine.learns(looked=0, told=0, whose="", limits={})
    with contextlib.suppress(Fault, OSError, ValueError, KeyError): maker(service).models(mine, settings)
    if mine.known().get("no"): return say(done=mine.known()["no"])  # a token that was kept can have ended
  same = None if out else twin(mine, [Account(service, one) for one in own if one is not given] + [mine])
  say(done="", says=name + (" is signed out of furb" if out else " is signed in" + (" to the subscription of %s, so both share its limits. /login %s %s signs in to another" % (same, service, name) if same else "")) if found else "Only a reply of %s tells whether the key is right: /model %s/NAME" % (name, service))


def lent(at):
  signal.alarm(60)  # whatever hangs there
  openai.renews(at)


def starts(): {"afar": lambda: afar.serve(main), "models": models, "login": login, "lent": lent, "relay": lambda port: openai.relay(int(port))}[sys.argv[1]](*sys.argv[2:]) if sys.argv[1:] else main()


if __name__ == "__main__": starts()
