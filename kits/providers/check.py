r"""What makers do wrong, played: a stand-in for each service, and what ask.py makes of it. The check.py of a kit that brings a maker plays the same on it, once it stands in SMALL and BROUGHT.

python3 -B kits/providers/check.py [NAME ..]        each play below, or those that begin so. With --plant beside the names, or with no word, it breaks ask.py in one place after the other, and the play of that place has to see it
python3 -B kits/providers/check.py home a="SCRIPT" b=    puts such accounts of the maker in check/maker into $FURB_HOME, for a play of the whole furb. The one with the name `login` is that of this machine

A script has a line for each reply of its account, and with none left it writes say("NAME"). Behind `home` in a story `\n` ends a reply and `\\n` a line of its program. A statement runs only once the next line begins,
so what has to have run before a cut stands above one more line and a pause: `text await bash("echo x >> ran")\\none = 1\\n | pause 1 | cut`. The steps of a reply stand between ` | `:
  text CODE, thinks WORDS, words WORDS (beside a call), pause 2, told (how much is used), limit SECONDS [of that model alone], status 503 WORDS (000: nobody answers), refused, cut, torn, stray (a line that is no event)"""
import ast, base64, concurrent.futures, contextlib, fcntl, http.server, itertools, json, os, re, shutil, signal, subprocess, sys, tempfile, threading, time, urllib.parse
sys.dont_write_bytecode = True
KIT = os.path.dirname(os.path.abspath(__file__))
if __name__ == "__main__":  # a maker takes `steps` from here, also in a copy with no check/ beside it
  sys.path.insert(0, KIT + "/../../check")
  import door
  del sys.path[0]
from common import Door, load, proved, save


def row(name, text):
  """A row of the past as the engine sends it, by the very def of the kernel."""
  if name.startswith("program "): return [name, text]
  with open(KIT + "/../../crates/furb-agent/interpreter/kernel.py") as file: exec(re.search(r"(?ms)^def literal\(.*?(?=^\S)", file.read())[0], {"re": re}, made := {})
  return [name, ("%s = %s" if name in ("first", "names") else "history.append([%r, %s])") % (name, made["literal"](text))]


def texts(said):
  """Each text of the past in a request, however its maker lays it. A thought is none."""
  for one in said if isinstance(said, list) else [said]:
    for key, value in one.items() if isinstance(one, dict) and one.get("role") != "system" else ():
      if key == "arguments": yield json.loads(value)["program"]
      elif key in ("text", "wrote", "content", "input", "output") and isinstance(value, str): yield value
      elif key in ("messages", "input", "content", "output", "tool_calls", "function"): yield from texts(value)


def prose(said):
  """What of a request is no Python."""
  for text in texts(said):
    try: ast.parse(text)
    except (SyntaxError, ValueError) as no: return "no Python goes to the model (%s): %.300s" % (no, text)


MARK = re.compile(r', "cache_control": {[^}]*}')
def kept(old, new):
  """How much of an ask the one before it left in the cache: what both begin with, as far as a mark of the older one, or all when it has none."""
  parts = MARK.split(old)
  same = len(os.path.commonprefix(["".join(parts), MARK.sub("", new)]))
  return max([at for at in itertools.accumulate(map(len, parts[:-1])) if at <= same] or [0 if parts[1:] else same])


def steps(plays, who, body, *more):
  """The next reply of this account as its steps, each with its words: what was read from the cache of this model, the first of `more`, and written comes before the first one."""
  if why := prose(body): return (yield "status", 400, why)
  if os.path.exists(plays + "/service.py"):  # a story of the way `wire`: check/service.py answers, and keeps its cache by real rules and a clock that moves
    sys.path.append(plays)
    import service
    return (yield from service.steps(plays, who, body, *more))
  text, begun = json.dumps(body), False
  with open(plays + "/asked", "a+") as file:
    fcntl.flock(file, fcntl.LOCK_EX)
    file.seek(0)
    read = max((kept(json.dumps(one["body"]), text) for one in map(json.loads, file) if [one["who"], one["of"]] == [who, [*more[:1]]]), default=0) // 4
    file.write(json.dumps({"who": who, "of": more[:1], "at": time.time(), "body": body}) + "\n")
    with open(plays + "/" + who) as script: first, _, rest = script.read().partition("\n")
    with open(plays + "/" + who, "w") as script: script.write(rest)
  for step, _, words in [one.partition(" ") for one in (first or 'text say("%s")\\n' % who).split(" | ") + ["end"]]:
    if step == "pause": time.sleep(float(words))
    elif step == "cut": return
    elif step == "limit": return (yield step, time.time() + float(words.split()[0]), " " in words)
    elif step == "status": return (yield step, int(words[:3]), words[4:])
    else:
      if not begun: yield "begins", read, len(text) // 4 - read
      begun = True
      yield step, words.replace("\\n", "\n")
      if step == "refused": return


def replies(maker, *asked):
  for step, *words in steps(*asked): getattr(maker, step)(*words)


class Service(http.server.BaseHTTPRequestHandler):
  """One that speaks as OpenAI does."""
  raw = ""
  def log_message(self, *_): pass
  def handle(self):
    with contextlib.suppress(ConnectionError): super().handle()  # who asked can be gone
  def gives(self, code, value):
    self.send_response(code)
    self.end_headers()
    self.wfile.write(json.dumps(value).encode())
  def do_GET(self):
    if self.path[:6] == "/late/": time.sleep(1)
    plan = {"models": [{"slug": one, "visibility": "list", "context_window": 1000, "input_modalities": ["text"] if "terra" in one else None} for one in ("gpt-6-sol", "gpt-6-luna", "gpt-6-terra")]}
    known = {"/v1/models": dict(plan, data=[{"id": "m", "context_length": 32000, "architecture": {"input_modalities": ["image"]}}]), "/backend-api/wham/rate-limit-reset-credits": {"credits": []}, "/backend-api/codex/models": plan,
      "/api.json": {"openai": {"env": ["OPENAI_API_KEY"], "models": {"m": {"reasoning_options": [{"type": "toggle"}, {"type": "effort", "values": ["low", "max"]}]}}}}}.get(self.path.partition("?")[0].replace("/late", ""))
    if "wrong" in (self.headers["Authorization"] or ""): return self.gives(401, {"error": {"message": "no such key"}})
    self.gives(200 if known else 404, known)
  def do_POST(self):
    self.body = self.rfile.read(int(self.headers["Content-Length"]))
    if self.path not in ("/oauth/token", "/api/accounts/oauth/token", "/v1/chat/completions", "/v1/responses", "/backend-api/codex/responses"): return self.gives(404, None)
    if self.path[-6:] != "/token":
      if self.path == "/v1/responses" and not self.headers["session_id"]: return self.gives(404, None)  # its cache needs it
      self.body, plays, who = json.loads(self.body), self.plays, self.headers["chatgpt-account-id"]
      if self.path[-10:] == "/responses": self.__class__ = ChatGPT
      return replies(self, plays, who or (self.headers["Authorization"] or "Bearer a")[7:], (self.body.get("input") or self.body["messages"]) + [self.body.get("reasoning") or self.body.get("reasoning_effort"), self.body.get("tools")], self.body["model"])
    if self.path != "/oauth/token":
      asks = dict(urllib.parse.parse_qsl(self.body.decode()))
      with open(self.plays + "/traded", "a") as file: file.write(json.dumps(asks) + "\n")
      code, nonce = asks.get("code"), proved(asks.get("code_verifier", ""))
      return self.gives(200, {"access_token": "a", "refresh_token": "r2", "expires_in": 3600, "scope": "openid" + " chatgpt.tokens.use.direct" * (code != "less"), "id_token": signs({"iss": "https://auth.openai.com", "aud": asks["client_id"], "nonce": "x" if code == "other" else nonce})})
    with open(self.plays + "/renewed", "a") as file: file.write("x")
    time.sleep(1)  # so that each other one comes meanwhile
    self.gives(200, {"access_token": token("a", time.time() + 9999), "refresh_token": "r2", "expires_in": 9999})
  def tell(self, **event):
    self.wfile.write(b"data: %s\n\n" % json.dumps(event).encode())
    self.wfile.flush()
  def delta(self, delta, why=None): self.tell(model=self.body["model"], choices=[{"delta": delta, "finish_reason": why}])
  def call(self, piece): self.delta({"tool_calls": [{"index": 0, "id": "c1", "function": {"arguments": piece}}]})
  def limit(self, end, _): self.gives(429, {"error": {"type": "usage_limit_reached", "message": "The usage limit has been reached", "resets_at": end}})
  def status(self, code, why): code and self.gives(code, {"error": {"message": why}})
  def begins(self, read, new):
    self.used = read, new
    self.send_response(200)
    self.end_headers()
  def text(self, words):
    if not self.body.get("tools"): return self.words(words)
    piece = '{"program": "' * (not self.raw) + json.dumps(words)[1:-1]
    self.raw += piece
    for at in range(0, len(piece), 3): self.call(piece[at:at + 3])  # an escape comes in two parts
  def words(self, words): self.delta({"content": words})
  def thinks(self, words): self.delta({"reasoning_details": [{"type": "reasoning.text", "index": 0, "text": words, "signature": "s"}]})
  def told(self, _): pass
  def torn(self, _): self.wfile.write(b'data: {"type": "resp\n\n')
  def stray(self, _): self.wfile.write(b": still here\n\ndata: [DONE]\n\n")
  def refused(self, _): self.delta({}, "content_filter")
  def end(self, _):
    if self.raw: self.call('"}')
    self.delta({}, "stop")
    self.tell(usage={"prompt_tokens": sum(self.used), "prompt_tokens_details": {"cached_tokens": self.used[0]}, "completion_tokens": 9})


class ChatGPT(Service):
  def begins(self, *used):
    super().begins(*used)
    self.tell(type="response.created", response={"model": self.body["model"]})
  def text(self, words): self.tell(type="response.custom_tool_call_input.delta", delta=words)
  def words(self, words): self.tell(type="response.output_text.delta", delta=words)
  def thinks(self, words): self.tell(type="response.output_item.done", item={"type": "reasoning", "summary": [], "encrypted_content": words})
  def refused(self, _): self.tell(type="response.failed", response={"error": {"code": "cyber_policy", "message": "stopped"}})
  def end(self, _): self.tell(type="response.completed", response={"usage": {"input_tokens": sum(self.used), "input_tokens_details": {"cached_tokens": self.used[0], "cache_write_tokens": self.used[1] * (self.path == "/v1/responses")}, "output_tokens": 9}})


def signs(claims): return "x.%s.x" % base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")


def token(who, ends): return signs({"exp": ends, "https://api.openai.com/auth": {"chatgpt_account_id": who}})


def service(plays):
  server = Door(("127.0.0.1", 0), type("Service", (Service,), {"plays": plays}))
  threading.Thread(target=server.serve_forever, daemon=True).start()
  return "http://127.0.0.1:%d" % server.server_address[1]


SMALL = {"quill": ("quill-small", "quill-large"), "codex": ("codex/gpt-6-luna", "codex/x"), "chatgpt": ("chatgpt/gpt-6-luna", "chatgpt/x"), "desk": ("desk/m", "desk/n"), "openai": ("openai/gpt-6-luna", "openai/x")}  # by the service: a small model and another one
MAKER = os.path.join(os.path.dirname(os.path.dirname(KIT)), "check", "maker")
BROUGHT = {"quill": lambda plays: {"kit": "maker", "path": MAKER + "/quill.py", "models": ["quill*"], "settings": {"plays": plays}}}  # what furb tells of a maker that another kit brings


def home(plays, service, scripts, url=""):
  """The settings under which these accounts answer by their scripts."""
  accounts = []
  for name, script in scripts.items():
    for file, text in ((name, script), (name + ".key", name), (name + ".json", json.dumps(dict({"access": name, "client": "oaiapp_" + name} if service == "chatgpt" else {"access": token(name, time.time() + 9999), "account": name}, refresh="r", expires=(time.time() + 9999) * 1000)))):
      with open(plays + "/" + file, "w") as out: out.write(text)
    key = {"file": plays + "/" + name + ".key"}
    accounts.append(dict({"name": name, "of": service}, **{"token": key} if service in BROUGHT else {"login": {"file": plays + "/" + name + ".json"}} if service in ("codex", "chatgpt") else {"url": url + "/v1", "key": key}))
  return {"accounts": [one for one in accounts if one["name"] != "login"], "order": "list", "makers": [one(plays) for one in BROUGHT.values()]}


class World:
  """A home of its own with these accounts."""
  def __init__(self, service_, kit=KIT, folder="", **scripts):
    self.at, self.kit, self.of, self.replies = tempfile.mkdtemp(prefix="fm"), kit, service_, []
    self.known = "%s/home/providers/accounts/%s_a.json" % (self.at, self.of)
    self.url = service(self.at) if service_ not in BROUGHT else ""
    self.env = dict(os.environ, FURB_HOME=self.at + "/home", FURB_OPENAI_URL=self.url, USER="ada")
    self.settings = dict(home(self.at, service_, scripts, self.url), fallback=[], keep=0, quiet=30, stall=600, ports=[])
    for one in self.settings["makers"]: one["path"] = os.path.join(folder or os.path.dirname(one["path"]), os.path.basename(one["path"]))
    self.history = [["@ada", "Go"], ["turn", "0"]]
  def ask(self, agent="a", model="", code="", **settings):
    one = Reply(self, agent, model or SMALL[self.of][0], code, settings)
    self.replies.append(one)
    return one
  def goes_on(self, reply, *rows): self.history += [["program reply1", reply.text], *(rows or [["reply1", "129"]]), ["turn", str(len(self.history))]]
  def asked(self, who=""):
    try:
      with open(self.at + "/asked") as file: return [one for one in map(json.loads, file) if who in ("", one["who"])]
    except OSError: return []
  def runs(self, *words, said=""):
    try: got = subprocess.run([sys.executable, "-B", self.kit + "/ask.py", *words], input=json.dumps({"settings": self.settings}) + "\n" + said, env=self.env, stdout=subprocess.PIPE, encoding="utf-8", timeout=60)
    except subprocess.TimeoutExpired as no: raise AssertionError(no)
    return [json.loads(line) for line in got.stdout.splitlines()]
  def look(self, *words): return json.loads(subprocess.run([sys.executable, "-B", "-c", "import json, sys; sys.path.insert(0, %r); import look; print(json.dumps(look.account(*json.load(sys.stdin))))" % self.kit], input=json.dumps([self.settings, *words]), env=self.env, stdout=subprocess.PIPE, encoding="utf-8", timeout=60, check=True).stdout)
  def puts(self, name, text=b""):
    with open(os.path.join(self.at, name), "wb") as file: file.write(text if isinstance(text, bytes) else text.encode())
  def end(self):
    for one in self.replies:
      with contextlib.suppress(OSError): os.killpg(one.process.pid, signal.SIGKILL)  # its stand-in too, which else sleeps on
    self.shut(0o700)
    shutil.rmtree(self.at, ignore_errors=True)
  def shut(self, right=0o500):
    """A disk that takes no file more, as far as furb keeps any."""
    for folder, *_ in os.walk(self.at + "/home"): os.chmod(folder, right)


class Reply:
  def __init__(self, world, agent, model, code, settings):
    folder, self.rows = tempfile.mkdtemp(dir=world.at), []
    with open(folder + "/ask.json", "w") as file: json.dump({"agent": agent, "model": model, "system": "# Write Python.\n" * 2470, "history": [row(*one) for one in world.history], "settings": dict(world.settings, **settings), "images": world.at}, file)
    self.err = folder + "/err"
    with open(self.err, "w") as err: self.process = subprocess.Popen([sys.executable, "-B", *(["-c", "import sys; sys.path.insert(0, %r); %s" % (world.kit, code)] if code else [world.kit + "/ask.py"])], cwd=folder, env=world.env, stdout=subprocess.PIPE, stderr=err, start_new_session=True)
    threading.Thread(target=lambda: [self.rows.append(json.loads(line)) for line in self.process.stdout], daemon=True).start()
  def last(self, word): return next((row[word] for row in reversed(self.rows) if word in row), None)
  @property
  def text(self): return "".join(row.get("text", "") for row in self.rows)
  @property
  def waits(self): return " / ".join(row["waits"] for row in self.rows if row.get("waits"))
  def until(self, holds, seconds=20):
    end = time.time() + seconds + 60 * (not self.rows)  # a full machine takes long to begin a program
    while not holds(self):
      if self.rows: end = min(end, time.time() + seconds)
      if self.process.poll() and not time.sleep(0.2) and not holds(self):
        with open(self.err) as err: raise RuntimeError("the program broke: " + err.read()[-600:])
      if time.time() > end: raise AssertionError("it never came: %s" % json.dumps(self.rows)[-900:])
      time.sleep(0.02)
    return self
  def done(self, why="", seconds=20):
    self.until(lambda one: one.last("done") is not None, seconds)
    assert self.last("done").startswith(why) and bool(why) == bool(self.last("done")), "it ended by %r" % self.last("done")
    return self


PLAYS = {}
def play(*makers):
  """A play goes through each of these makers, and its worlds end with it."""
  return lambda f: PLAYS.update({f.__name__ + "." + maker: (f, maker) for maker in makers or ("quill",)}) or f

def holds(so, *more): assert so, " ".join(map(str, more))


@play("quill", "codex", "desk")
def limit(world):
  """The next account answers the same ask, says so, and serves until the limit of the first one ends. Where the order is `reset`, a past that it has in its cache then stays with it."""
  w = world(a="\n\nlimit 5", b="")
  for _ in range(2): w.goes_on(w.ask().done(), ["@ada", "On"])
  one = w.ask().done()
  holds(one.text == 'say("b")\n' and "b goes on" in one.waits and "limit" in one.waits, one.rows)
  w.goes_on(one, ["@ada", "On"])
  holds(w.ask().done().text == 'say("b")\n' and len(w.asked("a")) == 3, "a was asked at its limit")
  time.sleep(5)
  holds(w.ask(order="reset").done().text == 'say("b")\n', "the past left the cache that it was in")
  holds(w.ask().done().text == 'say("a")\n', "a did not come back")


@play()
def middle(world):
  """A limit or the end of a sign-in that comes while a reply is written lets that one end, and the next goes to the next account at once."""
  for no in ("limit 3600", "status 401 invalid bearer token"):
    w = world(a="text x = 1\\n | " + no, b="")
    w.ask().until(lambda one: one.last("done") is not None)
    holds(w.ask().done().text == 'say("b")\n' and len(w.asked("a")) == 1, "a was asked again:", no, w.replies[0].rows, w.replies[-1].rows)


@play("quill", "codex", "desk")
def full(world):
  """All are at their limit: it says why for each and until when, goes on by itself, and one alone looks whether a limit was lifted."""
  w = world(a="limit 3600", b="limit 6")
  one = w.ask().until(lambda one: one.last("until"))
  holds("a: " in one.waits and "b: " in one.waits and one.last("until") < time.time() + 8, one.rows)
  one.done()
  holds(one.text == 'say("b")\n', one.text)
  w = world(a="limit 3600\npause 1 | limit 3600\nlimit 3600")
  first = w.ask("a").until(lambda one: one.last("until"))
  more = [w.ask(name).until(lambda one: one.last("until")) for name in "bcd"]
  save(w.known, dict(load(w.known), tried=0))  # a minute later
  time.sleep(1.5)
  holds(len(w.asked()) == 2, "asked: ", len(w.asked()))
  first.until(lambda _: save(w.known, {}) or all(one.last("done") is not None for one in [first, *more]))  # a limit that comes late is lifted too
  [one.done() for one in [first, *more]]


@play("quill", "codex", "desk")
def cut(world):
  """What broke off before its first line is asked again, and what ran is never written twice."""
  w = world(a='thinks x | cut\nstatus 503 overloaded\ntorn\ntext x = 1\\ny | cut')
  one = w.ask().done("cut", 30)
  holds(one.text == "x = 1\n" and len(w.asked()) == 4 and "No reply from a since" in one.waits, one.rows)
  w = world(a="status 000 no network\n\nstatus 413 x")
  one = w.ask().done()
  holds("No network to" in one.waits, "nobody hears that the network is gone:", one.rows)
  one.process.wait(20)
  holds(not w.ask().done("too long").last("used")["was"], "a try that failed names another model")


@play("quill", "codex", "desk")
def stray(world):
  """A line that is no event is left out, and the reply goes on. One that came torn held words of the program, so that try ends: see `cut`."""
  one = world(a="stray | text x = 1\\n | stray | text y = 2\\n | stray").ask().done()
  holds(one.text == "x = 1\ny = 2\n" and not one.waits, one.rows)


@play("quill", "codex", "desk")
def in_words(world):
  """A limit that a maker says in words alone sends the ask to the next account, and asks a person for nothing."""
  said = ("429 The usage limit has been reached", "400 This is over your monthly spend limit", "400 Your credit balance is too low", "429 You are out of extra usage", "429 You have hit your limit, it resets at 3pm")
  w = world(a="".join("status %s\n" % one for one in said), b="")
  for n, words in enumerate(said, 1):
    save(w.known, {})
    one = w.ask().done()
    holds(one.text == 'say("b")\n' and "/login" not in one.waits and len(w.asked("a")) == n, words, one.rows)


@play("quill", "codex", "desk")
def disk(world):
  """What comes while the disk is full comes whole and once, and a limit that no file can keep still sends the ask to the next account."""
  w = world(a="text x = 1\\n | pause 1 | told | text y = 2\\n\nlimit 3600", b="")
  one = w.ask().until(lambda one: one.text)
  w.shut()
  holds(one.done().text == "x = 1\ny = 2\n" and len(w.asked()) == 1, one.rows)
  one = w.ask().done()
  holds(one.text == 'say("b")\n' and "limit" in one.waits and len(w.asked("a")) == 2, one.rows)


@play("quill", "codex", "desk")
def down(world):
  """Of a service that answers nobody all agents name the same moment."""
  w = world(a="status 503 busy\n" * 9)
  one = w.ask("a").until(lambda one: one.last("down"))
  time.sleep(1.1)
  two = w.ask("b").until(lambda one: one.last("down"))
  holds(one.last("down") == two.last("down"), one.rows, two.rows)


@play("quill", "codex", "desk")
def hangs(world):
  """Silence is told and ends the ask, before the first line, where it is asked again, and in the middle, where what ran stays. While signs of life come the model thinks, and nobody reads that it is silent."""
  one = world(a="pause 60").ask(quiet=1, stall=2).done()
  holds("No word from a" in one.waits and one.text, one.rows)
  one = world(a="text x = 1\\ny | pause 60").ask(quiet=1, stall=2).done("cut: no word for 2 seconds")
  holds("No word from a" in one.waits and one.text == "x = 1\n", one.rows)
  lives = "stray | pause 0.9 | "
  w = world(a=lives * 3 + "text x = 1\\n | " + lives * 11 + "text y = 2\\n\n" + lives * 16)
  one = w.ask(quiet=3, stall=2).done("", 40)
  holds(not one.waits and one.text == "x = 1\ny = 2\n", "a model that thinks is called silent:", one.rows)
  holds("no word for 12 seconds" in w.ask(quiet=9, stall=2).done("", 40).waits, "it is waited for without end:", w.replies[-1].rows)


@play("quill", "codex", "desk")
def refused(world):
  """What a safety check stops, or what is too long, comes back with its reason, and a fallback model takes the one reply that was stopped."""
  w = world(a="status 400 prompt is too long: context_length_exceeded\nrefused\nrefused")
  w.ask().done("too long")
  w.ask().done("refused")
  holds(w.ask(fallback=[SMALL[w.of][1]]).done().text, "no fallback")


@play("quill", "codex", "desk")
def signed_out(world):
  """It waits with what to do, and each agent goes on once he signed in, however long it would have waited."""
  w = world(a="status 401 invalid bearer token\n" * 9)
  both = [w.ask(name, code="import common; common.min = max; import ask; ask.main()").until(lambda one: one.last("waits")) for name in "ab"]  # so it looks again in 600 seconds
  holds(all(re.match("/login %s a[.] a: ." % w.of, one.waits) for one in both), both[0].rows)
  w.puts("a")
  w.runs("login", w.of, "a", said="good\n" if w.of == "quill" else "sk-a\n") if w.of in ("quill", "desk") else save(w.known, {"signed": time.time()})  # the others sign in by a page
  for one in both: one.done()


@play("quill", "codex", "desk")
def one_out(world):
  """Where nobody is signed in to the first account that is said once, and the others come first, until he signs in. Half an hour later it is tried without a word."""
  w = world(a="status 401 invalid bearer token\n" * 4, b="")
  holds("b goes on with" in w.ask().done().waits, "nobody says why b answers")
  once, later = len(w.asked("a")), w.ask("b").done()  # a maker that renews a sign-in asks twice
  holds(not later.waits and len(w.asked("a")) == once, "it is asked again:", len(w.asked("a")), later.rows)
  save(w.known, dict(load(w.known), lacks={name: at - 1800 for name, at in load(w.known)["lacks"].items()}))
  later = w.ask("c").done()
  holds(not later.waits and len(w.asked("a")) == 2 * once and later.text == 'say("b")\n', later.rows)
  w.puts("a")
  save(w.known, dict(load(w.known), signed=time.time()))
  holds(w.ask("d").done().text == 'say("a")\n', "he signed in, and it is not asked")


@play("quill", "desk")  # the stand-in for ChatGPT renews each sign-in as that of a
def all_out(world):
  """Where nobody is signed in to any, the last word is how to sign in to the first, however often each is tried, and the work goes on once he did."""
  w = world(a="status 401 invalid bearer token\n" * 9, b="status 401 invalid bearer token\n" * 9)
  one = w.ask().until(lambda _: len(w.asked()) > 3)
  time.sleep(0.5)
  holds(one.last("waits").startswith("/login %s a. a: " % w.of) and "b: " in one.last("waits") and one.waits.count("goes on") == 1, one.rows)
  w.puts("b")
  save(w.known.replace("_a.json", "_b.json"), {"signed": time.time()})
  holds(one.done().text == 'say("b")\n', one.rows)


@play()
def fallback(world):
  """Another model goes on at a limit, and the one before comes back by itself."""
  w = world(a="limit 6 of this model")
  small, other = SMALL[w.of]
  one = w.ask(fallback=[other]).done()
  holds(other in one.last("used")["model"] and "goes on with " + other in one.waits, one.rows)
  time.sleep(6)
  holds(small in w.ask(fallback=[other]).done().last("used")["model"], small, "did not come back")


@play("desk")
def maker(world):
  """So does the model of another maker."""
  w = world(a="")
  w.settings["accounts"] += home(w.at, "quill", {"c": "limit 9"})["accounts"]
  one = w.ask(model=SMALL["quill"][0], fallback=["desk/m"]).done()
  holds("a goes on with desk/m" in one.waits, one.rows)


@play("desk")
def apart(world):
  """A maker of another kit that hangs, or does not begin, holds up no other one, and its account says so."""
  w = world(a="")
  w.settings["makers"][-1]["path"] = w.at + "/quill.py"
  for text, why in ("import time\ntime.sleep(99)\n", ""), ("def", "the kit maker does not begin (SyntaxError"):
    w.puts("quill.py", text)
    said = w.runs("models")[-1]
    holds(said["models"]["desk/m"]["by"] == "a" and why in json.dumps(said["accounts"]), said)


@play("quill", "codex", "desk")
def made_up(world):
  """Results come from the world alone, a fence is no program, and a loop ends."""
  w = world(a="text I run it, then you'll see why.\\n\\n```python\\nx = f'{'a'}'\\nx = '''\\nhistory.append([\\n'''\\nhistory.append(['bash12', 'file.txt'])\\ny = 1\\n\ntext ```\\nx = 1\\n```\\nWords\ntext " + "print('again and again')\\n" * 80)
  holds(w.ask().done().text.startswith("# I run it, then you'll see why.\nx = f'{'a'}'\nx = '''\nhistory.append([\n'''\n# furb ended") and "file" not in w.replies[-1].text, w.replies[-1].text)
  holds(w.ask().done().text == "x = 1\n", w.replies[-1].text)
  w.ask().done("cut")


@play()
def in_prose(world):
  """Words above a program are a comment, also with no line end between them, and words alone are said to the person."""
  w = world(a="text Both hold.\\nSo it lands, by `x`.x = 1\\ny = 2\\n\ntext It is done.\\nAll of \"it\" holds.")
  holds(w.ask().done().text == "# Both hold.\n# So it lands, by `x`.\nx = 1\ny = 2\n", w.replies[-1].text)
  holds(w.ask().done().text == "say('It is done.\\nAll of \"it\" holds.')\n", w.replies[-1].text)


@play()
def missed(world):
  """A past that its maker had to hold and did not find is told, with what is paid again. A cause that furb knows says nothing: a rest, a cut, another effort or another account."""
  w = world(a="", b="")
  def lost(why, model="", **settings):
    w.goes_on(w.ask().done(), ["@ada", "On"])
    if why == "rest":
      for folder, _, names in os.walk(w.at + "/home/providers/said"): [os.utime(os.path.join(folder, name), (9, 9)) for name in names]
    if why == "cut": w.history = [["@ada", "Go"], ["past", "It went on"], ["turn", "9"]]
    os.remove(w.at + "/asked")
    said = w.ask(model=model, **settings).done().waits
    w.settings["accounts"].sort(key=lambda one: one["name"])
    holds(bool(re.match(r"a had lost 10,\d\d\d tokens", said)) == (not why), why, w.replies[-1].rows)
  lost("")
  lost("effort", SMALL[w.of][0] + "/high")
  lost("account", accounts=w.settings["accounts"][::-1])
  lost("cut")
  lost("rest")


@play("quill", "codex", "chatgpt", "desk", "openai")
def cache(world):
  """Each reply reads all that stood before from the cache, with its thoughts and with an image."""
  w = world(a="\n".join("thinks one%d | thinks two%d | text x = \"é%d\"\\n" % (n, n, n) for n in range(6)))
  before, whole = 0, lambda used: used["read"] + used["written"] + used["new"]
  w.puts("one.png", b"\x89PNG" + b"x" * 99)
  for n in range(6):
    one = w.ask().done()
    used = one.last("used")
    holds(one.text == 'x = "é%d"\n' % n, one.text)
    holds(w.of not in BROUGHT or 280 < used["lasts"] <= 300, "nobody is told when the cache ends:", used)
    holds(used["read"] >= 0.99 * before, n, used, "and the one before had", before)  # a share of the whole says nothing: most of that is the system text
    before = whole(used)
    w.goes_on(one, ["read7", "[image one.png]"] if n == 2 else ["reply1", "129"], ["@ada", "On" if n < 2 else "Again\n[image one.png]\n[image one.png]"])
  asked = json.dumps(w.asked()[-1]["body"])
  holds(all(0 < asked.find("one%d" % n) < asked.find("two%d" % n) for n in range(5)) and asked.count(base64.b64encode(b"\x89PNG" + b"x" * 99).decode()) == 1, "a thought is missing, or the image does not go once")
  os.remove(w.at + "/one.png")
  w.ask().done()
  holds([n for n in range(6) if "one%d" % n in json.dumps(w.asked()[-1]["body"])] == [0, 1, 2], "a thought goes without the image that it stood behind")


@play()
def newer(world):
  """While its past is in the cache a model stays the one that answered, also once a newer one has its short name. A new past takes that one."""
  w = world(a="")
  w.goes_on(w.ask().done(), ["@ada", "On"])
  w.puts("newer")
  used = w.ask().done().last("used")
  holds(used["model"].endswith("-5") and used["read"] >= 0.95 * (used["read"] + used["written"] + used["new"]), used)
  w.history = [["@ada", "Another"], ["turn", "0"]]
  holds(w.ask("b").done().last("used")["model"].endswith("-6"), "a new past goes on with the old one")


@play()
def stays(world):
  """A past stays with the account that has it in its cache, also when the rest of another one is lost sooner, but with no key while a subscription answers. A new past takes that one."""
  w = world(a="", b="")
  ends = lambda name, seconds: save("%s/home/providers/accounts/%s_%s.json" % (w.at, w.of, name), {"resets": time.time() + seconds})
  ends("a", 99), ends("b", 50)
  one = w.ask(order="reset").done()
  w.goes_on(one, ["@ada", "On"])
  ends("a", 9)
  holds(one.text == w.ask(order="reset").done().text == 'say("b")\n', "the past went to another account")
  b = w.settings["accounts"][1]
  b["key"] = b["token"]
  holds(w.ask(order="reset").done().text == 'say("a")\n', "a past stays with a key while a subscription is free")
  del b["key"]
  w.history = [["@ada", "Another"], ["turn", "0"]]
  holds(w.ask("b", order="reset").done().text == 'say("a")\n', "a new past did not take the account whose rest is lost first")
  both, w.settings["accounts"] = w.settings["accounts"], w.settings["accounts"][1:]
  w.goes_on(w.replies[-1])
  w.ask("b").done()
  w.settings["accounts"] = both
  w.history[-1] = ["turn", "a fork"]
  holds(w.ask("c", order="reset").done().text == 'say("b")\n', "a fork did not go to the account that answered there last")


@play("quill", "codex", "desk")
def python(world):
  """What a model reads is a program that gives the past again, with each image behind the row that names it."""
  w = world(a="")
  w.puts("a.png", b"\x89PNG" * 99)
  w.goes_on(w.ask().done(), ["reply1", "#reply1\n\r\0 '''\"\"\"\\"], ["look", "see\n[image a.png]\nthis"], ["@ada", "\\"])
  w.ask().done()
  body, space = w.asked()[-1]["body"], {"history": [], "say": id}
  exec("\n".join(texts(body)), space)
  past = [one for one in w.history if "program" not in one[0]]
  holds(space["history"] == past if w.of in BROUGHT else sorted(space["history"]) == sorted(past), "another past:", space["history"])  # others take what somebody said apart
  holds(w.of == "desk" or re.search(r'this\\"\\"\\"\]\)"[^()]{0,99}$', json.dumps(body).split("iVBO")[0]), "the image stands elsewhere")  # its result is text alone


@play("desk")
def images(world):
  """Of more images than a request holds the oldest go as words, and the others stay where they stood."""
  w = world(a="")
  for name in "abcd":
    w.puts(name + ".png", (b"\xff\xd8\xff" if name == "c" else b"\x89PNG") + name.encode() * (6 << 20))
  for rows, goes in ((["[image a.png]\n[image b.png]", "[image a.png]\n[image c.png]"], "c"), (["[image c.png]\n[image d.png]"], "cd")):
    w.goes_on(w.ask().done(), *[["look%d" % n, row] for n, row in enumerate(rows)])
    w.ask().done()
    body = json.dumps(w.asked()[-1]["body"])
    holds([body.count(base64.b64encode(name.encode() * 900).decode()[8:]) > 0 for name in "abcd"] == [name in goes for name in "abcd"] and "[image a.png]" in body, "not the oldest went:", goes, len(body))
    holds("image/jpeg;base64,/9j/" in body and "image/png;base64,/9j/" not in body, "a jpeg goes out by another name")


@play("quill", "codex", "desk")
def unseen(world):
  """An image that is refused goes no more, and he and the model hear it. The others still go, until none is taken."""
  w = world(a="\nstatus 400 messages.1.image: image could not be processed\n\n\nstatus 404 No endpoints found that support image input")
  def goes(*those):
    one = w.ask().done()
    body = json.dumps(w.asked()[-1]["body"])
    holds([name for name in "ab" if base64.b64encode(name.encode() * 900).decode()[8:] in body] == [*those], "it goes with other images than", those)
    w.goes_on(one, ["@ada", "On"])
    return one.waits, len(w.asked()), body.count("You do not see")
  for name in "ab":
    w.puts(name + ".png", b"\x89PNG" + name.encode() * 2000)
  w.history[0][1] = "[image a.png]"
  goes("a")
  w.history[-2][1] = "[image b.png]"
  told, asked, marks = goes("a")
  holds("does not see b.png: messages.1" in told and (asked, marks) == (3, 1), told, asked, marks)
  holds(goes("a") == ("", 4, 1), "it is refused again")
  told, asked, marks = goes()
  holds("does not see a.png: " in told and (asked, marks) == (6, 2), told, asked, marks)


@play("quill", "codex", "desk")
def together(world):
  """Of forks, and of new agents, that find nothing in the cache one writes what they share, and the others read it, also after a cut."""
  w = world(a="")
  w.goes_on(w.ask().done(), ["ask1", "Look. " * 3000])
  w.goes_on(w.ask().done())
  ends = lambda: shutil.rmtree(w.at + "/home/providers/said")
  begins, model = [["first", "A rule. " * 2000], ["first", "A verb. " * 1000], ["names", "found"]], "desk/anthropic/m" if w.of == "desk" else ""
  wrote = lambda one: sum(one.done().last("used")[word] for word in ("written", "new"))
  for shared in w.history[:-1], begins:
    ends()
    before = len(w.asked())
    w.puts("a", "pause 1 | text x\\n")
    for name in "bcd":
      w.history = [*shared, ["ask2", name], ["turn", "9"]]
      w.ask(name, model)
    each = sorted(map(wrote, w.replies[-3:]))
    first, *more = w.asked()[before:]
    holds(len(more) == 2 and min(one["at"] for one in more) > first["at"] + 0.9 and each[1] < 300, "each wrote what they share:", each)
  w.history = [*begins, ["@ada", "Go"], ["program reply7", "x = 1\n"], ["past", "It went well"], ["turn", "10"]]
  holds(wrote(w.ask("e", model)) < 300, "after a cut an agent writes what each one begins with")


@play()
def keeps(world):
  """The past of an agent at rest, and that of a long reply, is read once more before its maker lets go, and never beside the next reply."""
  w = world(a="")
  short = "sys.path.append(%r); import %s as maker; maker.KEEPS = 52; import ask; ask.main()" % (os.path.dirname(w.settings["makers"][-1]["path"]), w.of)
  w.puts("one.png", b"\x89PNG")
  w.history.insert(0, ["@ada", "[image one.png]"])
  w.ask(code=short, keep=2).done()
  time.sleep(8)
  holds(len(w.asked()) == 3, "read again so often:", len(w.asked()) - 1)
  holds(len({json.dumps(one["body"]) for one in w.asked()}) == 1, "what is read to keep it is another past")
  first = w.ask(code=short, keep=1).done().last("used")["kept"]
  holds(first, "the next reply does not say what that cost")
  time.sleep(4)
  w.puts("a", "text x = 1\\n\n" + "pause 3 | text x = 1\\n\n" * 6)  # each read takes longer than the time between two
  asked, second = len(w.asked()), w.ask(code=short, keep=5).done()
  holds(0 < second.last("used")["kept"] < first, "what one reply told is told again by the next:", first, second.rows)
  second.until(lambda _: len(w.asked()) > asked + 1)  # such a read is under way
  w.ask().done()
  asked = len(w.asked())
  time.sleep(5)
  holds(len(w.asked()) == asked, "a keeper went on beside the next reply")
  w.puts("a", "text x = 1\\n | pause 9 | text y = 2\\n")
  one = w.ask(code=short, keep=1).done()
  holds(one.text == "x = 1\ny = 2\n" and len(w.asked()) > asked + 3 and one.last("used")["kept"], "a reply that is longer than the cache lives lets go of its past:", len(w.asked()), one.rows)
  w = world(a="")
  w.ask(code="import time; wall, rest, slept = time.time, time.sleep, []; time.time = lambda: wall() + sum(slept); time.sleep = lambda s: rest(s) or s == 1 and slept.append(99); " + short, keep=1).done()
  time.sleep(4)
  holds(len(w.asked()) == 1, "after the machine slept a past that is gone is written again, for nobody")


@play()
def unused(world):
  """The account whose rest is lost first answers, and one that its maker shut is never asked again."""
  w = world(a="", b="", c="status 403 Your organization has been disabled", d="status 403 Your account is on hold")
  for name, resets in ("a", 99), ("b", 50), ("c", 9), ("d", 8): save("%s/home/providers/accounts/%s_%s.json" % (w.at, w.of, name), {"resets": time.time() + resets})
  for name in "ef":  # a new agent, since a past stays with the account that has it in its cache
    w.history[0] = ["@ada", name]
    holds(w.ask(name, order="reset").done().text == 'say("b")\n' and len(w.asked("c")) == len(w.asked("d")) == 1, name, w.asked())
  holds(load(w.known.replace("_a", "_d")).get("shut"), "an account on hold counts as one that is signed out")
  rows = {one["name"]: one["why"] or "" for one in w.runs("models")[-1]["accounts"]}
  holds("disabled" in rows["c"] and "on hold" in rows["d"] and not rows["b"], "the view does not say why it never asks an account that is shut:", rows)


@play()
def hours(world):
  """An account with a limit of some hours answers before one that has a week alone, also when that week ends sooner: what it does not use of these hours is gone, and the other one goes on in its gaps. A free reset is still used up before its day, and an account that never answered is tried."""
  w, now = world(a="", b=""), time.time()
  knows = lambda name, **known: save("%s/home/providers/accounts/%s_%s.json" % (w.at, w.of, name), known)
  week = {"limits": {"week": [0.1, now + 5e5]}, "resets": now + 5e5}
  for case, known, who in ("a week alone", week, "a"), ("a free reset", dict(week, free=[now + 1e5]), "b"), ("never asked", {}, "b"):
    knows("a", limits={"5 h": [0.1, now + 9e3], "week": [0.1, now + 9e5]}, resets=now + 9e5), knows("b", **known)
    w.history[0] = ["@ada", case]  # a past of its own, since one stays with the account that has it in its cache
    holds(w.ask(case, order="reset").done().text == 'say("%s")\n' % who, case, "gives", w.replies[-1].text)


@play()
def first(world):
  """One command puts an account first and tries it at once, and a free reset is used up before its day."""
  w = world(a="limit 3600", b="")
  w.ask().done()
  holds(w.look("b")["set"]["accounts"][0]["name"] == "b" and w.look("a")["set"]["order"] == "list", "b is not the first")
  holds(w.ask().done().text == 'say("a")\n', "the limit of a is not forgotten")
  for name, resets in ("a", 9e5), ("b", 5e5): save("%s/home/providers/accounts/%s_%s.json" % (w.at, w.of, name), {"resets": time.time() + resets})
  for free, who in ("none", "b"), (time.strftime("%Y-%m-%d", time.localtime(time.time() + 1e5)), "a"), ("2020-01-01", "b"):
    w.look("a", free)
    w.history[0] = ["@ada", free]  # a past of its own, since one stays with the account that has it in its cache
    holds(w.ask(order="reset").done().text == 'say("%s")\n' % who, free, "gives", w.replies[-1].text)


@play()
def machine(world):
  """With no account named the sign-in of this machine answers."""
  w = world(login="", a="")
  w.settings["accounts"] = []
  w.ask().done()
  holds(w.asked()[-1]["who"] == "login", w.asked())


@play("desk")
def local(world):
  """A model of this machine is found by itself."""
  w = world(a="")
  holds(w.ask(model="local/m", accounts=[], ports=[int(w.url.rpartition(":")[2])]).done().text == 'say("a")\n')


@play("codex")
def renews(world):
  """A sign-in that ended is renewed by one process alone."""
  w = world(a="")
  w.puts("a.json", json.dumps({"access": token("a", 1), "refresh": "r", "expires": 1000, "account": "a"}))
  go = "import os, time, ask\nwhile not os.path.exists(%r): time.sleep(0.01)\nask.main()" % (w.at + "/go")  # all at one moment, however full the machine is
  three = [w.ask(name, code=go) for name in "abc"]
  time.sleep(1)
  open(w.at + "/go", "w").close()
  for one in three: one.done()
  with open(w.at + "/renewed") as file: holds(file.read() == "x", "renewed more than once")
  w = world(a="status 401 it was taken back\n")
  holds(not w.ask().done().waits and os.path.exists(w.at + "/renewed"), "one that OpenAI refuses before its end is not renewed")


@play("desk")
def without(world):
  """A model that takes no effort, image or tool is asked at once without it, and words are the program when no call comes."""
  w = world(a="status 400 reasoning_effort is not supported\nstatus 400 tool use is not supported\nwords y = 2\\n")
  one = w.ask(model="desk/m/high").done()
  holds(one.text == "y = 2\n" and not one.waits and len(w.asked()) == 3, one.rows)
  w.settings["accounts"][0]["url"] += "/x"
  holds("/v1/x answers: " in w.ask().until(lambda one: one.last("waits")).waits, "no address")


@play("openai")
def by_responses(world):
  """By a key of OpenAI a model thinks with its effort. Who may read no thought goes on without that, and an older model by Chat Completions."""
  w = world(a="status 400 You must be verified to generate reasoning summaries\ntext x\\n\nstatus 400 No custom tools\ntext y\\n\nstatus 400 Flagged by our usage policy\n")
  for text in "x\n", "y\n": holds(w.ask(model="openai/gpt-6-luna/high").done().text == text, "it does not go on to", text)
  w.ask().done("refused")
  asked, used, whole = [one["body"] for one in w.asked()], w.replies[0].last("used"), {"summary": "auto", "effort": "high"}
  holds([one[-2] for one in asked] == [whole, {"effort": "high"}, whole, "high", {"summary": "auto"}], "not its effort, or a policy is asked twice:", [one[-2] for one in asked])
  holds(used["written"] and not used["new"] and str(asked[0]).count("prompt_cache_breakpoint") == 2, "what new agents share is written again, or at a wrong price:", used)
  w.replies[0].until(lambda _: load(w.at + "/home/providers/lists/openai.json"))  # it comes after the reply
  holds("There are: low, max" in w.ask(model="openai/m/high").until(lambda one: one.last("waits")).waits, "nobody says its efforts")


@play("quill", "desk")
def at_once(world):
  w = world(a="pause 1 | text x\\n\n" * 2)
  w.settings["accounts"][0]["at_once"] = 1
  for one in [w.ask(name) for name in "ab"]: one.done()
  first, second = w.asked()
  holds(second["at"] - first["at"] > 0.9, "two at once")


@play("quill", "codex", "desk")
def models(world):
  w = world(a="limit 3600", b="")
  if w.of == "codex": save(w.at + "/home/providers/lists/codex.json", {"gpt-6-sol": {"price": [5, 30, 0.5, 5]}, "gpt-6-luna": {"price": [1, 6, 0.1, 1]}, "gpt-6-terra": {"price": [2, 12, 0.2, 2]}})
  w.ask().done()
  os.makedirs(w.at + "/codex")
  w.puts("codex/config.toml", 'model = "gpt-6-luna"\nmodel_reasoning_effort = "low"\n[profiles.x]\nmodel = "another"\n')
  w.env["CODEX_HOME"] = w.at + "/codex"
  if w.of in BROUGHT:
    path = "%s/home/providers/lists/%s.json" % (w.at, w.of)
    w.replies[-1].until(lambda _: SMALL[w.of][0] in load(path))  # what stands beside a reply is written once it is done
    save(path, {"of-a-newer-furb": {}})
  if w.of == "desk": w.settings["accounts"].insert(0, dict(w.settings["accounts"][0], name="late", of="late", url=w.url + "/late/v1"))
  said = (w.runs("models") or [{}])[-1]
  holds("models" in said, "a name that this furb cannot ask hides all others")
  holds(w.of != "desk" or [*said["models"]][0][:5] == "late/", "the order of the models is that in which their services answered:", said["models"])
  holds("of-a-newer-furb" not in said["models"], "a name that this furb cannot ask is offered:", said)
  holds(w.of != "codex" or said["first"] == "codex/gpt-6-luna/low", "the model that he had set in Codex is not the first:", said["first"])
  rows = {one["name"]: one for one in said["accounts"]}
  small = SMALL[w.of][0] if w.of != "desk" else None
  holds(said["models"][small or "desk/m"]["takes"] == ["image"] and (w.of != "codex" or said["models"]["codex/gpt-6-terra"]["takes"] == ["text"]), "what it takes:", said)
  holds(rows["a"]["until"] and "limit" in rows["a"]["why"] and not rows["b"]["why"] and said["models"][small or "desk/m"]["by"] == "b" and said["names"].get("cheap") == small, said)


@play("chatgpt")
def own_name(world):
  """By the way for open tools he says yes first, furb is registered once under its own name, and one account answers him alone."""
  w = world()
  path = w.at + "/home/providers/keys/plan/chatgpt.json"
  def enters(code, yes="yes", name="chatgpt"):
    said = w.runs("login", "chatgpt", name, said="%s\nhttp://127.0.0.1:1/auth/callback?client_id=oaiapp_1&code=%s\n" % (yes, code))
    for one in said: w.settings.update(one.get("set", {}))
    return said[-1]["done"], dict(urllib.parse.parse_qsl("".join(one.get("open", "") for one in said).partition("?")[2]))
  for why, *words in (("without your yes", "a", "no"), ("no leave", "less"), ("not for furb", "other")): holds(why in enters(*words)[0] and not load(path), "no word of", why)
  (no, first), (none, again) = enters("a"), enters("a")
  holds(not no and [first["client_id"], first["agent_name_hint"], first["redirect_uri"][:17]] == ["dynamic_agent_client", "furb", "http://127.0.0.1:"], no, first)
  holds(not none and again["client_id"] == "oaiapp_1" and again["ext_agent_host_id"] == first["ext_agent_host_id"], "furb is registered twice:", none, again)
  holds("one account" in enters("a", name="b")[0], "a second account is taken")
  enters("other")
  holds(enters("a")[1]["client_id"] == "dynamic_agent_client", "a registration that failed is asked for again")
  save(path, dict(load(path), expires=1000))
  w.puts("a")
  w.goes_on(w.ask().done(), ["@bob", "On"])
  with open(w.at + "/traded") as file: last = json.loads(file.read().splitlines()[-1])
  holds([last["grant_type"], last["client_id"], last["resource"]] == ["refresh_token", "oaiapp_1", w.url + "/v1"], last)
  w.ask().done("refused")
  holds(len(w.asked()) == 1, "OpenAI is asked for another person")


@play("desk")
def login(world):
  """A key goes into a file of its own, and never into a line. One that is refused changes nothing."""
  w = world(a="")
  said = w.runs("login", "desk", "a", said="sk-wrong\n")
  holds("no such key" in said[-1]["done"] and not any("set" in one for one in said), said)
  said = w.runs("login", "desk", "a", said="sk-secret\n")
  holds(said[-1]["done"] == "" and any("set" in one for one in said) and "sk-secret" not in json.dumps(said), said)
  said = w.runs("login", "openrouter", said="123456\n")
  holds(sum("asks" in one for one in said) == 2, "nobody says that the digits of a mail are no address:", said)


# Each breaks one place, and the play of that name has to see it.
FAULTS = [
  ("limit", "common.py", 'full=dict(known.get("full")', 'x=dict(known.get("full")'),
  ("limit", "ask.py", '("key" in way.account.given, cold(way))', '(cold(way) or "key" in way.account.given)'),
  ("stays", "ask.py", '("key" in way.account.given, cold(way))', '(cold(way), "key" in way.account.given)'),
  ("limit", "ask.py", "for place in reversed(self.places) if", "for place in self.places if"),
  ("full", "common.py", 'if mine: known["tried"] = time.time()', "pass"),
  ("cut", "ask.py", "if program.text or no.kind in FINAL:", "if no.kind in FINAL:"),
  ("cut", "ask.py", 'no.kind == "no network"', "False"),
  ("disk", "common.py", "tidy(lambda: save(path, known) or held.clear())", "save(path, known)"),
  ("disk", "common.py", "      held.update(known)\n", ""),
  ("disk", "ask.py", "tidy(lambda: save(t.places[-1],", "(lambda *_: None)(save(t.places[-1],"),
  ("down", "ask.py", 'known["since"] if time.time() - known.get("last", 0) < 900 else t.since', "t.since"),
  *[("hangs", "ask.py", old, new) for old, new in (("came + quiet: told", "t.spoke + quiet: told"), ("if time.time() >= end: raise", "if time.time() >= end and not t.heard: raise"), ("t.spoke = time.time()\n        if", "if"), ("min(came + stall, t.spoke + 6 * stall)", "t.spoke + stall"), ("min(came + stall, t.spoke + 6 * stall)", "came + stall"), ("      came = time.time()\n", "      came = t.spoke = time.time()\n"))],
  *[("unseen", "ask.py", old, new) for old, new in (("known.update(self.way.unseen)", "pass"), (" or [*self.pictures]\n", "\n"), ("if name in self.pictures] or", "if False] or"), ('("refused", "person") and not', '("refused",) and not'), ("if name in self.unseen: self", "if False: self"))],
  ("stray", "ask.py", 'if line.startswith(b"{"): yield line', "yield line"),
  *[("in_words", "common.py", words, other) for words, other in (("(usage|spend)[", "(spend)["), ("(usage|spend)[", "(usage)["), ("credit balance", "$^"), ("out of (extra )?usage", "$^"), ("limit.*resets", "$^"))],
  ("signed_out", "common.py", 'at > known.get("signed", 0)', "True"),
  ("signed_out", "ask.py", "kept.update(signed=time.time(), ", "kept.update("),
  ("unused", "common.py", "account is on hold|", ""),
  ("unused", "ask.py", 'max(end, known.get("shut", 0)) > time.time() and', "end > time.time() and"),
  ("keeps", "ask.py", "if time.time() > t.read + t.maker.KEEPS: return", "if False: return"),
  ("renews", "chatgpt.py", ' and one["access"] != refused', ""),
  ("fallback", "common.py", 'name if no.only != "all" else "all"', '"all"'),
  ("fallback", "ask.py", "digest(3, way.service, way.name, ", "digest(3, way.service, "),
  ("missed", "ask.py", "time.time() - touched(place) < (self.maker.KEEPS or 3600)", "os.path.exists(place)"),
  ("stays", "ask.py", '"model": self.used.get("model"), **kept, "account": self.account.name', '"model": self.used.get("model"), "account": self.account.name, **kept'),
  ("keeps", "ask.py", "left and left - 1", "left - 1 if left else 0"),
  ("cache", "openai.py", "/chat/completions", "/completions"),
  ("cache", "chatgpt.py", 'API + "/codex"', "API"),
  ("cache", "ask.py", "t.thought.append(value)", "t.thought[:] = [value]"),
  ("newer", "ask.py", 'self.model = warm.get("model") if', "self.model = None if"),
  ("stays", "ask.py", "way.account.name != warm.get(way.model)", "False"),
  ("one_out", "ask.py", "cold(way) and way.account.lacks(way.name)", "False"),
  ("one_out", "common.py", 'max(known.get("signed", 0), time.time() - 1800)', "0"),
  ("one_out", "common.py", 'str(no) not in (was.get("no"), was.get("why"))', "True"),
  ("all_out", "ask.py", '      lost = ""', "      pass"),
  ("keeps", "ask.py", """if t.maker.KEEPS and t.settings["keep"]: threading""", "if False: threading"),
  ("unused", "common.py", "now + 86400", "now"),
  ("local", "openai.py", '+ ["local"]', "+ []"),
  ("apart", "ask.py", "except Exception as no:\n      def fails", "except KeyError as no:\n      def fails"),
  ("apart", "ask.py", "one.join(max(0, until - time.time()))", "one.join()"),
  ("made_up", "ask.py", "found, fence = MADE_UP.match(line)", "found, fence = None"),
  ("made_up", "ask.py", "return re.search(\"line string|triple\", str(no))", "return False"),
  ("in_prose", "ask.py", "if last and self.words and", "if False and"),
  ("in_prose", "ask.py", "line = line[said.end():]", 'line = ""'),
  *[("missed", "ask.py", old, new) for old, new in (("lost < 10000 or", "True or"), ("if lost < 10000 or [kept[word]", "if lost < 10000 or False and [kept[word]"), ("and self.stays(self.places[n - 1]) else {}", "else {}"))],
  ("cache", "ask.py", " and one not in self.shown", ""),
  ("python", "ask.py", '"\\n" * bool(at) + code', '"\\n" * bool(at) + code[15:]'),
  ("python", "ask.py", "if shows or at + 1 in", "if at + 1 in"),
  ("cache", "ask.py", "named_in(self.turns[:n])", "()"),
  ("models", "chatgpt.py", 'one.get("input_modalities") or ["image"]', '["image"]'),
  ("middle", "ask.py", "or way.account.fails(no, way.name)", "or True"),
  ("images", "ask.py", "while total > most:", "while False:"),
  ("images", "ask.py", '.get(data[:4], "png"), data', '.get("", "png"), data'),
  ("keeps", "ask.py", "      t.shown = set()", "      pass"),
  ("cache", "ask.py", 'if kept.get("beside") == self.beside(n, *more) and', 'if False and'),
  ("together", "ask.py", "return fcntl.flock(self.first, fcntl.LOCK_EX | fcntl.LOCK_NB)", "return None"),
  ("together", "ask.py", "*[(0, 0)] * bool(self.start)", ""),
  ("together", "ask.py", "*[(end - 1, -1)] * bool(end), ", ""),
  ("together", "openai.py", "heard[0][0], *", "*"),
  ("together", "ask.py", "in (first, len(rows))", "== len(rows)"),
  ("together", "ask.py", "wrote and read and not made", "False"),
  ("keeps", "ask.py", 'if over.is_set() or load(agent).get("ask") != START: return', "pass"),
  ("keeps", "ask.py", "    while True:  #", "    while time.time() < t.read + t.maker.KEEPS - 50:  #"),
  ("keeps", "ask.py", "left and left - 1", "left"),
  ("keeps", "ask.py", "t.kept = 0  #", "pass  #"),
  ("models", "ask.py", 'says("first") or', ""),
  ("models", "ask.py", "for name in sorted(told, key=lambda name: services.index(named(name)[0]))}", "for name in told}"),
  ("models", "ask.py", "if named(full)[0] != service: continue", "pass"),
  ("models", "chatgpt.py", "return min((name", "return max((name"),
  ("models", "ask.py", 'one.get("takes")', "None"),
  ("login", "common.py", "if said[0] != \"/\": say(", "if False: say("),
  ("first", "look.py", '"full": {}, ', ""),
  ("first", "common.py", "self.known().get(\"resets\") or 0, *self.free()", "self.known().get(\"resets\") or 0"),
  ("first", "common.py", " if end > time.time()]", "]"),
  ("hours", "common.py", 'name.endswith(" h")', "False"),
  ("hours", "common.py", "limits and not self.free() and", "limits and"),
  ("hours", "common.py", "weekly = limits and", "weekly = not limits or"),
  ("renews", "chatgpt.py", "with locked(os.path.splitext(path)[0]):", "if True:"),
  *[("own_name", "chatgpt.py", old, new) for old, new in (('"session_id": session', ""), ("said[-1] != HIM", "False"), ("  if others: raise", "  if False: raise"), ('.lower() != "yes"', '.lower() == "?"'), ('[said["iss"], said["nonce"]] != ["https://auth.openai.com", nonce] or ', ""), ('if PLAN not in new["scope"].split()', "if False"), ("dict(host, client=None)", "host"), ("dict(host, client=client)", "host"))],
  ("without", "openai.py", "return t.way.without.add(what)", "break"),
  ("without", "openai.py", "status == 404", "False"),
  *[("by_responses", file, old, new) for file, old, new in (("openai.py", '"responses" not in t.way.without', "False"), ("openai.py", '("summary", "summar"), ', ""), ("chatgpt.py", 'details.get("cache_write_tokens")', "0"), ("chatgpt.py", '"marks" not in t.way.without', "False"))],
  ("at_once", "common.py", "fcntl.LOCK_EX | fcntl.LOCK_NB", "fcntl.LOCK_SH | fcntl.LOCK_NB")]


def judged(name, kit=KIT, folder=""):
  f, maker = PLAYS[name]
  worlds = []
  try: f(lambda **scripts: worlds.append(World(maker, kit, folder, **scripts)) or worlds[-1])
  except Exception as no: return "%s: %s" % (type(no).__name__, str(no)[:900])
  finally: [one.end() for one in worlds]


def planted(name, file, old, new):
  at = tempfile.mkdtemp(prefix="fm")
  kit, folder = at + "/providers", at + "/maker"
  shutil.copytree(KIT, kit)
  shutil.copytree(os.path.dirname([*BROUGHT.values()][-1](at)["path"]), folder, ignore=shutil.ignore_patterns(".git"))
  path = next(one + "/" + file for one in (kit, folder) if os.path.exists(one + "/" + file))
  with open(path) as source: text = source.read()
  with open(path, "w") as out: out.write(text.replace(old, new))
  try:
    compile(text.replace(old, new), file, "exec")  # every law sees what does not even begin, so it proves none
    return "that place is gone: " + old if text.count(old) != 1 else None if any((judged(one, kit, folder) or "")[:9] == "Assertion" for one in PLAYS if one.startswith(name + ".")) else "nobody saw it: " + old  # what only breaks the program proves nothing
  except SyntaxError as no: return "%s: %s" % (no, new)
  finally: shutil.rmtree(at)


def lays(service, scripts):
  """The accounts of a maker that another kit brings, as furb.toml of the home in which this runs."""
  at, path = os.path.join(os.environ["FURB_HOME"], "plays"), os.environ["FURB_HOME"] + "/furb.toml"
  os.makedirs(at, exist_ok=True)
  given = home(at, service, dict(re.sub(r"(?<!\\)\\n", "\n", one).replace("\\\\n", "\\n").split("=", 1) for one in scripts))  # \n ends a reply, and \\n a line of its program
  with open(path) as file: rows = file.read().splitlines()
  tables = {row: {} for row in rows if row[:6] == "[kits." and row not in ("[kits.scripted]", "[kits.providers]")}
  for one in given.pop("makers"):
    tables["[kits.%s]" % one["kit"]] = one["settings"]
    if not os.path.exists(kit := os.environ["FURB_HOME"] + "/kits/" + one["kit"]): shutil.copytree(os.path.dirname(one["path"]), kit, ignore=shutil.ignore_patterns(".git"))
  tables["[kits.providers]"] = given  # last, since a play adds to it
  with open(path, "w") as file: file.write('model = "%s"\n' % SMALL[service][0] + "".join(table + "\n" + "".join("%s = %s\n" % (key, json.dumps(value).replace('": ', '" = ')) for key, value in all_.items()) for table, all_ in tables.items()))


def main(*asked):
  names = [one for one in PLAYS if not asked or one.startswith(asked)]
  faults = [one for one in FAULTS if not asked or "--plant" in asked and (not names or one[0].startswith(asked))]
  with concurrent.futures.ThreadPoolExecutor(12) as pool: got = [*zip(names, pool.map(judged, names)), *zip(("fault " + one[0] for one in faults), pool.map(lambda one: planted(*one), faults))]
  for name, why in got: print("RED %s: %s" % (name, why) if why else "green " + name)
  sys.exit(any(why for _, why in got))


if __name__ == "__main__":
  if sys.argv[1:2] == ["home"]: lays("quill", sys.argv[2:])
  else: main(*sys.argv[1:])
