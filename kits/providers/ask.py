"""The one program that asks models for furb, as kits/PROVIDER.md says. It holds accounts, limits, waits, cuts, the cache and what a reply costs, and a maker beside it only translates:

  KEEPS                          for how many seconds it keeps what it cached, or 0 when it does not say
  accounts(service, settings)    those that answer here with nothing set
  begin(t)                       asks, and gives the lines that come. t.stop() ends them
  hear(t, event)                 what a line means: ("text", str), ("thinks", str), ("thought", {}), ("used", {}), ("end", None)
  refuses(t, status, body, headers)   the fault of an answer that is no reply, or None once t.way was changed for another try
  models(account, settings)      what it has, as listed() of common.py gives it
  tends(t)                       what it looks up beside a reply
  login(name, account, settings)   signs in, and gives the account as the settings name it
  first(), cheap(names)          if it has them: the model that he had set elsewhere, and the one for small work

One that another kit brings comes in by brings(). It has OWN too, where the settings of its kit stand."""
import copy, sys
sys.dont_write_bytecode = True
import base64, fcntl, fnmatch, hashlib, importlib, io, itertools, json, os, queue, re, socket, threading, time, tokenize, types, urllib.error
import chatgpt, openai
from common import HOME, LOST, Account, Fault, changes, far, listed, load, save, say, seat, stands, tidy, touched

FINAL = "too long", "too much", "refused"  # what the same ask would only meet again
EFFORTS = "none minimal low medium high xhigh max ultra persistent".split()
START = "%d %f" % (os.getpid(), time.time())  # by which an agent knows its newest reply
IMAGE = re.compile(r'''(?:^|["'])\[image ([\w-]+\.(?:png|jpeg|jpg|gif|webp))\](?=$|["'])''', re.M)
MADE_UP = re.compile(r"history\.append\(\[|# by the hand of |</?(?:antml:)?(?:function|tool)_(?:result|output)|(<(?:antml:)?invoke name=)")
PROSE = re.compile(r"([A-Z][\w']*,? [\w'`].*[.:!])\s*$|([A-Z][\w']*,? [\w'`].*?[.:!`])(?=(?:await|async|import|from|for|if|with|def|pass)\b|[A-Za-z_]\w* ?=|[A-Za-z_][\w.]*\()")  # 40 of 66,000 replies had a sentence above the program and no line end behind it
CLOCK = lambda at: time.strftime("%H:%M" if at < time.time() + 43200 else "%a %H:%M", time.localtime(at))


MAKERS, BROUGHT = {"codex": chatgpt, "chatgpt": chatgpt}, {}  # by service: each maker but openai, and what furb tells of those of kits


def brings(settings):
  """Take in what other kits bring. Of two for one service the last counts, as for furb."""
  for one in settings.get("makers") or (): BROUGHT[os.path.splitext(os.path.basename(one["path"]))[0]] = one


def bare(service): return any("/" not in name for name in BROUGHT.get(service, {"models": ()})["models"])


def named(model):
  """The service, the name there and the effort of a model, as codex/gpt-6-luna/low."""
  name, _, effort = model.rpartition("/")
  name, effort = (name, effort) if effort in EFFORTS and name else (model, "")
  service = max(((len(one), at, service) for at, (service, told) in enumerate(BROUGHT.items()) for one in told["models"] if "/" not in name and fnmatch.fnmatchcase(name, one)), default=[""])[-1]
  return (service, name, effort) if service else (*name.partition("/")[::2], effort)


def maker(service):
  """Who translates for a service. One of another kit is loaded once needed: where that fails its accounts say so, and all others go on."""
  one = BROUGHT.get(service)
  if one and service not in MAKERS:
    sys.path.append(os.path.dirname(one["path"]))
    try: made = importlib.import_module(service)
    except Exception as no:
      def fails(*_, why="the kit %s does not begin (%s: %s)" % (one["kit"], type(no).__name__, no)): raise Fault("person", why)
      made = types.SimpleNamespace(KEEPS=0, accounts=lambda service, _: [{"name": service}], begin=fails, models=fails, login=fails)
    made.OWN, MAKERS[service] = one["settings"], made
  return MAKERS.get(service, openai)


def accounts(service, settings):
  named_so = [one for one in settings["accounts"] if one.get("of", one["name"]) == service]
  return [Account(service, one) for one in named_so or maker(service).accounts(service, settings)]


def ways(models, settings):
  """Each way to a reply: an account for the model that was asked, then those for each one that goes on in its place."""
  for rank, model in enumerate(models):
    service, name, effort = named(model)
    for account in accounts(service, settings):
      yield types.SimpleNamespace(rank=rank, model=model, service=service, name=name, effort=effort, account=account, maker=maker(service), without=set(), unseen={})


def turns(history):
  """The past as [what the model wrote, what it read then], a pair for each row `turn`. The same rows give the same pairs for ever. What a cut left of its programs stands behind all that it begins with."""
  made, words, read = [], {}, []
  for name, code in history:
    wrote = name.startswith("program ")
    if not wrote: read.append((name, code))
    if name == "turn" or wrote and read and not made:
      made.append(("".join(words.values()) or "pass\n" * bool(made), read))
      words, read = {}, []
    if wrote: words[name] = words.get(name, "") + (code if code.endswith("\n") else code + "\n")  # two can be written side by side
  return made


def named_in(turns): return dict.fromkeys(name for _, read in turns for _, code in read for name in IMAGE.findall(code))


def digest(*said): return hashlib.sha256(json.dumps(said).encode()).hexdigest()[:32]


class Try:
  """One ask of one account, with all that its maker needs."""
  def __init__(self, ask, way):
    self.way, self.maker, self.account, self.name, self.effort = way, way.maker, way.account, way.name, way.effort
    self.system, self.settings, self.agent, self.turns = ask["system"], ask["settings"], ask["agent"], turns(ask["history"])
    self.places, sofar = [], digest(4, way.service, way.name, ask["system"])  # 4 is the form of a past: with another one no thought holds
    alike = [*itertools.takewhile(lambda row: row[0] == "first", self.turns[0][1])]
    self.leads, self.start = len(alike), alike and stands("said", digest(self.account.name, sofar, self.turns[0][0], alike))
    for pair in self.turns:
      sofar = digest(sofar, pair)
      self.places.append(stands("said", sofar))  # where stands what followed on this very past: who has it in the cache, and the thought
    self.shared = self.places[-2] if self.places[1:] else self.start  # what other agents can begin with too: forks all but the last turn, and a new one, or one after a cut, the row `first`
    warm = self.warm()
    self.model = warm.get("model") if warm.get("account") == self.account.name else None  # its whole name while the cache lasts, since a newer one behind a short name reads none of it
    self.used, self.thought, self.kept, self.since, self.heard, self.first, self.shown, self.stop = {}, [], 0, time.time(), False, None, set(), lambda: None
    self.blind = stands("unseen", "%s %s" % (way.service, way.name))
    self.unseen = dict(load(self.blind), **way.unseen)
    self.read, self.pictures, self.left, total, most = self.since, {}, {}, 0, 20 << 20
    for name in named_in(self.turns):
      path = os.path.join(ask["images"], name)
      if name in self.unseen: self.left[name] = "it was refused"
      elif os.path.exists(path):
        with open(path, "rb") as file: self.pictures[name] = base64.b64encode(file.read()).decode()
        total += len(self.pictures[name])
      while total > most:  # a request holds 32 MB. The oldest go 10 MB at once, so the cache is lost seldom
        for old in [*self.pictures]:
          if total <= most - (10 << 20): break
          total -= len(self.pictures.pop(old))
          self.left[old] = "a request holds only the newest"

  def warm(self):
    """The newest reply on this past that the maker still has in its cache."""
    return next((load(place) for place in reversed(self.places) if self.stays(place)), {})

  def stays(self, place): return time.time() - touched(place) < (self.maker.KEEPS or 3600)

  def waits(self):
    """Of agents that begin alike and find nothing in the cache, one writes what they share, and the others ask once it was heard. Nobody waits while no answer comes."""
    waited = False
    while self.shared and not self.warm():
      if self.stays(self.shared): break
      os.makedirs(os.path.dirname(self.shared), mode=0o700, exist_ok=True)
      self.first = open(self.shared + ".first", "a")
      try: return fcntl.flock(self.first, fcntl.LOCK_EX | fcntl.LOCK_NB)
      except BlockingIOError: self.first = None
      if time.time() > self.since + self.settings["quiet"] or os.path.exists(stands("down", self.way.service)): return
      waited = True
      time.sleep(0.2)
    return waited

  def shares(self):
    """It was heard, so what the others share with it stands in the cache from the moment of this ask on."""
    for place in filter(None, (self.start, self.shared)):
      with changes(place, {}) as kept: kept.update({"model": self.used.get("model"), **kept, "account": self.account.name})
      os.utime(place, (self.read, self.read))
    if self.first: self.first.close()

  def missed(self):
    """Words for a past that its maker should hold and did not find: the same account, model and effort, the same bytes, and in time."""
    n = len(self.turns) - 1
    kept = self.before(n, *getattr(self, "context", ())) if n and self.maker.KEEPS and self.stays(self.places[n - 1]) else {}
    lost = kept.get("held", 0) - self.used.get("read", 0)
    if lost < 10000 or [kept[word] for word in ("account", "model", "effort")] != [self.account.name, self.used.get("model"), self.effort]: return ""
    return "%s had lost %s tokens of this past before their time, for no cause that furb knows, and they are paid once more" % (self.account.name, format(lost, ","))

  def before(self, n, *more):
    """What the model thought before its words in turn n. It holds only behind the same images. `by` is the account that thought it, and `account` the one that has this past in its cache by now."""
    kept = load(self.places[n - 1]) if n and "thought" not in self.way.without else {}
    return kept if kept.get("beside") == self.beside(n, *more) and ("others" not in self.way.without or kept.get("by") == self.account.name) else {}

  def marks(self):
    """Behind which pieces a maker marks the past for its cache, as (turn, piece): the end, the turn before, and the last of the rows `first` in front. A mark finds what was marked up to 20 pieces before it, and lets that live on: so many images in one turn lose no past, and what copies, new agents and a past that was cut begin with is written once, also when a cut brings more of these rows to the front. Its system text a maker marks itself."""
    end = len(self.turns) - 1
    return [(end, -1), *[(end - 1, -1)] * bool(end), *[(0, self.leads - 1)] * bool(self.start)]

  def beside(self, n, *more):
    return digest([name for name in named_in(self.turns[:n]) if name in self.pictures], *more)

  def pieces(self, rows):
    """What the model reads, as Python and (kind, base64) of each image, right behind the row that names it first: a maker asks once for each row. Each row `first` in front is a piece, where a mark can stand."""
    text, first = "", self.leads * (rows is self.turns[0][1])
    for at, (_, code) in enumerate(rows):
      names = dict.fromkeys(IMAGE.findall(code))
      shows = [one for one in names if one in self.pictures and one not in self.shown]
      text += "\n" * bool(at) + code + "".join("\n# You do not see %s: %s" % (one, self.left[one]) for one in names if one in self.left)
      if shows or at < first or at + 1 == len(rows):
        yield text
        text = ""
      for one in shows:
        self.shown.add(one)
        data = self.pictures[one]
        yield {"iVBO": "png", "/9j/": "jpeg", "R0lG": "gif", "UklG": "webp"}.get(data[:4], "png"), data

  def unsees(self, why):
    """Whether an image was refused. The last ones go no more to this model, since it took those before. After one more refusal none goes."""
    names = [name for name in named_in(self.turns[-1:]) if name in self.pictures] or [*self.pictures]
    if not names or not re.search("image", why, re.I): return False
    self.way.unseen.update(dict.fromkeys(names, why))
    with changes(self.blind, {}) as known: known.update(self.way.unseen)
    tells("%s does not see %s: %s" % (self.name, ", ".join(names), why))
    return True

  def cost(self):
    """The line `used`."""
    one, known, used = listed(self.way.service).get(self.name) or {}, self.account.known(), dict(dict.fromkeys(("read", "written", "new", "out"), 0), **self.used)
    was, price, tokens = one.get("model"), one.get("price"), [used["new"], used["out"], used["read"], used["written"]]
    usd = used.pop("usd", None)
    if usd is None and price and None not in price: usd = (sum(map(lambda a, b: a * b, price, tokens)) + self.kept * price[0]) / 1e6
    who = known.get("who")
    keeps = self.maker.KEEPS
    return dict(used, kept=round(self.kept), lasts=round(self.read + keeps + (keeps - 50) * self.settings["keep"] - time.time()) if keeps else None, usd=usd, plan="key" not in self.account.given and (self.maker is not openai or self.way.service == "local") and not known.get("billed"),
      by=self.account.name + (" (%s)" % who if who else ""), model=used.get("model") or self.name, was=was if used.get("model", was) != was else None, reads=used.get("reads") or one.get("reads"), limits=known.get("limits") or {})


class Program:
  """The reply by whole lines, with no fence around it. It is over before what a model can only make up: results come from the world alone, and furb has no tools."""
  def __init__(self): self.text, self.rest, self.words, self.fenced, self.begun, self.over = "", "", [], False, False, ""

  def add(self, words, last=False):
    self.rest += words
    while not self.over and ("\n" in self.rest or last and self.rest):
      line, _, self.rest = self.rest.partition("\n")
      self.line(line + "\n")
    if last and self.words and not self.begun and not self.over:  # with no program behind them they are its answer
      said, self.words = "\n".join(self.words), []
      self.line("say(%r)\n" % said)

  def quotes(self):
    """Whether the next line stands in a long text of the program."""
    try: return not [*tokenize.generate_tokens(io.StringIO(self.text).readline)]  # an older ast takes no new syntax
    except (tokenize.TokenError, SyntaxError) as no: return re.search("line string|triple", str(no))

  def line(self, line):
    if not self.begun:
      if line.startswith("```"): self.fenced = True
      if line.startswith("```") or not line.strip(): return
      if said := PROSE.match(line):
        self.words.append(said[0].strip())
        line = line[said.end():]
        if not line: return
      self.begun = line[0] != "#"
      line = re.sub(r"^\s*(?=[=,])", "_ ", line)  # Haiku began 1 of 24 programs with `= await read(..)`
      if self.begun: line = "".join("# %s\n" % one for one in self.words) + line
    found, fence = MADE_UP.match(line), self.fenced and line.strip() == "```"
    if (found or fence) and not self.quotes():
      self.over = "fence" if fence else "made up"
      if fence: return
      line = "raise Refused('You have no tools: write Python, such as await bash(command)')\n" if found[1] else "# furb ended this reply here: results come from the world alone\n" if self.text else "raise Refused('This reply began with a result, which the world alone gives: write a program')\n"
    self.text += line
    say(text=line)
    if self.text.count("\n") % 40 == 0 and re.search(r"(.{20,400}?)\1{15}\Z", self.text[-7000:], re.S):
      self.over = "loop"
      raise Fault("cut", "the reply wrote the same again and again")


def here():
  """The address by which this machine reaches others, or "" with no network, and when a person pressed /ask_again. It sends nothing."""
  with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as one:
    try: at = one.connect(("192.0.2.1", 9)) or one.getsockname()[0]
    except OSError: at = ""
  return at, touched(stands("again"))


def patient(t):
  """Each line that comes. A service that sends nothing for long is told. While signs of life come the model thinks, which each window says by itself. It is a fault once nothing at all came for `stall`, or no word for six times as long, since a thought that nobody shows looks the same. A silent link is dead too once here() says something else."""
  box, told, quiet, stall = queue.Queue(), False, t.settings["quiet"], t.settings["stall"]

  def pump():
    try:
      t.shown = set()  # what is read again to keep it names each image anew
      for line in t.maker.begin(t): box.put(line)
      box.put(None)
    except Exception as no: box.put(no)
  threading.Thread(target=pump, daemon=True).start()
  came = t.spoke = time.time()
  t.stall = stall
  try:
    while True:
      end = min(came + t.stall, t.spoke + 6 * stall)
      if time.time() >= came + quiet: told = not tells("No word from %s for %d seconds. /ask_again" % (t.account.name, quiet), end, turn=True)
      elif told: told = tells("")
      try: line = box.get(timeout=max(0.01, min(0.2 if told else 1, end - time.time())))
      except queue.Empty:
        if time.time() >= end or told and here() != t.at: raise Fault("hangs", "no word for %d seconds" % (time.time() - t.spoke))
        continue
      came = time.time()
      if line is None: return
      if isinstance(line, Exception): raise line
      if line.startswith(b"{"): yield line
  finally: t.stop()


def listen(t, program):
  """Say one reply as it comes, or raise why it did not."""
  ended, over, down = False, threading.Event(), stands("down", t.way.service)

  def ends():
    tidy(lambda: save(t.places[-1], {"account": t.account.name, "by": t.account.name, "model": t.used.get("model"), "effort": t.effort, "held": sum(t.used.get(word, 0) for word in ("read", "written", "new")), "thought": t.thought, "beside": t.beside(len(t.turns), *getattr(t, "context", ()))}), lambda: os.utime(t.places[-1], (t.read, t.read)))
    say(used=t.cost())
    t.kept = 0  # it is told, so the next reply tells only what comes from here on
    say(done="")
    threading.Timer(5, t.stop).start()  # only its last words are still to come
  try:
    for line in patient(t):
      try: event = json.loads(line)
      except ValueError: raise Fault("cut", "a line of the reply came torn")
      for what, value in t.maker.hear(t, event):
        t.spoke = time.time()
        if ended: break
        if what == "text":
          tells("")
          t.stall = min(t.stall, 2 * t.settings["quiet"])  # of 11,206 replies none was silent here for over 30 s
          program.add(value)
        elif what == "thinks": say(thinks=value)
        elif what == "thought": t.thought.append(value)
        elif what == "used":
          t.used.update(value)
          say(used=t.cost())
          if not t.heard:
            t.heard, missed = True, t.missed()
            tidy(lambda: t.account.answers(t.since), lambda: os.path.exists(down) and os.remove(down), t.shares)
            tells(missed, **{"turn": True} if missed else {})  # with "" the wait is over, and what the accounts said is looked at anew
            if t.maker.KEEPS and t.settings["keep"]: threading.Thread(target=keeps, args=(t, None, over), daemon=True).start()
        elif what == "end": program.add("", last=True)
        if what == "end" or program.over == "made up":
          ended = True
          over.set()
          ends()
      if program.over == "made up": return
    if not ended: raise Fault("cut", "%s left before the end" % t.account.name)
  except Exception:
    if not ended: raise
  finally:
    over.set()
    if t.first: t.first.close()


def keeps(t, left, over):
  """Read the past again just before its maker lets go of it: while a reply is written, and `left` times after it, until the agent asks anew. To write it again costs over ten times as much."""
  agent = stands("agents", t.agent)
  while left != 0:
    while True:  # it looks before each read, also when the last one took longer than the time between them
      if over.is_set() or load(agent).get("ask") != START: return
      if time.time() >= t.read + t.maker.KEEPS - 50: break
      time.sleep(min(1, t.maker.KEEPS / 50))
    if time.time() > t.read + t.maker.KEEPS: return  # the machine slept
    left, again, at = left and left - 1, copy.copy(t), time.time()
    try: used = next(value for line in patient(again) for what, value in t.maker.hear(again, json.loads(line)) if what == "used")
    except (StopIteration, ValueError, Fault, *LOST) as no: return print("note: the past was not kept: %s" % no, file=sys.stderr)
    price = (listed(t.way.service).get(t.name) or {}).get("price") or [1, 5, 0.1, 1.25]
    weight = sum(used.get(word, 0) * price[at_] for word, at_ in (("new", 0), ("read", 2), ("written", 3))) / price[0]
    t.read, t.kept = at, t.kept + weight
    if left is not None:  # the next reply tells what this cost
      tidy(lambda: os.utime(t.places[-1], (at, at)))
      with changes(agent, {}) as known: known.update({"kept": t.kept} if known.get("ask") == START else {})


SAID = [{"waits": "", "until": None}]

def tells(why, until=None, **more):
  """Say why nothing comes, unless that was the last word."""
  line = dict(waits=why, until=until, **more)
  if SAID[0] != line: say(**line)
  SAID[0] = line


def wait(why, until, sooner, **more):
  """Say it, then wait, by the clock of the wall, which also passes while the machine sleeps."""
  tells(why, until, **more)
  while not sooner():
    if not os.path.exists("ask.json"): sys.exit()  # nobody reads this any more
    time.sleep(0.5)


def helps(account, why):
  """What a person can do when nothing but he brings it back, as a command that he presses."""
  return "/kits" if why.startswith("the kit ") else "/model" if re.search("has no effort|no model|selected model|tokens there", why) else "/login %s %s" % (account.of, account.name)


def pick(all_, settings, ask, soonest):
  """The first model that can answer, there the account that has this past in its cache, else the one of the list, or the one whose rest is lost first, and last where nobody is signed in. One at its limit is tried each half hour, and after `soonest` while nothing else answers."""
  cold = lambda way: way.account.name != warm.get(way.model)
  listing, warm = settings["order"] == "list", {way.model: Try(ask, way).warm().get("account") for way in {way.model: way for way in all_}.values()} if len(all_) > 1 else {}
  for pause in 1800, soonest:
    able = [way for way in all_ if way.account.ready(way.name, pause)]
    for way in sorted(able, key=lambda way: (way.rank, cold(way) and way.account.lacks(way.name), not listing and ("key" in way.account.given, cold(way)), 0 if listing else way.account.lost())):
      if way.account.takes(way.name, pause): return way


def main():
  with open("ask.json") as file: ask = json.load(file)
  settings, agent = ask["settings"], stands("agents", ask["agent"])
  brings(settings)
  with changes(agent, {}) as known: kept, known["ask"] = known.pop("kept", 0), START
  all_, tries, before, lost, soonest = [*ways([ask["model"], *settings["fallback"]], settings)], 0, None, "", 10  # a person who lifted a limit says something, and that begins a new reply
  while True:
    way, soonest = pick(all_, settings, ask, soonest), 60
    if not way:
      # With no `until` he has to act, so the command stands first, and the reason of the maker last, where a narrow row cuts.
      till = lambda: [one.account.ends(one.name) for one in all_]
      were = till()
      ends, whys, does = [end for end in were if end > time.time()], {}, "/login" if named(ask["model"])[1] else "/kits"
      for one in reversed(all_):
        why = one.account.out[2] or one.account.known().get("why") or "nobody is signed in"
        his, why = "" if one.account.ends(one.name) > time.time() else helps(one.account, why), re.sub(r"[.,]? /login( [\w.-]+){0,2}$", "", why)
        whys[one.account.name], does = "%s: %s%s" % (one.account.name, why, ", " + his if his and ends else ""), his or does
      why = "; ".join(reversed(whys.values())) or "No %s answers for %s" % ("account" if named(ask["model"])[1] else "kit that is on", ask["model"])
      wait(why if ends else "%s. %s" % (does, why), min(ends, default=None), lambda: till() != were or any(one.account.ready(one.name, 60) for one in all_), **{"down": round(min(ends) / 600) * 600} if ends else {})
      lost = ""
      continue
    program, t = Program(), Try(ask, way)
    t.at = here()
    try:
      if t.waits(): continue  # its past is in the cache now, of the account that asked first
      if lost and before is not way: tells("%s goes on with %s. %s: %s" % (way.account.name, way.model, before.account.name, lost), turn=True)
      before, t.kept = way, kept
      efforts = (listed(way.service).get(way.name) or {}).get("efforts")
      if way.effort and efforts and way.effort not in efforts: raise Fault("person", "%s has no effort %s. There are: %s" % (way.name, way.effort, ", ".join(efforts)))
      with seat(way.account): listen(t, program)
      tidy(lambda: t.maker.tends(t), sweep, lambda: t.maker.KEEPS and keeps(t, settings["keep"], threading.Event()))
      return
    except urllib.error.HTTPError as answer:
      no = t.maker.refuses(t, answer.code, answer.read().decode(errors="replace"), answer.headers)
      if no is None: continue  # it is asked in another way at once
    except Fault as fault: no = fault
    except LOST as fault: no = far(way.account.name, fault)
    if no.kind == "again" or no.kind in ("refused", "person") and not program.text and t.unsees(str(no)): continue
    if no.kind not in ("limit", "person", "shut") or way.account.fails(no, way.name): lost = str(no)
    if program.text or no.kind in FINAL:
      others = [one for one in all_ if one.rank > way.rank]
      if no.kind == "refused" and not program.text and others:  # these words would be stopped again, so a model that he named replies once
        all_ = others
        continue
      say(used=t.cost())
      return say(done="%s: %s" % (no.kind if no.kind in FINAL else "cut", no))
    if no.kind in ("limit", "person", "shut"): continue
    tries += 1
    until, path = time.time() + min(60, 2 ** tries), stands("down", way.service)
    known = load(path)
    since = known["since"] if time.time() - known.get("last", 0) < 900 else t.since  # one moment for all that this host leaves alone
    tidy(lambda: save(path, {"since": since, "last": time.time()}))
    gone = "No network to " + way.service if no.kind == "no network" else "No reply from " + way.account.name
    if here() == t.at: wait("%s since %s: %s. /ask_again" % (gone, CLOCK(since), str(no).rstrip(".")), until, lambda: time.time() >= until or here() != t.at, down=round(since))
    if here() != t.at: tells("")


def sweep():
  """Once a day, what no reply used for a month goes."""
  mark = os.path.join(HOME, "swept.json")
  if time.time() - touched(mark) < 86400: return
  save(mark, {})
  for folder in "said", "agents":
    for one in os.scandir(os.path.join(HOME, folder)):
      if time.time() - touched(one.path) > 30 * 86400: tidy(lambda: os.remove(one.path))


def models():
  """Print which models there are, who would answer for each, and what is known of each account."""
  settings, told, rows = json.load(sys.stdin)["settings"], {}, []
  brings(settings)

  def look(service):
    own, all_ = accounts(service, settings), {}
    for account in own:
      try: all_.update(maker(service).models(account, settings))
      except (Fault, ValueError, KeyError, *LOST) as no: account.out = 1, time.time(), str(no if isinstance(no, Fault) else far(account.name, no))
    if settings["order"] != "list": own.sort(key=Account.lost)
    down = load(stands("down", service))
    down = "no reply since %s" % CLOCK(down["since"]) if time.time() - down.get("last", 0) < 90 else None
    for account in own:
      known, end = account.known(), account.ends("")
      limits = {name: [share, until] if (until or end) > time.time() else [0, None] for name, (share, until) in (known.get("limits") or {}).items()}
      if account.free(): limits["free reset"] = 0, min(account.free())
      no = known.get("no") or ""
      if no and not re.search(r"(^| )/[a-z]", no): no = "%s. %s" % (no.rstrip("."), helps(account, no))
      rows.append({"name": account.name, "of": service, "who": known.get("who"), "why": account.out[2] or max(end, known.get("shut", 0)) > time.time() and known.get("why") or no or down, "until": end if end > time.time() else None, "limits": limits})
    for name, one in (all_ or listed(service)).items():
      full = name if bare(service) else "%s/%s" % (service, name)
      if named(full)[0] != service: continue  # a name that only another furb knows: nothing here could ask it
      able = [account for account in own if account.ready(name, 1e9)]
      told[full] = {"efforts": one.get("efforts") or [], "takes": one.get("takes"), "reads": one.get("reads"), "model": one.get("model"), "by": able[0].name if able else None, "why": None if able else "; ".join(account.out[2] or account.known().get("why") or "" for account in own)}
  services = [*dict.fromkeys([*BROUGHT, "codex", *(one.get("of", one["name"]) for one in settings["accounts"]), *openai.here()])]
  work = [threading.Thread(target=look, args=(service,), daemon=True) for service in services]
  for one in work: one.start()
  until = time.time() + 15
  for one in work: one.join(max(0, until - time.time()))
  told = {name: told[name] for name in sorted(told, key=lambda name: services.index(named(name)[0]))}  # each agent begins with this list: another order would cost the cache
  able = [name for name in told if told[name]["by"]]
  serve = [maker(service) for service in services if any(named(name)[0] == service for name in able)]
  says = lambda word, *of: next(filter(None, (getattr(one, word, lambda *_: "")(*of) for one in serve)), None)
  first = says("first") or next((name for name in able if named(name)[0] in ("codex", "chatgpt", "local")), None)
  cheap = says("cheap", able) or first
  say(first=first, names={"cheap": cheap} if cheap else {}, models=told, accounts=sorted(rows, key=lambda row: services.index(row["of"])))


def login(service, name=""):
  """Sign in, or take a key, and say what the settings have to hold from then on."""
  settings = json.loads(sys.stdin.readline())["settings"]
  brings(settings)
  own, others = [dict(one.given, of=service) for one in accounts(service, settings)], [one for one in settings["accounts"] if one.get("of", one["name"]) != service]
  name = name or (own[0]["name"] if own else service)
  known = next((one for one in own if one["name"] == name), {"name": name, "of": service})
  try:
    given = maker(service).login(name, Account(service, known), settings)
    if maker(service) is openai: openai.looks(Account(service, given), settings)  # a key that is refused is no sign-in
  except (Fault, *LOST) as no:
    if getattr(no, "code", 0) != 404: return say(done=str(no if isinstance(no, Fault) else far(service, no)))
  own = [given if one is known else one for one in own] if known in own else own + [given]
  if own + others != settings["accounts"]: say(set={"accounts": own + others})
  with Account(service, given).changes() as kept: kept.update(signed=time.time(), full={}, shut=0, why="", no="")
  say(done="", says="%s is signed in" % name)


if __name__ == "__main__": {"models": models, "login": login}[sys.argv[1]](*sys.argv[2:]) if sys.argv[1:] else main()
