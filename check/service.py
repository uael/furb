"""The service of a model, as the stories of the way `wire` meet it. It answers what a play intends, and counts what is read from its
cache, written into it and paid in full by the rules of Anthropic. So a story says what a person does, what the service answers and what
time goes by, and is red once furb pays twice for a past that the service still held.

  service first second        the accounts that there are, in his order. `service full first 2 h` and `service free first` change one
  answers INTENTION           the next answer: run COMMAND, says TEXT, begins NAME: BRIEF, copies NAME: BRIEF, returns TEXT, shorter TEXT.
                              ` + ` makes several together, ` then ` one after the other. `cut` or `slow 40 s` before one breaks it off or holds it
                              open, `busy` stands alone
  fills                       a command brings main 2,000 rows, and it says so
  passes 20 min               the clock moves for furb, its programs and this service, and nobody waits
  grows                       since the last look each request began with all of the one before it, and the service read that again
  anew 2 because rest, account   so many wrote their past again, for these reasons: account, rest, shorter, system, model, changed, lost,
                              or late, when what should keep it warm came after its end
  spends read 95 of 100       what was read, as a share. `spends at most 90000` counts the input by its price, with 1 for a plain token, and `spends 1 request` the asks of each kind

A maker asks it by steps() of kits/providers/check.py, with all that it sends, one after the other: {"system": TEXT}, {"text": TEXT or
[KIND, BASE64]} and {"wrote": TEXT, "thought": [{"thought": WORDS}]}, each with a `cache_control` where it marks the cache. Each request is
a line of the file `asked` in the folder of the play."""
import base64, contextlib, fcntl, hashlib, json, os, pathlib, re, struct, subprocess, sys, time

# https://platform.claude.com/docs/en/build-with-claude/prompt-caching holds each of these, for Opus and Sonnet 5.6.
LIFE = 300              # seconds from the start of the request that wrote or read it last
BACK = 20               # so many blocks a mark looks back for what an earlier request wrote at one of its own marks
MARKS = 4               # one more is refused
LEAST = 512             # tokens before a mark counts
WRITES, READS = 1.25, 0.05


def digest(*of): return hashlib.sha256(json.dumps(of).encode()).hexdigest()[:16]


def weighs(role, said):
  """Its tokens, near enough: a third of its bytes, and an image by its size."""
  if role == "thought": return int(said.split()[3])
  if isinstance(said, str): return len(said.encode()) // 3 + 1
  wide, high = struct.unpack(">II", base64.b64decode(said[1][:64])[16:24])
  return min(4784, wide * high // 750)


@contextlib.contextmanager
def held(folder, name):
  """What stands there, to change while nobody else looks."""
  with open(folder / "lock", "a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    path = folder / name
    value = json.loads(path.read_text()) if path.exists() else {}
    yield value
    (part := folder / f"{name}.part").write_text(json.dumps(value))
    part.rename(path)  # furb ends what keeps the cache warm at any moment, also at this one


def parts(asked):
  """Each block with who said it, and whether it is marked."""
  for block in asked:
    mark = "cache_control" in block
    if "wrote" not in block: yield ("system", block["system"], mark) if "system" in block else ("user", block["text"], mark)
    elif block["wrote"]:
      for one in block["thought"] or (): yield "thought", one["thought"], False
      yield "assistant", block["wrote"], mark


def counts(cache, one, asked):
  """What of a request comes from the cache, by its marks and those before it. It gives where the whole ends, and what stays in the cache."""
  link, chain, sums, each, marks, bare, heads, before = digest(one["who"], one["model"]), [], [0], [], [], [], [], "system"
  for role, said, mark in parts(asked):
    if before == "system" != role: link = digest(link, one["effort"])  # another effort leaves the system text in the cache, and none of the messages
    before = role
    if role == "thought" and said.split()[:3] != [one["who"], one["model"], link]:  # https://platform.claude.com/docs/en/build-with-claude/preserved-thinking/prefix-checks
      one["dropped"] += 1
      continue
    link = digest(link, role, said)
    each.append(weighs(role, said))
    chain.append(link)
    bare.append(digest(role, said))
    heads.append(f"{role} {said[:70]!r}")
    sums.append(sums[-1] + each[-1])
    if mark and sums[-1] >= LEAST: marks.append(len(chain))
  alive = lambda at: (was := cache.get(chain[at - 1])) and was["ready"] <= one["at"] < was["until"]  # it can be read once the reply of who writes it began
  hit = next((at for mark in reversed(marks) for at in range(mark, max(0, mark - BACK), -1) if alive(at)), 0)
  read, upto = sums[hit], sums[max([hit, *marks])]
  one.update(read=read, written=upto - read, plain=sums[-1] - upto, total=sums[-1], weight=round(read * READS + (upto - read) * WRITES + sums[-1] - upto), until=one["at"] + LIFE, each=each, bare=bare, heads=heads)
  return link, {chain[at - 1] for at in (*marks, hit) if at}


def steps(folder, who, asked, model, effort, agent):
  """The next answer of this account, in the steps of kits/providers/check.py. What was read and written comes before the first one."""
  folder = pathlib.Path(folder)
  fcntl.flock(first := open(folder / "open", "a"), fcntl.LOCK_SH)  # until its first word came, since a clock that jumps there makes its link look dead
  one = {"at": time.time(), "agent": agent, "who": who, "model": model, "effort": effort, "dropped": 0}

  def note(kind, **more):
    with open(folder / "asked", "a") as file: file.write(json.dumps({**one, "kind": kind, **more}) + "\n")
  if sum("cache_control" in block for block in asked) > MARKS:
    note("refused")
    return (yield "status", 400, "A maximum of 4 blocks with cache_control may be provided. Found 5.")
  with held(folder, "accounts") as accounts: until = accounts.get(who, 0)
  if until > time.time():
    note("full")
    return (yield "limit", until, False)
  with held(folder, "cache") as cache: end, stays = counts(cache, one, asked)
  whole = digest(end)
  with held(folder, "answered") as answered: again = whole in answered
  took = "" if again else next((text for path in sorted(folder.glob("answer[0-9]*")) if (text := takes(path))), "")
  fault, slow, text = json.loads(took or '["", 0, "pass\\n"]')
  if fault == "busy":
    note("busy")
    return (yield "status", 529, "overloaded")
  ready = time.time() + 0.2  # what this request marks can be read once the reply begins. It is told behind that, since `passes` then moves the clock at once
  with held(folder, "cache") as cache:
    for at in stays: cache[at] = {"ready": min(cache.get(at, {}).get("ready", ready), ready), "until": max(cache.get(at, {}).get("until", 0), one["until"])}
  note("kept" if again else "reply", more=not took and not again)
  time.sleep(0.2)
  yield "begins", one["read"], one["written"], one["plain"]
  first.close()
  yield "thinks", f"{who} {model} {end} 300"
  begun, lines = time.time(), text.splitlines(True)
  if fault == "cut": lines[-1] = lines[-1][:len(lines[-1]) // 2]
  for n, line in enumerate(lines):
    yield "text", line
    while not n and time.time() < begun + slow:
      yield "stray", ""  # who writes slowly gives signs of life, and one that is silent is dead after a minute
      time.sleep(0.05)
  if fault == "cut": return
  with held(folder, "answered") as answered: answered[whole] = 1
  yield "end", ""
  yield "told", ""  # a line behind the end, which ends or begins nothing


def takes(path):
  """What stands in this answer, for the one that takes it first."""
  with contextlib.suppress(FileNotFoundError):
    path.rename(mine := path.with_name(f"took{os.getpid()}"))
    return mine.read_text()


def writes(intention):
  """What a model of furb writes for it. Another harness has its own, and nothing else here knows whose it is."""
  if " then " in intention: return "".join(map(writes, intention.split(" then ")))
  if " + " in intention:
    those = [writes(one).strip() for one in intention.split(" + ")]
    side = "await asyncio.gather(%s)" % ", ".join(re.sub(r"^print\((.*)\)$", r"\1", one).removeprefix("await ") for one in those)
    return f"print({side})\n" if those[0].startswith("print(") else side + "\n"
  (what, _, rest), said = intention.partition(" "), lambda text: json.dumps(text.replace("\\n", "\n"), ensure_ascii=False)
  name, _, words = rest.partition(": ")
  match what:
    case "run": return f"await bash({said(rest)}, show=span())\n"
    case "says": return f"say({said(rest)})\n"
    case "begins": return f"print(await ask(str, {said(words)}, await start_agent({said(name)})))\n"
    case "copies": return f"print(await ask(str, {said(words)}, await fork({said(name)})))\n"
    case "returns": return f"answer({said(rest)}, [*asks][-1])\n"
    case "shorter" if name == "all": return f"answer('keep: ' + ' '.join(dict.fromkeys(t[0].split()[-1] for t in transcript[::-1])) + chr(10) + {said(words)}, [*asks][-1])\n"
    case "shorter": return f"answer({said('keep:' + chr(10) + rest)}, [*asks][-1])\n"
  raise SystemExit(f"no model intends this: {intention}")


class Service:
  """What a play says to it, and what it says to a play: each step gives why it is red, or nothing."""
  writes = staticmethod(writes)
  maker, model = "quill", "quill-large/high"  # the check.py of another maker names its own
  sets = staticmethod(lambda folder: f'[kits.maker]\nfrom = "{pathlib.Path(__file__).resolve().with_name("maker")}"\nplays = "{folder}"\n')

  def __init__(self, world):
    self.world, self.folder, self.said, self.seen, self.looked, self.skipped = world, world.at / "s", 0, 0, False, 0
    self.folder.mkdir()
    (self.folder / "service.py").symlink_to(pathlib.Path(__file__).resolve())
    (self.folder / "skipped").write_bytes(struct.pack("d", 0))
    clock = self.folder / ("clock.dylib" if sys.platform == "darwin" else "clock.so")
    subprocess.run(["cc", "-O1", "-shared", "-fPIC", *["-arch", "arm64", "-arch", "arm64e"] * (os.uname().machine == "arm64"), "-o", clock, pathlib.Path(__file__).with_name("clock.c")], check=True)  # the programs of a Mac are arm64e
    world.env.update(loads := {"SKIPPED": str(self.folder / "skipped"), "DYLD_INSERT_LIBRARIES" if sys.platform == "darwin" else "LD_PRELOAD": str(clock)})
    (world.at / "python3").write_text("#!/bin/sh\n" + "".join(f"export {name}='{value}'\n" for name, value in loads.items()) + f"exec '{sys.executable}' \"$@\"\n")  # that of a Mac takes no library
    (world.at / "python3").chmod(0o755)
    (world.at / "u/.profile").write_text(f"PATH='{world.env['PATH']}'\n")  # else the login shell puts the folders of the system before it

  def service(self, words):
    what, *rest = words.split()
    if what in ("full", "free"):
      with held(self.folder, "accounts") as accounts: accounts[rest[0]] = time.time() + self.skipped + self.seconds(" ".join(rest[1:])) if what == "full" else 0
      return
    for name in (what, *rest): (self.folder / f"{name}.token").write_text(name)
    self.knows(what, *rest)

  def knows(self, *names):
    (self.world.home / "furb.toml").write_text(f'model = "{self.model}"\n{self.sets(self.folder)}' + "".join(f'[[kits.providers.accounts]]\nname = "{name}"\nof = "{self.maker}"\ntoken = {{ file = "{self.folder}/{name}.token" }}\n' for name in names))

  def answers(self, words):
    if self.looked: self.seen, self.looked = len(self.asked()), False
    slow, fault = re.match(r"slow (\d+ \w+) ", words), re.match(r"(cut) |(busy)$", words)
    text = words[len(slow[0]):] if slow else words[4:] if fault and fault[1] else words
    self.said += 1
    part = self.folder / "part"
    part.write_text(json.dumps([fault[0].strip() if fault else "", self.seconds(slow[1]) if slow else 0, "pass\n" if fault and fault[2] else self.writes(text)]))
    part.rename(self.folder / f"answer{self.said:03}")

  def seconds(self, words): return int(words.split()[0]) * {"s": 1, "m": 60, "h": 3600, "d": 86400}[words.split()[1][0]]

  def passes(self, words):
    """From one moment to the next at which furb has to act: shortly before the service lets go of what it holds for an agent, furb has real time to ask again, however full the machine is. The daemon wakes by a look at its socket."""
    left, tried, heard = self.seconds(words), set(), -1
    while left > 0:
      if heard != (heard := sum(one["kind"] == "reply" for one in self.asked())): subprocess.run(["sleep", "1.5"])  # what kept the ask before this one warm looks once a second whether a newer one came, and what a reply did, as a cut, ends what kept it. A program of its own is as late as that one on a full machine
      now, ends = time.time() + self.skipped, self.ends()
      at = min((until - 25 for until in ends.values() if until - 25 > now and until not in tried), default=now + 300)
      by = min(left, max(1, at - now))
      left, self.skipped = left - by, self.skipped + by
      with open(self.folder / "open", "a") as first, open(self.folder / "skipped", "r+b") as file:
        fcntl.flock(first, fcntl.LOCK_EX)
        file.write(struct.pack("d", self.skipped))
      due = {agent: end for agent, end in ends.items() if at <= end - 25 <= now + by}
      tried, until = tried | {*due.values()}, time.time() + (15 if due else 0.4)
      while time.time() < until and (not due or any(self.ends().get(agent) == end for agent, end in due.items())):
        self.world.serves()
        time.sleep(0.2)

  def ends(self):
    """When the service lets go of what each agent asked last."""
    return {one["agent"]: one["until"] for one in self.asked() if one["kind"] in ("reply", "kept")}

  def asked(self): return [json.loads(row) for row in open(self.folder / "asked") if row[-1:] == "\n"] if (self.folder / "asked").exists() else []

  def looks(self):
    """Each reply since the last look with why it was not read again, and what differs."""
    self.looked, before, those = True, {}, []
    for n, one in enumerate(self.asked()):
      was = before.get(one["agent"])
      if "bare" not in one or one["kind"] in ("full", "busy"): continue
      if n >= self.seen and one["kind"] == "reply": those.append((one, *self.why(was, one)))
      if n >= self.seen and one["kind"] == "kept" and one["read"] < 0.98 * one["total"]: those.append((one, "late", ""))
      before[one["agent"]] = one if one["kind"] == "reply" or not was else dict(was, until=one["until"]) if one["kind"] == "kept" else was
    return those

  def why(self, was, one):
    """Why it did not read what it shares with the one before, or what of that is no more there."""
    if not was: return "first", ""
    if was["who"] != one["who"]: was, one = ({**it, **{key: [value for value, head in zip(it[key], it["heads"]) if head[:7] != "thought"] for key in ("each", "bare", "heads")}} for it in (was, one))  # what one account thought, the service drops for another
    at = next((n for n, (a, b) in enumerate(zip(was["bare"], one["bare"])) if a != b), len(was["bare"]))
    differs = f"block {at} of {len(was['bare'])} was {was['heads'][at]} and is {(one['heads'][at:] or ['gone'])[0]}" if at < len(was["bare"]) else ""
    if was["model"] != one["model"] or was["effort"] != one["effort"]: return "model", ""
    if one["read"] < 0.98 * sum(was["each"][:at]) - LEAST: return "account" if was["who"] != one["who"] else "rest" if one["at"] >= was["until"] else "lost", differs
    return "system" if differs and was["heads"][at][:6] == "system" else "shorter" if differs and one["total"] < 0.8 * was["total"] else "changed" if differs else "", differs

  def told(self, those): return "\n".join(f"{one['who']:>8} {one['total']:>7} read {one['read']:>7} written {one['written']:>7} plain {one['plain']:>5} {why or 'grows'} {differs}{' MORE' * one['more']}" for one, why, differs in those)
  def grows(self, _): return self.anew("0 because")
  def anew(self, words):
    count, _, reasons = words.partition(" because")
    those = self.looks()
    got = [why for _, why, _ in those if why not in ("", "first")]
    want = [one.strip() for one in reasons.split(",") if one.strip()] * (int(count) if "," not in reasons else 1)
    if not those: return "no request came since the last look"
    if got != want: return f"{len(got)} requests wrote their past again, because {', '.join(got) or 'of nothing'}:\n{self.told(those)}"
  def spends(self, words):
    came = self.asked()[self.seen:]
    if "request" in words: return None if len(came) == int(words.split()[0]) else f"{len(came)} requests came: {', '.join(one['kind'] for one in came)}"
    those, numbers = self.looks(), [int(one) for one in re.findall(r"\d+", words)]
    read, sent, weight = (sum(one[key] for one, *_ in those) for key in ("read", "total", "weight"))
    if words.startswith("read") and read * numbers[1] < numbers[0] * sent or words.startswith("at most") and weight > numbers[0]: return f"{read} of {sent} tokens were read, by weight {weight}:\n{self.told(those)}"
