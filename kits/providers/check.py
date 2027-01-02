r"""What makers do wrong, played: a stand-in for each service, and what ask.py makes of it.

check.py [NAME ..]             the plays that begin so, or all. With --plant, or with no word, also each planted fault, which its play has to see, or with --once whether its place stands
check.py home a="SCRIPT" b=    puts such accounts of check/maker into $FURB_HOME, for a play of the whole furb. `login` is that of this machine

A script has a line for each reply of its account, and with none left it writes say("NAME"). Behind `home` in a story `\n` ends a reply and `\\n` a line of its program. A statement runs only once the next line begins,
so what has to have run before a cut stands above one more line and a pause: `text await bash("echo x >> ran")\\none = 1\\n | pause 1 | cut`. The steps of a reply stand between ` | `:
  text CODE, thinks WORDS, pause 2, told (how much is used), limit SECONDS [of that model alone], status 503 WORDS (000: nobody answers), refused, cut, torn, stray (a line that is no event)"""
import ast, base64, concurrent.futures, contextlib, fcntl, http.server, itertools, json, os, re, shutil, signal, subprocess, sys, tempfile, threading, time, urllib.parse
sys.dont_write_bytecode = True
KIT = os.path.dirname(os.path.abspath(__file__))
if __name__ == "__main__":  # a maker takes `steps` from here, also in a copy with no check/ beside it
  sys.path.insert(0, KIT + "/../../check")
  import door
  del sys.path[0]
if "FURB_HOME" not in os.environ: os.environ["FURB_HOME"] = tempfile.mkdtemp(prefix="fm")  # a .furb in the HOME of a wall makes that a project
from common import load, proved, save, serves


def row(name, text):
  """A row of the past as the engine sends it, by the very def of the kernel."""
  if name.startswith("program "): return [name, text]
  with open(KIT + "/../../crates/furb-agent/interpreter/kernel.py") as file: exec(re.search(r"(?ms)^def literal\(.*?(?=^\S)", file.read())[0], {"re": re}, made := {})
  return [name, "found = " + made["literal"](text) if name.startswith("first") else "history.append([%r, %s])" % (name, made["literal"](text))]


def begins(machine="A", folder="B", own="me.name"):
  """The rows of a setup, of the machine, its folder and its own, each program with what it gave."""
  return [["program first-machine", "# My setup\n"], ["first-machine", machine], ["program first-folder", "# My folder\n"], ["first-folder", folder], ["program first-agent", own + "\n"], ["first-agent", "ada"]]


def texts(said):
  """Each text of the past in a request, however its maker lays it. A thought is none."""
  for one in said if isinstance(said, list) else [said]:
    for key, value in one.items() if isinstance(one, dict) and one.get("role") != "system" else ():
      if key in ("text", "wrote", "content") and isinstance(value, str): yield value
      elif key in ("messages", "input", "content"): yield from texts(value)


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
      if step in ("refused", "breaks"): return


def replies(maker, *asked):
  for step, *words in steps(*asked): getattr(maker, step)(*words)


class Service(http.server.BaseHTTPRequestHandler):
  def log_message(self, *_): pass
  def handle(self):
    with contextlib.suppress(ConnectionError): super().handle()
  def gives(self, code, value):
    self.send_response(code)
    self.end_headers()
    self.wfile.write(json.dumps(value).encode())
  def do_GET(self):
    if "/late" in self.path: time.sleep(14 if "/later" in self.path else 1)
    plan = {"models": [{"slug": one, "visibility": "list", "context_window": 1000, "input_modalities": ["text"] if "terra" in one else None, "default_reasoning_level": "low"} for one in ("gpt-6-sol", "gpt-6-luna", "gpt-6-terra")]}
    known = {"/v1/models": dict(plan, data=[{"id": one, "reasoning": {"supported_efforts": ["high", "low"], "default_effort": "low", "mandatory": one == "m"}, "context_length": 32000, "pricing": {"prompt": "0.000002", "completion": "0.00001", "input_cache_read": "-1"}, "architecture": {"input_modalities": ["image"]}} for one in (["claude-haiku-5-5"] if self.headers["anthropic-version"] and "limit" in self.path else "mn")]), "/backend-api/wham/rate-limit-reset-credits": {"credits": []}, "/backend-api/wham/usage": load(self.plays + "/usage") or {"plan_type": "plus"}, "/backend-api/codex/models": plan,
      "/api.json": {"openai": {"env": ["OPENAI_API_KEY"], "models": {"m": {"reasoning_options": [{"type": "toggle"}, {"type": "effort", "values": ["low", "max"]}]}}}}}.get(self.path.partition("?")[0].replace("/late", ""))
    if "wrong" in (self.headers["Authorization"] or "wrong" * ("/late" in self.path)): return self.gives(401, {"error": {"message": "no such key"}})
    self.gives(200 if known else 404, known)
  def do_POST(self):
    self.body = self.rfile.read(int(self.headers["Content-Length"]))
    if "/deviceauth/" in self.path and not (code := self.codes.pop()): return  # the network went
    if "/deviceauth/" in self.path: return self.gives(code, {"device_auth_id": "d", "user_code": "AB-12", "interval": "0", "authorization_code": "c", "code_verifier": "v"})
    if self.path not in ("/oauth/token", "/api/accounts/oauth/token", "/v1/chat/completions", "/v1/messages", "/v1/responses", "/backend-api/codex/responses"): return self.gives(404, None)
    if self.path[-6:] != "/token":
      if {"/v1/responses": "session_id", "/v1/messages": "anthropic-version"}.get(self.path, "Host") not in self.headers: return self.gives(404, None)  # the cache of the first needs it
      self.body, plays, who = json.loads(self.body), self.plays, self.headers["chatgpt-account-id"]
      if "tools" in self.body or "tool_choice" in self.body: return self.gives(400, {"error": {"message": "no model is shown a tool"}})
      if next(one.get("role") for one in self.body.get("input") or self.body["messages"] if one.get("role") not in ("system", "developer")) != "user": return self.gives(400, {"error": {"message": "the first message has to be one of the user"}})
      if self.path[-10:] == "/responses": self.__class__ = ChatGPT
      if self.path[-9:] == "/messages": self.__class__ = Claude
      return replies(self, plays, who or (self.headers["Authorization"] or "Bearer a")[7:], [{"role": "system", "content": self.body.get("system")}] + (self.body.get("input") or self.body["messages"]) + [self.body.get("reasoning") or self.body.get("reasoning_effort") or self.body.get("output_config"), self.body.get("thinking")], self.body["model"])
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
  def limit(self, end, _): self.gives(429, {"error": {"type": "usage_limit_reached", "message": "The usage limit has been reached", "resets_at": end}})
  def breaks(self, why): self.tell(type="error", error={"message": why})  # inside the answer, which has begun
  def status(self, code, why): code and self.gives(code, {"error": {"message": why}})
  def begins(self, read, new):
    self.used = read, new
    self.send_response(200)
    self.end_headers()
  def text(self, words): self.delta({"content": words})
  def thinks(self, words): self.delta({"reasoning_details": [{"type": "reasoning.text", "index": 0, "text": words, "signature": "s"}]})
  def aloud(self, words): self.delta({"reasoning_content": words})
  def told(self, _): pass
  def torn(self, _): self.wfile.write(b'data: {"type": "resp\n\n')
  def stray(self, _): self.wfile.write(b": still here\n\ndata: [DONE]\n\n")
  def refused(self, _): self.delta({}, "content_filter")
  def end(self, _):
    self.delta({}, "stop")
    self.tell(usage={"prompt_tokens": sum(self.used), "prompt_tokens_details": {"cached_tokens": self.used[0]}, "completion_tokens": 9})


class ChatGPT(Service):
  def begins(self, *used):
    super().begins(*used)
    self.tell(type="response.created", response={"model": self.body["model"]})
  def text(self, words): self.tell(type="response.output_text.delta", delta=words)
  def thinks(self, words): self.tell(type="response.output_item.done", item={"type": "reasoning", "summary": [], "encrypted_content": words})
  def phase(self, words): self.tell(type="response.output_item.done", item={"type": "message", "phase": words})
  def refused(self, _): self.tell(type="response.failed", response={"error": {"code": "cyber_policy", "message": "stopped"}})
  def end(self, _): self.tell(type="response.completed", response={"usage": {"input_tokens": sum(self.used), "input_tokens_details": {"cached_tokens": self.used[0], "cache_write_tokens": self.used[1] * (self.path == "/v1/responses")}, "output_tokens": 9}})


class Claude(Service):
  """The form Messages of Anthropic."""
  def begins(self, read, new):
    super().begins(read, new)
    self.tell(type="message_start", message={"model": self.body["model"], "usage": {"cache_read_input_tokens": read, "cache_creation_input_tokens": new}})
  def block(self, kind, **deltas):
    self.tell(type="content_block_start", content_block={"type": kind, kind: ""})
    for word, words in deltas.items(): self.tell(type="content_block_delta", delta={"type": word + "_delta", word: words})
    self.tell(type="content_block_stop")
  def text(self, words): self.block("text", text=words)
  def thinks(self, words): self.block("thinking", signature=words)
  def refused(self, _): self.ends("refusal")
  def end(self, _): self.ends("end_turn")
  def ends(self, why): self.tell(type="message_delta", delta={"stop_reason": why}, usage={"output_tokens": 9})


def signs(claims): return "x.%s.x" % base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")


def token(who, ends): return signs({"exp": ends, "https://api.openai.com/auth": {"chatgpt_account_id": who}})


def service(plays):
  server = serves(0, type("Service", (Service,), {"plays": plays, "codes": [200, 403, 0, 200]}))
  server.timeout = 1
  def serve():  # until its world ends: hundreds that were left in one process took the whole machine
    while os.path.exists(plays): server.handle_request()
    server.server_close()
  threading.Thread(target=serve, daemon=True).start()
  return "http://127.0.0.1:%d" % server.server_address[1]


SMALL = {"quill": ("quill-small", "quill-large"), "codex": ["codex/gpt-6-luna"], "chatgpt": ["chatgpt/gpt-6-luna"], "desk": ["desk/m"], "openai": ["openai/gpt-6-luna"], "anthropic": ["anthropic/claude-haiku-5-5"]}  # by the service: a small model, and another one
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
    os.mkdir(self.at + "/home")
    self.known = "%s/home/providers/accounts/%s_a.json" % (self.at, self.of)
    self.url = service(self.at) if service_ not in BROUGHT else ""
    self.puts("tailscale", "#!/bin/sh\ncd %s\n[ $1 = serve ] && { [ -e shut ] && exit 1; echo $$ > shown; exec sleep 99; }\n[ -e late ] && sleep 3\ncat net\n" % self.at)  # off without that file, whatever this machine has
    os.chmod(self.at + "/tailscale", 0o700)
    self.env = dict(os.environ, PATH=self.at + ":" + os.environ["PATH"], PYTHONPATH=kit, HOME=self.at, FURB_HOME=self.at + "/home", FURB_OPENAI_URL=self.url, FURB_OWNER="@ada")
    self.settings = dict(home(self.at, service_, scripts, self.url), fallback=[], keep=0, quiet=30, stall=600, ports=[])
    for one in self.settings["makers"]: one["path"] = os.path.join(folder or os.path.dirname(one["path"]), os.path.basename(one["path"]))
    self.anew("Go")
  def anew(self, words): self.history = [["@ada", words], ["turn", "0"]]  # a past of its own, since one stays with the account that has it in its cache
  def knows(self, name, **known): save("%s/home/providers/accounts/%s_%s.json" % (self.at, self.of, name), known)
  def ask(self, agent="a", model="", code="", **settings):
    one = Reply(self, agent, model or SMALL[self.of][0], code, settings)
    self.replies.append(one)
    return one
  def done(self, *who, **more): return self.ask(*who, **more).done()
  def goes_on(self, reply, *rows): self.history += [["program reply1", reply.text], *(rows or [["@ada", "On"]]), ["turn", str(len(self.history))]]
  def asked(self, who=""):
    try:
      with open(self.at + "/asked") as file: return fcntl.flock(file, fcntl.LOCK_SH) or [one for one in map(json.loads, file) if who in ("", one["who"])]
    except OSError: return []
  def prints(self, said, *words):
    try: got = subprocess.run([sys.executable, "-B", *words], input=said, env=self.env, stdout=subprocess.PIPE, encoding="utf-8", timeout=30)
    except subprocess.TimeoutExpired as no: raise AssertionError(no)
    return [json.loads(line) for line in got.stdout.splitlines()]
  def sent(self): return json.dumps(self.asked()[-1]["body"])
  def runs(self, *words, said=""): return self.prints(json.dumps({"settings": self.settings}) + "\n" + said, self.kit + "/ask.py", *words)
  def look(self, *words): return self.prints(json.dumps([self.settings, *words]), "-c", "import json, look, sys; print(json.dumps(look.account(*json.load(sys.stdin))))")[0]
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
    with open(self.err, "w") as err: self.process = subprocess.Popen([sys.executable, "-B", *(["-c", code] if code else [world.kit + "/ask.py"])], cwd=folder, env=world.env, stdout=subprocess.PIPE, stderr=err, start_new_session=True)
    threading.Thread(target=lambda: [self.rows.append(json.loads(line)) for line in self.process.stdout], daemon=True).start()
  def last(self, word): return next((row[word] for row in reversed(self.rows) if word in row), None)
  @property
  def text(self): return "".join(row.get("text", "") for row in self.rows)
  @property
  def by(self): return self.text[5:-3]  # who answered, by the word of a stand-in with no script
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
  def comes(self, word): return self.until(lambda one: one.last(word))
  def done(self, why="", seconds=20):
    self.until(lambda one: one.last("done") is not None, seconds)
    assert self.last("done").startswith(why) and bool(why) == bool(self.last("done")), "it ended by %r" % self.last("done")
    return self


PLAYS = {}
ALL, OUT = ("quill", "codex", "desk", "anthropic"), "status 401 invalid bearer token\n"
def play(*makers):
  """A play goes through each of these makers, and its worlds end with it."""
  return lambda f: PLAYS.update({f.__name__ + "." + maker: (f, maker) for maker in makers or ("quill",)}) or f

def holds(so, *more): assert so, " ".join(map(str, more))


@play(*ALL)
def limit(world):
  """The next account answers the same ask, says so, and serves until the limit of the first one ends. Where the order is `reset`, a past that it has in its cache then stays with it. One in words alone does the same, and asks a person for nothing."""
  w = world(a="\n\nlimit 5", b="")
  for _ in range(2): w.goes_on(w.done())
  one = w.done()
  holds(one.by == "b" and "b goes on" in one.waits and "limit" in one.waits, one.rows)
  w.goes_on(one)
  holds(w.done().by == "b" and len(w.asked("a")) == 3, "a was asked at its limit")
  time.sleep(5)
  holds(w.done(order="reset").by == "b", "the past left the cache that it was in")
  holds(w.done().by == "a", "a did not come back")
  said = ("429 The usage limit has been reached", "400 This is over your monthly spend limit", "400 Your credit balance is too low", "429 You are out of extra usage", "429 You have hit your limit, it resets at 3pm")
  w = world(a="".join("status %s\n" % one for one in said), b="")
  for n, words in enumerate(said, 1):
    save(w.known, {})
    one = w.done()
    holds(one.by == "b" and "/login" not in one.waits and len(w.asked("a")) == n, words, one.rows)


@play(*ALL)
def full(world):
  """At the limit of all it says why for each and until when, goes on by itself, and one alone looks whether a limit was lifted."""
  w = world(a="limit 3600", b="limit 6")
  one = w.ask().comes("until")
  why = w.runs("models")[-1]["models"][SMALL[w.of][0]]["why"]
  holds(all(name + " is at its " in said for name in "ab" for said in (one.waits, why)) and " until " in one.waits and one.last("until") < time.time() + 8, why, one.rows)
  holds(one.done().by == "b", one.text)
  w = world(a="limit 3600\npause 1 | limit 1800\nlimit 3600")
  every = [w.ask(name).comes("until") for name in "abcd"]
  save(w.known, dict(load(w.known), tried=0))  # a minute later
  time.sleep(1.5)
  holds(len(w.asked()) == 2, len(w.asked()))
  for one in every: one.until(lambda one: (one.last("until") or 9e9) < time.time() + 1900)
  one.until(lambda _: save(w.known, {}) or all(one.last("done") is not None for one in every))
  [one.done() for one in every]


@play(*ALL)
def cut(world):
  """What broke off before its first line is asked again, and what ran is never written twice. Of a service that answers nobody all agents name the same moment."""
  w = world(a="thinks x\ntext y\\n\n")
  holds(w.done().text == "y\n" and len(w.asked()) == 2, "an empty reply was not asked once more")
  w = world(a='thinks x | cut\nstatus 503 overloaded\ntorn\ntext x = 1\\ny | cut')
  one = w.ask().done("cut", 30)
  holds(one.text == "x = 1\n" and len(w.asked()) == 4 and w.of + " is not answering (since" in one.waits and "overloaded" not in one.waits, one.rows)
  w = world(a="status 000 no network\n\nstatus 413 x")
  one = w.done()
  holds("answer (since" in one.waits, "nobody hears that the network is gone:", one.rows)
  one.process.wait(20)
  holds(not w.ask().done("too long").last("used")["was"], "a try that failed names another model")
  w = world(a="status 503 busy\n" * 9)
  one = w.ask("a").comes("down")
  time.sleep(1.1)
  two = w.ask("b").comes("down")
  holds(one.last("down") == two.last("down"), one.rows, two.rows)


@play(*ALL)
def disk(world):
  """What comes while the disk is full comes whole and once, and a limit that no file can keep still sends the ask to the next account."""
  w = world(a="text x = 1\\n | pause 1 | told | text y = 2\\n\nlimit 3600", b="")
  one = w.ask().until(lambda one: one.text)
  w.shut()
  holds(one.done().text == "x = 1\ny = 2\n" and len(w.asked()) == 1, one.rows)
  one = w.done()
  holds(one.by == "b" and "limit" in one.waits and len(w.asked("a")) == 2, one.rows)


@play(*ALL)
def hangs(world):
  """Silence is told and ends the ask: before the first line it is asked again, and later what ran stays. While signs of life come nobody reads that it is silent."""
  lives = "stray | pause 0.9 | "  # a full machine stands still for three seconds
  thinks = world(a=lives * 10 + "text x = 1\\n | " + lives * 18 + "text y = 2\\n").ask(quiet=4, stall=4)
  two = world(a=lives * 29 + "stray").ask(quiet=9, stall=4)
  w = world(a="")
  own = w.of == "desk"
  w.puts("a", "pause 60\n" + "stray | " * (not own) + "pause 5 | text x = 1\\n")
  for one in w.done(quiet=1, stall=7 if own else 99), world(a="text x = 1\\ny | pause 60").ask(quiet=1).done("cut: %s: no word for 2 seconds" % w.of):
    holds(one.rows[0]["waits"] == "" and "No word from a" in one.waits and one.text == "x = 1\n", one.rows)
  for script, code, name in ("pause 60", "here = lambda: (1, os.path.exists('../net'))", "net"), ("pause 60", "x = 0", "home/providers/again.json"), ("status 503 busy", "min = lambda *of: 60 if 60 in of else min(of)", "home/providers/again.json"):
    w = world(a=script)
    one = w.ask(code="import os, ask; ask.%s; ask.main()" % code, quiet=1).until(lambda one: one.waits)
    w.puts(name)  # another network, or his press
    one.done()
  holds(not thinks.done("", 60).waits and thinks.text == "x = 1\ny = 2\n", "a model that thinks is called silent:", thinks.rows)
  holds("no word for 2" in two.done("", 60).waits, "it is waited for without end:", two.rows)


@play(*ALL)
def signed_out(world):
  """It waits with what to do, and each agent goes on once he signed in."""
  w = world(a=OUT * 9)
  both = [w.ask(name, code="import common; common.min = max; import ask; ask.main()").comes("waits") for name in "ab"]  # so it looks again in 600 seconds
  holds(all(re.match("/login %s a[.] a(:| is) ." % w.of, one.waits) for one in both), both[0].rows)
  w.puts("a")
  w.runs("login", w.of, "a", said="good\n" if w.of == "quill" else "sk-a\n") if w.of in ("quill", "desk") else w.knows("a", signed=time.time())  # the others sign in by a page
  for one in both: one.done()


@play(*ALL)
def one_out(world):
  """Where nobody is signed in to the first account that is said once, and the others come first, until he signs in. Half an hour later it is tried without a word."""
  w = world(a=OUT * 4, b="")
  holds("b goes on with" in w.done().waits, "nobody says why b answers")
  once, later = len(w.asked("a")), w.done("b")  # a maker that renews a sign-in asks twice
  holds(not later.waits and len(w.asked("a")) == once, "it is asked again:", later.rows)
  save(w.known, dict(load(w.known), lacks={name: at - 1800 for name, at in load(w.known)["lacks"].items()}))
  later = w.done("c")
  holds(not later.waits and len(w.asked("a")) == 2 * once and later.by == "b", later.rows)
  w.puts("a")
  save(w.known, dict(load(w.known), signed=time.time()))
  holds(w.done("d").by == "a", "he signed in, and it is not asked")


@play("quill", "desk")  # the stand-in for ChatGPT renews each sign-in as that of a
def all_out(world):
  """Where nobody is signed in to any, the last word is how to sign in to the first, however often each is tried, and the work goes on once he did."""
  w = world(a=OUT * 9, b=OUT * 9)
  one = w.ask().until(lambda _: len(w.asked()) > 3)
  time.sleep(0.5)
  holds(one.last("waits") == "/login %s a. a and b are not signed in, or their key is wrong" % w.of and one.waits.count("goes on") == 1, one.rows)
  w.puts("b")
  w.knows("b", signed=time.time())
  holds(one.done().by == "b", one.rows)
  w = world(a=OUT * 9, b="limit 900")
  holds(w.ask().comes("until").last("waits").startswith("b "), "why it waits until then comes first")


@play()
def steps_in(world):
  """A reply that a safety check stops twice in a row another model gives once, also when words of it ran, and nobody pays for it by use. Then the one before goes on. He can turn it off."""
  w = world(a="text x\\n\nrefused\nrefused\ntext y\\n\ntext z\\n\nrefused\ntext p\\n | refused\ntext q\\n\nrefused\nrefused\nrefused")
  w.settings["accounts"] += home(w.at, "anthropic", {"b": ""}, service(w.at))["accounts"]
  small, large = SMALL[w.of]
  for name, those in (w.of, {small: {}, large: {}}), ("anthropic", {"claude-haiku-5-5": {}}): save("%s/home/providers/lists/%s.json" % (w.at, name), those)
  w.settings["steps_in"] = True
  w.done()
  for before, text in ("refused", "y"), ("cut", "q"):
    w.ask().done("refused")
    if before == "cut": w.ask().done("cut")
    one = w.done()
    holds(one.text.startswith("# %s gives this one reply, since %s was stopped twice: a safety check" % (large, small)) and one.text.endswith(" stopped it\n%s\n" % text) and large in one.last("used")["model"], one.rows)
    holds(before == "cut" or "a goes on with %s. a: a safety" % large in one.waits, one.rows)
    if text == "y": holds(small in w.done().last("used")["model"], "it did not come back")
  w.puts("a", "refused\ntext z\\n\ntext p\\n\ntext q\\n\n" + "refused\n" * 3)
  holds("stays here until the past is cut" in w.done().waits, "stopped at the first reply back, and nothing stays")
  asked = len(w.asked())
  holds(large in w.done().last("used")["model"] and len(w.asked()) == asked + 1, "the stopped model is asked again at each reply")
  w.history[:] = begins()
  holds(small in w.done().last("used")["model"], "a cut past did not bring it back")
  for _ in range(3): w.ask(steps_in=False).done("refused")
  w.puts("a", "status 400 no such field\n" * 2 + "refused\nrefused\nstatus 401 no\nrefused\ntext p\\n\n")
  del w.settings["accounts"][1]
  w.env["ANTHROPIC_API_KEY"] = "x"
  for _ in range(4): holds("anthropic" not in w.ask().done("refused").waits)  # none takes what is malformed, nor stands in signed out
  w.puts("a", "text p\\n\n")
  holds(w.done(model=large).text == "p\n", "judged by what the one before did")
  save(w.at + "/home/providers/agents/a.json", {"stopped": {small: [1, "x"]}})
  w.puts("a", "text r\n")
  try: text = w.done().text
  except RuntimeError as broke: text = str(broke)  # a fault is seen by an assert alone
  holds(text == "r\n", "what an older furb kept breaks the reply", text)


@play()
def fallback(world):
  """Another model goes on at a limit, also that of another maker, and the one before comes back by itself."""
  w = world(a="limit 6 of this model")
  w.settings["accounts"] += home(w.at, "desk", {"b": ""}, service(w.at))["accounts"]
  small, other = SMALL[w.of]
  one = w.done(fallback=[other])
  holds(other in one.last("used")["model"] and "goes on with " + other in one.waits, one.rows)
  holds(w.done(fallback=["desk/m"]).by == "b", "another maker")
  time.sleep(6)
  holds(small in w.done(fallback=[other]).last("used")["model"], small, "did not come back")


@play("desk")
def apart(world):
  """A maker of another kit that hangs, or does not begin, holds up no other one, and its account says so. One that answered once, or that he named, stays signed in while its list is late."""
  w = world(a="")
  w.settings["accounts"].append({"name": "slow", "of": "slow", "url": w.url + "/later/v1", "key": {"file": w.at + "/a.key"}})
  w.settings["makers"][-1]["path"] = w.at + "/quill.py"
  w.settings["makers"].append(dict(w.settings["makers"][-1], path=w.at + "/other.py"))
  w.settings["accounts"].append({"name": "named", "of": "other"})
  both = "import time\naccounts = lambda *_: [{'name': 'quill'}, {'name': 'old'}]\nmodels = lambda one, *_: "
  w.puts("quill.py", both + "{}\n")
  w.runs("models")  # a list that anybody gets
  w.prints("", "-c", "import common; common.Account('quill', {'name': 'old'}).answers(0, '')")
  for text, why in (both + "time.sleep(99)\n", '"who": null, "why": "no list'), ("def", "the kit maker does not begin (SyntaxError"):
    w.puts("quill.py", text)
    w.puts("other.py", text)
    said = w.runs("models")[-1]
    holds(said["models"]["desk/m"]["by"] == "a" and why in json.dumps(said["accounts"]), said)
    holds(text == "def" or {one["name"] for one in said["accounts"] if (one["who"], one["why"]) == ("no list of its models yet", None)} == {"slow", "old", "named"}, said["accounts"])
    w.settings["accounts"] = w.settings["accounts"][:1]


@play(*ALL)
def made_up(world):
  """Results come from the world alone, a fence is no program, a loop ends, words above a program are a comment, also with no line end between them, and words alone are said to the person."""
  w = world(a="text I run it, then you'll see why.\\n\\n```python\\nx = f'{'a'}'\\nx = '''\\nhistory.append([\\n'''\\nhistory.append(['bash12', 'file.txt'])\\ny = 1\\n\ntext ```\\nx, b[1:], *z = a.b(1)\\n```\\nWords\ntext z = 1\\n# furb ended\\n\ntext " + "print('again and again')\\n" * 80)
  holds(w.done().text == "# I run it, then you'll see why.\nx = f'{'a'}'\nx = '''\nhistory.append([\n'''\n", w.replies[-1].text)
  holds(w.done().text == "x, b[1:], *z = a.b(1)\n" and w.ask().done().text == "z = 1\n", w.replies[-1].text)
  holds(w.ask().done().text == "print('again and again')\n" * 11, w.replies[-1].text)
  world(a="text x = 1\\n" + "".join("# %s\\n" % ("*" * n) for n in range(1, 200))).ask().done("cut")  # no two lines are the same
  world(a="text x = '''\\n" + "  one_same_row\\n" * 250).ask().done("cut: %s: the reply wrote the same again and again" % w.of)
  w = world(a="text x = '''\\n" + "None\\n" * 4 + "'''\\n" + "pass\\n\\n1\\n__doc__\\n...\\n" * 9)
  holds(w.done().text == "x = '''\n" + "None\n" * 4 + "'''\n", w.replies[-1].text)
  for wrote, text in (" Doue = None\\n" * 40, ""), ("# done\\n", ""), (" \\n hy = 0\\n", ""), ("b = 0\\n" * 5, "b = 0\n" * 5), ("a = None\\n# b c\\n" * 9 + "say(1)\\n", "a = None\n# b c\n" * 5), ("go(1)\\ngo(2)\\ngo(3)\\n" * 9, "go(1)\ngo(2)\ngo(3)\n" * 9), ("z = [\\n" + "  0,\\n" * 20 + "]\\n", "z = [\n" + "  0,\n" * 20 + "]\n"), ("go(1)\\n" + "".join("x%d = 1\\n" % n for n in range(20)), "go(1)\n" + "".join("x%d = 1\n" % n for n in range(20))), ("x = \'\'\'\\n" + "  one_same_row\\n" * 45 + "\'\'\'\\n", "x = \'\'\'\n" + "  one_same_row\n" * 45 + "\'\'\'\n"), ("a = None\\nprint(a)\\n" * 3, "a = None\nprint(a)\n" * 3), ("】【\\n", ""), ("\\n_ = None\\n\\nprint(\"\")\\n\\n# # \\n\\n# _ = None\\n" * 9, ""), ("print(\"\")\\n_ = None\\ny = 2\\n", "print(\"\")\n_ = None\ny = 2\n"), ("# done\\ny = 2\\n", "# done\ny = 2\n"), ("if x:\\n  x = \'\'\'\\n\'\'\'\\n  pass\\n", "if x:\n  x = \'\'\'\n\'\'\'\n  pass\n"), (" print(len(x))\\ny = 2\\n", "print(len(x))\ny = 2\n"), ("  print(len(x))\\ny = 2\\n", "  print(len(x))\n"), (" if x:\\n", " if x:\n"), ("  hy = 0\\n", "  hy = 0\n"), (" a = b\\n", " a = b\n"), (" x = 2\\n", " x = 2\n"), (" x\\n", " x\n"), (" oant\\n", ""), (" print(1)\\n", ""), ("  print(x)\\n", "  print(x)\n"), ("for x in y:\\n" + "".join("    print(%s)\\n" % c for c in "abcde"), "for x in y:\n" + "".join("    print(%s)\n" % c for c in "abcde")), ("x = \'\'\'\\n" + "".join("# w%d\\n" % n for n in range(210)) + "\'\'\'\\n", "x = \'\'\'\n" + "".join("# w%d\n" % n for n in range(210)) + "\'\'\'\n"), ("if x:\\n    go(x, 1)\\n go(x, 100)\\n", "if x:\n    go(x, 1)\n go(x, 100)\n"), ("for x in y:\\n    go(x, 1)\\n break\\n", "for x in y:\n    go(x, 1)\n break\n"), (" b = 2\\nprint(a)\\n", " b = 2\nprint(a)\n"), ("n = 0\\n" + "n += 1\\n" * 20, "n = 0\n" + "n += 1\n" * 20), ("... go(1)\\n", "... go(1)\n"), ("def f():\\n    y = 1\\n   return y\\n", "def f():\n    y = 1\n   return y\n"), ("try:\\n    go()\\n Kuk = None\\n", "try:\n    go()\n Kuk = None\n"), (" t = \'\'\'\\n b\\n\'\'\'\\n", "t = \'\'\'\n b\n\'\'\'\n"), ("if x:\\n    print(x)\\npass\\n1\\n...\\npass\\n", "if x:\n    print(x)\n"), ("if x:\\n    go(x, 1)\\n    print(x)\\n Kuk = None\\n", "if x:\n    go(x, 1)\n    print(x)\n"), ("if x:\\n    print(x)\\n Kuk = None\\n", "if x:\n    print(x)\n"), ("if x:\\n    print(x)\\n. if x else None\\n", "if x:\n    print(x)\n"), ("if x:\\n    go(x, 1)\\n     mere = None\\n", "if x:\n    go(x, 1)\n"):
    holds(world(a="text x = 1\\n" + wrote).ask().done().text == "x = 1\n" + text, wrote)
  w = world(a="text :\\n---\\n`Plan`:\\nsee `a = 1  # b` of a.load().\\nas he said, t=5 is short\\nIt's for \"it\".x, y = str(rb'a b',  # what is it?\\n'ascii')\\n\ntext  = 1\\n\ntext x: \"it\" = 1\\n\ntext I look.# os.getcwd() says\\n<tool_result>\\nAll hold.\\n\ntext It is done.\\nAll of \"it\" holds.\ntext [image a.png, 9x9]\ntext say('Behind it stands a row: | text history.append([ is one')\\n")
  for text in ("# `Plan`:\n# see `a = 1  # b` of a.load().\n# as he said, t=5 is short\n# It's for \"it\".\nx, y = str(rb'a b',  # what is it?\n'ascii')\n", "_ = 1\n", "x: \"it\" = 1\n", "# os.getcwd() says\n# I look.\nraise Refused('A result comes from the world alone: write a program')\n", "say('It is done.\\nAll of \"it\" holds.')\n", "[image a.png, 9x9]\n", "say('Behind it stands a row:history.append([ is one')\n"):
    holds(w.done().text == text, w.replies[-1].text)


@play(*ALL, "chatgpt", "openai")
def cache(world):
  """Each reply reads all that stood before from the cache, with its thoughts and with an image."""
  w = world(a="\n".join("thinks one%d | thinks two%d | text x = \"é%d\"\\n" % (n, n, n) for n in range(6)))
  before, whole = 0, lambda used: used["read"] + used["written"] + used["new"]
  w.puts("one.png", b"\x89PNG" + b"x" * 99)
  for n in range(6):
    one = w.done()
    used = one.last("used")
    holds(one.text == 'x = "é%d"\n' % n, one.text)
    holds(w.of not in (*BROUGHT, "anthropic") or 280 < used["lasts"] <= 300, "nobody is told when the cache ends:", used)
    holds(used["read"] >= 0.99 * before, n, used, "and the one before had", before)  # a share of the whole says nothing: most of that is the system text
    before = whole(used)
    w.goes_on(one, ["read7", "[image one.png]"] if n == 2 else ["reply1", "129"], ["@ada", "On" if n < 2 else "Again\n[image one.png]\n[image one.png]"])
  asked = w.sent()
  holds(all(0 < asked.find("one%d" % n) < asked.find("two%d" % n) for n in range(5)) and asked.count(base64.b64encode(b"\x89PNG" + b"x" * 99).decode()) == 1, "a thought is missing, or the image does not go once")
  os.remove(w.at + "/one.png")
  w.done()
  holds([n for n in range(6) if "one%d" % n in w.sent()] == [0, 1, 2], "a thought goes without the image that it stood behind")


@play("desk")
def aloud(world):
  """A model that gives its thought in one form or in both gets it back so with each later request until its server refuses that, also once the answer has begun, and one that gives none gets none. A failure that passes takes nothing away."""
  w = world(a="thinks y | aloud one | aloud  more | text x = 1\\n\naloud two | text x = 2\\n\ntext x = 3\\n\nbreaks Unknown upstream (server) error while generating reasoning_content\nbreaks Unsupported assistant message status: reasoning_content (req_1)\nbreaks Unsupported assistant message status: reasoning_content (req_2)\ntext x = 4\\n\nbreaks invalid_request_error: reasoning_content\ntext x = 5\\n")
  for _ in "12345": w.goes_on(w.done())
  sent = [[(row.get("reasoning_content"), "reasoning_details" in row) for row in one["body"] if isinstance(row, dict) and row.get("role") == "assistant"] for one in w.asked()]
  both, one, none = ("one more", True), ("two", False), (None, False)
  holds(sent == [[], [both], [both, one], *[[both, one, none]] * 3, [none] * 3, [both, one, none, none], [none] * 4], sent)
  two = world(a="thinks y | aloud one | text x = 1\\n\nbreaks usage limit while generating reasoning_content", b="breaks usage limit while generating reasoning_content\ntext x = 2\\n")
  two.goes_on(two.done())
  one = two.ask()
  one.until(lambda one: one.last("until") or one.last("done") is not None)
  holds(len(two.asked("b")) == 1, "an account that is at its limit is asked again with no thought")


@play("desk")
def used(world):
  """A thought that goes along with each reply stays, however old it is, and what no reply used for a month goes."""
  w = world(a="aloud one | text x = 1\\n\ntext x = 2\\n\ntext x = 3\\n")
  w.goes_on(w.done())
  first = w.done()  # behind a second one, since what others share is written anew with each
  w.goes_on(first.until(lambda _: first.process.poll() is not None))  # its own sweep is over
  said = w.at + "/home/providers/said/"
  w.puts(said + "old.json", "{}")
  for name in os.listdir(said): os.utime(said + name, (9, 9))
  w.puts(said + "../swept.json", "{}")
  os.utime(said + "../swept.json", (9, 9))
  one = w.done()
  one.until(lambda _: one.process.poll() is not None)
  w.goes_on(one)
  w.done()
  holds('"reasoning_content": "one"' in w.sent() and not os.path.exists(said + "old.json"), w.sent()[-300:], os.listdir(said))


@play("codex", "desk")
def unread(world):
  """A sign-in that is there and cannot be read is named by its file, and a keychain that this system lacks is said with the other ways to give a key."""
  w = world(a="")
  w.env["PATH"], w.settings["accounts"][0]["key"] = w.at, {"keychain": "furb"}
  for text in ['{"tok', '{"access": "a"}'][:1 + (w.of == "codex")]:
    w.puts("a.json", text)
    said = w.ask().comes("waits").waits
    holds((w.at + "/a.json is there" if w.of == "codex" else "{ file = .. }") in said and "answer" not in said, said)
  if w.of != "codex": return
  os.mkdir(w.at + "/none", 0)
  w.settings["accounts"][0]["login"] = {"file": w.at + "/none/a.json"}
  said = w.ask().comes("waits").waits
  os.rmdir(w.at + "/none")
  holds("may not read " + w.at + "/none/a.json" in said, said)


@play()
def stays(world):
  """A past stays with the account that has it in its cache, also when the rest of another one is lost sooner, but with no key while a subscription answers. A new past takes that one. So does the model that answered, also once a newer one has its short name, until the past left the cache."""
  w = world(a="", b="")
  ends = lambda name, seconds: w.knows(name, resets=time.time() + seconds)
  ends("a", 99), ends("b", 50)
  one = w.done(order="reset")
  w.goes_on(one)
  ends("a", 9)
  holds(one.by == w.done(order="reset").by == "b", "the past went to another account")
  b = w.settings["accounts"][1]
  b["key"] = b["token"]
  holds(w.done(order="reset").by == "a", "a past stays with a key while a subscription is free")
  del b["key"]
  w.anew("Another")
  holds(w.done("b", order="reset").by == "a", "a new past did not take the account whose rest is lost first")
  both, w.settings["accounts"] = w.settings["accounts"], w.settings["accounts"][1:]
  w.goes_on(w.replies[-1], ["reply1", "129"])
  w.done("b")
  w.settings["accounts"] = both
  w.history[-1] = ["turn", "a fork"]
  holds(w.done("c", order="reset").by == "b", "a fork did not go to the account that answered there last")
  w = world(a="")
  w.goes_on(w.done())
  w.puts("newer")
  used = w.done().last("used")
  holds(used["model"].endswith("-5") and used["read"] >= 0.95 * (used["read"] + used["written"] + used["new"]), used)
  for folder, _, names in os.walk(w.at + "/home/providers/said"): [os.utime(os.path.join(folder, name), (9, 9)) for name in names]
  holds(w.done().last("used")["model"].endswith("-6"), "a past that left the cache stays with the old one")


@play(*ALL)
def python(world):
  """What a model reads is a program that gives the past again, with each image behind the row that names it."""
  w = world(a="")
  w.puts("a.png", b"\x89PNG" * 99)
  w.goes_on(w.done(), ["reply1", "#reply1\n\r\0 '''\"\"\"\\"], ["look", "see\n[image a.png]\nthis"], ["@ada", "\\"])
  w.done()
  body, space = w.asked()[-1]["body"], {"history": [], "say": id}
  exec("\n".join(texts(body)), space)
  past = [one for one in w.history if "program" not in one[0]]
  holds(space["history"] == past if w.of in BROUGHT else sorted(space["history"]) == sorted(past), "another past:", space["history"])  # others take what somebody said apart
  holds(w.of == "desk" or re.search(r'this\\"\\"\\"\]\)"[^()]{0,99}$', json.dumps(body).split("iVBO")[0]), "the image stands elsewhere")  # its result is text alone


@play("desk")
def images(world):
  """Of more images than a request holds the oldest go as words, the others stay put."""
  w, code = world(a=""), "import ask; ask.MOST = 5 << 19; ask.main()"
  for name in "abcd":
    w.puts(name + ".png", (b"\xff\xd8\xff" if name == "c" else b"\x89PNG") + name.encode() * (3 << 18))
  for rows, goes in ((["[image a.png]\n[image b.png]", "[image a.png]\n[image c.png]"], "c"), (["[image c.png]\n[image d.png]"], "cd")):
    w.goes_on(w.done(code=code), *[["look%d" % n, row] for n, row in enumerate(rows)])
    w.done(code=code)
    body = w.sent()
    holds([body.count(base64.b64encode(name.encode() * 900).decode()[8:]) > 0 for name in "abcd"] == [name in goes for name in "abcd"] and "[image a.png]" in body, "not the oldest went:", goes, len(body))
    holds("image/jpeg;base64,/9j/" in body and "image/png;base64,/9j/" not in body, "a jpeg goes out by another name")


@play(*ALL)
def unseen(world):
  """An image that is refused goes no more, and he and the model hear it. The others still go, until none is taken."""
  w = world(a="\nstatus 400 messages.1.image: image could not be processed\n\n\nstatus 404 No endpoints found that support image input")
  def goes(*those):
    one = w.done()
    body = w.sent()
    holds([name for name in "ab" if base64.b64encode(name.encode() * 900).decode()[8:] in body] == [*those], "it goes with other images than", those)
    w.goes_on(one)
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


@play(*ALL)
def together(world):
  """Of forks, and of new agents, that find nothing in the cache one writes what they share, and the others read it, also after a cut."""
  w = world(a="")
  w.goes_on(w.done(), ["ask1", "Look. " * 3000])
  w.goes_on(w.done(), ["reply1", "129"])
  ends = lambda: shutil.rmtree(w.at + "/home/providers/said")
  setup, model = begins("A rule. " * 2000, "A verb. " * 1000), "desk/anthropic/m" if w.of == "desk" else ""
  wrote = lambda one: sum(one.done().last("used")[word] for word in ("written", "new"))
  for shared in w.history[:-1], setup:
    ends()
    before = len(w.asked())
    w.puts("a", "pause 1 | text x\\n")
    for name in "bcd":
      w.history = [*shared, ["ask2", name], ["turn", "9"]]
      w.ask(name, model)
    each = sorted(map(wrote, w.replies[-3:]))
    first, *more = w.asked()[before:]
    holds(len(more) == 2 and min(one["at"] for one in more) > first["at"] + 0.9 and each[1] < 300, "each wrote what they share:", each)
  kept_ = [["@ada", "Go"], ["program reply7", "x = 1\n"], ["reply7", "one"], ["program reply7", "y = 2\n"], ["program past", "forget([], 'It went well')\n"], ["turn", "10"]]
  for w.history in kept_, [*setup, *kept_]: each = wrote(w.ask("e", model))
  holds(each < 300, "after a cut an agent writes what each one begins with")
  holds(all((at := [said.index(one) for one in ("Go", "x = 1", "y = 2", "one", "It went well")]) == sorted(at) for said in ("\n".join(texts(one["body"])) for one in w.asked()[-2:])), "a program that a cut left does not stand between what it read and what it gave")
  setup, newer = begins("Another rule. " * 2000, "A verb. " * 1000), [["program first-folder", "more\n"], ["first-folder", "A newer verb. " * 100]]
  each = [wrote(w.ask("e", model)) for w.history in ([*setup, ["@ada", "Go"], ["turn", "11"]], [*setup, ["@ada", "Go"], *newer, ["turn", "12"]], [*setup, *newer, ["past", "It went on"], ["turn", "13"]])]
  holds(max(each[1:]) < 700, "after a cut what is new in the setup takes all of it out of the cache:", each)
  ends()
  w.history = [*setup[:2], *newer, *setup[4:], ["turn", "14"]]
  holds(wrote(w.ask("e", model)) < 5000, "another folder writes what all begin with")
  told = {at: os.path.getmtime(at) for at in os.scandir(w.at + "/home/providers/said") if at.name[-2:] == "on"}
  for _ in "12": w.goes_on(w.replies[-1], *newer, *setup[4:], ["reply1", "129"]), w.done("e", model)
  holds(all(os.path.getmtime(at) > was for at, was in told.items()), "what others begin with ends while an agent works")


@play()
def keeps(world):
  """The past of an agent at rest, and that of a long reply, is read once more before its maker lets go, and never beside the next reply."""
  w = world(a="")
  short = "import ask; ask.brings(ask.load('ask.json')['settings']); ask.maker(%r).KEEPS = 52; ask.main()" % w.of
  slept = world(a="")
  slept.done(code="import time; wall, rest, slept = time.time, time.sleep, []; time.time = lambda: wall() + sum(slept); time.sleep = lambda s: rest(s) or s == 1 and slept.append(99); " + short, keep=1)
  w.puts("one.png", b"\x89PNG")
  w.history.insert(0, ["@ada", "[image one.png]"])
  w.done(code=short, keep=2)
  time.sleep(8)
  holds(len(w.asked()) == 3, "read again so often:", len(w.asked()) - 1)
  holds(len({json.dumps(one["body"]) for one in w.asked()}) == 1, "what is read to keep it is another past")
  first = w.done(code=short, keep=1).last("used")["kept"]
  holds(first, "the next reply does not say what that cost")
  time.sleep(4)
  w.puts("a", "text x = 1\\n\n" + "pause 3 | text x = 1\\n\n" * 6)  # each read takes longer than the time between two
  asked, second = len(w.asked()), w.done(code=short, keep=5)
  holds(0 < second.last("used")["kept"] < first, "what one reply told is told again by the next:", first, second.rows)
  second.until(lambda _: len(w.asked()) > asked + 1)  # such a read is under way
  w.done()
  asked = len(w.asked())
  time.sleep(5)
  holds(len(w.asked()) == asked, "a keeper went on beside the next reply")
  w.puts("a", "text x = 1\\n | pause 9 | text y = 2\\n")
  one = w.done(code=short, keep=1)
  holds(one.text == "x = 1\ny = 2\n" and len(w.asked()) > asked + 3 and one.last("used")["kept"], "a reply that is longer than the cache lives lets go of its past:", len(w.asked()), one.rows)
  holds(len(slept.asked()) == 1, "after the machine slept a past that is gone is written again, for nobody")


@play()
def unused(world):
  """The account whose rest is lost first answers, and one that its maker shut is never asked again."""
  w = world(a="", b="", c="status 403 Your organization has been disabled", d="status 403 Your account is on hold")
  for name, resets in ("a", 99), ("b", 50), ("c", 9), ("d", 8): w.knows(name, resets=time.time() + resets)
  for name in "ef":
    w.anew(name)
    holds(w.done(name, order="reset").by == "b" and len(w.asked("c")) == len(w.asked("d")) == 1, name, w.asked())
  holds(load(w.known[:-6] + "d.json").get("shut"), "an account on hold counts as signed out")
  rows = {one["name"]: one["why"] or "" for one in w.runs("models")[-1]["accounts"]}
  holds("disabled" in rows["c"] and "on hold" in rows["d"] and not rows["b"], "the view does not say why:", rows)


@play()
def hours(world):
  """An account with a limit of some hours answers before one that has a week alone, also when that week ends sooner. A free reset is still used up before its day, and an account that never answered is tried."""
  w, now = world(a="", b=""), time.time()
  week = {"limits": {"week": [0.1, now + 5e5]}, "resets": now + 5e5}
  for case, known, who in ("a week alone", week, "a"), ("a free reset", dict(week, free=[now + 1e5]), "b"), ("never asked", {}, "b"):
    w.knows("a", limits={"5 h": [0.1, now + 9e3], "week": [0.1, now + 9e5]}, resets=now + 9e5), w.knows("b", **known)
    w.anew(case)
    holds(w.done(case, order="reset").by == who, case, "gives", w.replies[-1].text)


@play()
def first(world):
  """One command puts an account first and tries it at once, and a free reset is used up before its day."""
  w = world(a="limit 3600", b="")
  w.done()
  holds(w.look("b")["set"]["accounts"][0]["name"] == "b" and w.look("a")["set"]["order"] == "list", "b is not the first")
  holds(w.done().by == "a", "the limit of a is not forgotten")
  for name, resets in ("a", 9e5), ("b", 5e5): w.knows(name, resets=time.time() + resets)
  for free, who in ("none", "b"), (time.strftime("%Y-%m-%d", time.localtime(time.time() + 1e5)), "a"), ("2020-01-01", "b"):
    w.look("a", free)
    w.anew(free)
    holds(w.done(order="reset").by == who, free, "gives", w.replies[-1].text)
  w.settings["order"] = "reset"
  holds("in your order now" in w.look("b")["says"], "he does not hear that the order changed")


@play("desk")
def keyed_port(world):
  """A server of this machine that wants a key takes it once by /login local PORT, from a file too, and what `furb carries` runs for its port adds it, so the other machine sends none."""
  class Wants(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
      right = self.headers["Authorization"] == "Bearer sk-port"
      self.send_response(200 if right else 401)
      self.end_headers()
      if right: self.wfile.write(b'{"data": [{"id": "voice"}]}')
    def log_message(self, *_): pass
  server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Wants)
  threading.Thread(target=server.serve_forever, daemon=True).start()
  w, port = world(a=""), server.server_address[1]
  w.settings.update(ports=[port], accounts=[])
  why = [row["why"] for row in w.runs("models")[-1]["accounts"] if row["name"] == "local"]
  holds("/login local %d" % port in str(why), "a locked server says nothing:", why)
  for open_ in {"x": {"url": ":1", "reads": 0}}, {}:
    pc = world()
    pc.puts("furb", '''#!%s
import json, subprocess, sys
for line in sys.stdin if sys.argv[1] == "link" else ():
  found = "settings" not in line and json.loads(subprocess.check_output([sys.executable, "-B", "-c", "import json, look; print(json.dumps(look.servers(%d) | %r))"], env=%r))
  print(json.dumps({"given": {"value": found or {"keys": [{"key": "kits.providers.lends", "value": True}, {"key": "kits.providers.ports", "value": [%d]}]}}}), flush=True)
''' % (sys.executable, port, open_, w.env, port))
    os.chmod(pc.at + "/furb", 0o700)
    pc.env["FURB"] = pc.at + "/furb"
    pc.settings.update(machines=["mac"])
    rows = [row for row in pc.runs("models")[-1]["accounts"] if row["name"] == "mac"]
    holds(len(rows) == 1 and "/login local %d on mac" % port in str(rows), rows)
    holds("itself" in str(pc.runs("login", "local", "%d on mac" % port)))
  way, ask_ = "%s/home/ports/%d" % (w.at, port), b"GET /v1/models HTTP/1.1\r\nHost: pc\r\nConnection: close\r\n\r\n"
  said = w.runs("login", "local", str(port), said="sk-wrong\n")
  holds("does not list" in said[-1]["done"] and not os.path.exists("%s/home/providers/keys/port-%d" % (w.at, port)), "a wrong key is kept:", said)
  with open(w.at + "/its.key", "w") as file: file.write("sk-port\n")
  said = w.runs("login", "local", str(port), said=w.at + "/its.key\n")
  holds("by your other machines" in said[-1].get("says", ""), said)
  w.runs("login", "local", str(port), said="sk-wrong\n")
  holds(os.path.exists(way), "a wrong key took the one that works")
  with subprocess.Popen([way], env=w.env, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as pipe:
    pipe.stdin.write(ask_)
    pipe.stdin.flush()
    got = pipe.stdout.read()
  holds(b" 200 " in got and b"voice" in got, "the key is not added on the way:", got)
  w.runs("login", "local", "-%d" % port)
  holds(not os.path.exists(way) and os.path.exists(w.at + "/its.key"), "his own file is gone, or the way stays")
  server.shutdown()

@play("desk")
def afar(world):
  """A machine with no account is answered by those of another one: its models are listed, a request runs there and no key or sign-in comes along. While that one sleeps it says so and goes on by itself, and at a limit the next account there answers."""
  mac, pc, spare = world(a="", b=""), world(), world(a="")
  mac.settings.update(machines=["my"])
  save(mac.at + "/home/providers/lists/my.json", {"q": {}})
  save(mac.at + "/home/providers/far/my.json", {"models": {"desk/z": {"by": "z"}}})
  mac.runs("models")
  pc.puts("furb", '''#!%s
import json, os, subprocess, sys
MAC = %r
if sys.argv[1] == "carries":
  if os.path.exists(MAC + "/asleep"): sys.exit(1)
  if not os.path.exists(MAC + "/drops"): os.execv(MAC + "/home/ports/providers", ["providers"])
  for line in subprocess.Popen([MAC + "/home/ports/providers"], stdout=subprocess.PIPE).stdout:  # it falls asleep behind the first words
    os.write(1, line)
    if b'"text"' in line: sys.exit(1)
for line in sys.stdin: print(json.dumps({"given": {"value": {"keys": [{"key": "kits.providers.lends", "value": True}, {"key": "kits.providers.ports", "value": []}]} if "settings" in line else json.load(open(MAC + "/home/providers/afar.json"))["told"] if "offers" in line else {}}}), flush=True)
''' % (sys.executable, mac.at))
  os.chmod(pc.at + "/furb", 0o700)
  pc.env["FURB"] = pc.at + "/furb"
  pc.settings.update(machines=["mac"], fallback=["local/m"], accounts=[], ports=[int(spare.url.rpartition(":")[2])])
  told = pc.runs("models")[-1]["models"]
  holds(told.get("desk/m", {}).get("by") == "a on mac" and not {"my/q", "desk/z"} & told.keys(), told)
  one = pc.done(model="desk/m")
  holds(one.by == "a" and one.last("used")["by"].endswith(" on mac") and len(mac.asked("a")) == 1, one.rows)
  keys = [name for folder, _, files in os.walk(pc.at) for name in files if name in ("a", "a.key", "b.key")]
  holds(not keys, "a key or an account lies there:", keys)
  mac.puts("asleep")
  one = pc.ask(model="desk/m").comes("waits").until(lambda one: "mac doesn't answer" in one.waits)
  holds(not one.last("done") and len(mac.asked()) == 1, one.rows)
  os.remove(mac.at + "/asleep")
  holds(one.done().by == "a" and len(mac.asked()) == 2, one.rows)
  mac.puts("drops")
  pc.ask(model="desk/m").done("cut: the link to mac broke off")
  holds(len(mac.asked()) == 3, "it ran twice:", len(mac.asked()))
  os.remove(mac.at + "/drops")
  mac.knows("a", full={"all": time.time() + 3600}, tried=time.time())
  one = pc.done(model="desk/m")
  holds(one.by == "b" and one.last("used")["by"].startswith("b"), one.rows)
  mac.knows("b", full={"all": time.time() + 3600}, tried=time.time())
  pc.done(model="desk/m")
  holds(len(spare.asked()) == 1, "at the limit of that machine its fallback here sits idle")
  for name in "a", "b": mac.knows(name, full={"all": time.time() + 3}, tried=time.time())
  pc.settings.update(ports=[1])
  one = pc.done(model="desk/m")
  holds(one.last("used")["by"].endswith(" on mac"), "a closed fallback holds the reply back:", one.rows)
  for one in mac.settings["accounts"]: one["url"] = "http://127.0.0.1:1"
  mac.runs("models")
  pc.settings.update(ports=[int(spare.url.rpartition(":")[2])])
  holds("mac: " == pc.ask(model="desk/m").comes("waits").until(lambda one: one.waits).waits[:5], "a host that is down there is no limit")


@play("desk")
def local(world):
  """A model of this machine is found by itself, also once its server comes back, and goes with it. One that takes no effort or image is asked at once without it, and no model is shown a tool."""
  w = world(a="")
  holds(w.done(model="local/m", accounts=[], ports=[int(w.url.rpartition(":")[2])]).by == "a")
  holds("(since" in w.ask(model="local/m", accounts=[], ports=[1]).comes("waits").waits)
  w.settings.update(accounts=[], ports=[1])
  holds("m" in load(w.at + "/home/providers/lists/local.json") and not w.runs("models")[-1]["models"], "a server that stopped still offers its models")
  w = world(a="status 400 reasoning_effort is not supported\ntext y = 2\\n")
  one = w.done(model="desk/m/high")
  holds(one.text == "y = 2\n" and not one.waits and len(w.asked()) == 2, one.rows)
  w.settings["accounts"][0]["url"] += "/x"
  holds("/v1/x answers: " in w.ask().comes("waits").waits, "no address")


@play("codex")
def renews(world):
  """A sign-in that ended is renewed by one process alone, and one that names no file says what it needs. ChatGPT itself tells of a free reset, so nobody sets one."""
  w = world(a="")
  try: got = w.look("a", "2099-12-31")
  except IndexError: got = None  # it ended with a refusal
  holds(not got, got)
  w.puts("a.json", json.dumps({"access": token("a", 1), "refresh": "r", "expires": 1000, "account": "a"}))
  go = "import os, time, ask\nwhile not os.path.exists(%r): time.sleep(0.01)\nask.main()" % (w.at + "/go")  # all at one moment
  three = [w.ask(name, code=go) for name in "abc"]
  time.sleep(1)
  open(w.at + "/go", "w").close()
  for one in three: one.done()
  with open(w.at + "/renewed") as file: holds(file.read() == "x", "renewed more than once")
  w = world(a="status 401 it was taken back\n")
  holds(not w.done().waits and os.path.exists(w.at + "/renewed"), "one that OpenAI refuses before its end is not renewed")
  w.settings["accounts"][0]["login"] = {"env": "TOKEN"}
  w.ask().until(lambda one: "needs a file" in json.dumps(one.rows))


def goes_on_without(w, model):
  w.history[:0] = begins()
  for text in "x\n", "y\n": holds(w.done(model=model + "/high").text == text, "it does not go on to", text)


@play("openai")
def by_responses(world):
  """By a key of OpenAI a model thinks with its effort. Who may read no thought goes on without that, and an older model by Chat Completions."""
  w = world(a="status 400 You must be verified to generate reasoning summaries\ntext x\\n\nstatus 400 Unsupported parameter: store\ntext y\\n\nstatus 400 Flagged by our usage policy\n")
  goes_on_without(w, "openai/gpt-6-luna")
  w.ask().done("refused")
  asked, used, whole = [one["body"] for one in w.asked()], w.replies[0].last("used"), {"summary": "auto", "effort": "high"}
  holds([one[-2] for one in asked] == [whole, {"effort": "high"}, whole, "high", {"summary": "auto"}], "not its effort, or asked twice:", [one[-2] for one in asked])
  holds(used["written"] and not used["new"] and str(asked[0]).count("prompt_cache_breakpoint") == 3, "what new agents share is paid anew, or at a wrong price:", used)
  w.replies[0].until(lambda _: load(w.at + "/home/providers/lists/openai.json"))  # it comes after the reply
  holds("There are: low, max" in w.ask(model="openai/m/high").comes("waits").waits, "nobody says its efforts")
  w = world(a="text x\\n | phase commentary\n")
  w.goes_on(w.done(), ["reply1", "1"])
  w.done()
  holds(w.sent().count('"phase": "commentary"') == 1, "its message goes back with no phase")


@play("anthropic")
def by_messages(world):
  """By a key of Anthropic a model thinks with its effort, and one that takes no thinking or no effort goes on without it. All that new agents share is marked for the cache."""
  w = world(a="status 400 adaptive thinking is not supported on this model\ntext x\\n\nstatus 400 This model does not support the effort parameter.\ntext y\\n\n")
  goes_on_without(w, "anthropic/claude-haiku-5-5")
  asked, high, thinks = [one["body"] for one in w.asked()], {"effort": "high"}, {"type": "adaptive"}
  holds([one[-2:] for one in asked] == [[high, thinks], [high, None], [high, thinks], [None, thinks]], "not its effort, or asked twice:", [one[-2:] for one in asked])
  holds(str(asked[0]).count("cache_control") == 4, "what new agents share is paid anew")


@play("quill", "desk")
def at_once(world):
  w = world(a="pause 1 | text x\\n\n" * 2)
  w.settings["accounts"][0]["at_once"] = 1
  for one in [w.ask(name) for name in "ab"]: one.done()
  first, second = w.asked()
  holds(second["at"] - first["at"] > 0.9, "two at once")


@play(*ALL)
def models(world):
  w = world(a="limit 3600", b="")
  if w.of == "desk":
    said = w.prints(json.dumps({"settings": w.settings}), "-c", "import threading, ask; both, was = threading.Barrier(2), ask.openai.models; ask.openai.models = lambda one, how: (one.of == 'desk' and both.wait(5), was(one, how))[1]; ask.models()")
    holds([one["name"] for one in said[-1]["accounts"] if one["of"] == "desk"] == ["a", "b"], "one account waits for the other:", said)
  if w.of == "codex": save(w.at + "/home/providers/lists/codex.json", {"gpt-6-sol": {"price": [5, 30, 0.5, 5]}, "gpt-6-luna": {"price": [1, 6, 0.1, 1], "effort": "high"}, "gpt-6-terra": {"price": [2, 12, 0.2, 2]}})
  w.done()
  holds(w.of != "codex" or '"effort": "high"' in w.sent(), "it is asked with another effort than its list says")
  os.makedirs(w.at + "/codex")
  w.puts("codex/config.toml", "model = 'gpt-6-luna' # his\n\"model_reasoning_effort\" = 'low'\n" + '[profiles.x]\nmodel = "another"\n')
  w.env["CODEX_HOME"] = w.at + "/codex"
  if w.of in BROUGHT:
    path = "%s/home/providers/lists/%s.json" % (w.at, w.of)
    w.replies[-1].until(lambda _: SMALL[w.of][0] in load(path))  # what stands beside a reply is written once it is done
    save(path, {"of-a-newer-furb": {}})
  if w.of == "desk": w.settings["accounts"].append(dict(w.settings["accounts"][0], name="openrouter", of="openrouter")); w.settings["accounts"].insert(0, dict(w.settings["accounts"][0], name="late", of="late", url=w.url + "/late/v1"))
  said = (w.runs("models") or [{}])[-1]
  holds("models" in said, "a name that this furb cannot ask hides all others")
  holds(w.of != "desk" or [*said["models"]][0][:5] == "late/", "the order of the models is that in which their services answered:", said["models"])
  holds("of-a-newer-furb" not in said["models"], "a name that this furb cannot ask is offered:", said)
  holds(w.of != "codex" or said["first"] == "codex/gpt-6-luna/low", "the model that he had set in Codex is not the first:", said["first"])
  if w.of == "codex":
    for name in "tomllib", "pip": w.puts("codex/%s.py" % name, "raise ImportError")
    w.puts("codex/config.toml", 'model = "gpt-6-luna"\nmodel_reasoning_effort = "low"\n[half')
    had = w.env.get("PYTHONPATH", "")
    for w.env["PYTHONPATH"] in had, w.at + "/codex": holds(w.runs("models")[-1]["first"] == "codex/gpt-6-luna/low", "half written, or with no reader of TOML, it is not")
    w.env["PYTHONPATH"] = had
  rows = {one["name"]: one for one in said["accounts"]}
  small = SMALL[w.of][0]
  holds(w.of != "desk" or [said["models"][one]["price"] for one in (small, "openrouter/m")] == [None, [2, 10, 2, 2]], "what a model costs:", said)
  for one, its in {"desk": {"openrouter/m": "low", "openrouter/n": None}, "codex": {small: "low"}}.get(w.of, {}).items(): holds(said["models"][one]["effort"] == its, "its usual effort:", said)
  holds(said["models"][small]["takes"] == ["image"] and (w.of != "codex" or said["models"]["codex/gpt-6-terra"]["takes"] == ["text"]), "what it takes:", said)
  holds(rows["a"]["until"] and "limit" in rows["a"]["why"] and not rows["b"]["why"] and said["models"][small]["by"] == "b" and said["names"].get("cheap") == (None if w.of == "desk" else small), "of two that he pays by use one is taken, or the only one is not:", said)
  theirs = {"codex": ("codex/gpt-6-terra", "/.local/state/opencode/model.json", {"recent": [{"providerID": "openai", "modelID": "gpt-6-terra"}, {"providerID": "openai", "modelID": "gpt-6-sol"}]}), "desk": ("openrouter/m/high", "/.pi/agent/settings.json", {"defaultProvider": "openrouter", "defaultModel": "m", "defaultThinkingLevel": "high"})}
  if w.of in theirs:
    first, path, held = theirs[w.of]
    os.remove(w.at + "/codex/config.toml"); os.makedirs(os.path.dirname(w.at + path)); save(w.at + path, held)
    holds((first_ := w.runs("models")[-1]["first"]) == first, "the model that he took in Pi or OpenCode is not the first:", first_)
    named_ = [one for one, _ in w.prints("", "-c", "import json, common; print(json.dumps([*common.their_models()]))")[0]]
    holds(w.of != "codex" or named_[-3:] == [first, "chatgpt/gpt-6-terra", "openai/gpt-6-terra"], "a key billed by use goes before the plan:", named_)


@play("codex")
def left(world):
  """What is left stands there with no reply, also once OpenAI began a limit anew before its day. Two names of one subscription say so, and one of them shows its limits."""
  w, now = world(a="", b=""), time.time()
  for name in "ab": w.knows(name, limits={"week": [0.78, now + 5e5]}, full={"all": now + 5e5}, why="at its weekly limit", parked=now - 9)
  w.puts("usage", json.dumps({"rate_limit": {"allowed": True, "primary_window": {"used_percent": 0, "limit_window_seconds": 604800, "reset_at": 2e9}, "secondary_window": None}}))
  rows = [one for one in w.runs("models")[-1]["accounts"] if one["of"] == w.of]
  holds([one["limits"] for one in rows] == [{"week": [0, 2e9]}] * 2 and not any(one["why"] or one["twin"] for one in rows) and rows[0]["told"] >= now, rows)
  for name in "ab": w.knows(name, looked=now, whose="x", limits={"week": [0.5, 2e9]})
  rows = [one for one in w.runs("models")[-1]["accounts"] if one["of"] == w.of]
  holds([(one["twin"], [*one["limits"]]) for one in rows] == [(None, ["week"]), (rows[0]["name"], [])], rows)


@play("chatgpt")
def own_name(world):
  """By the way for open tools he says yes first, furb is registered once under its own name, and one account answers him alone."""
  w = world()
  path = w.at + "/home/providers/keys/plan/chatgpt.json"
  def enters(code, yes="yes", name="chatgpt"):
    said = w.runs("login", "chatgpt", *[name] * (name != "chatgpt"), said="%s\nhttp://127.0.0.1:1/auth/callback?client_id=oaiapp_1&code=%s\n" % (yes, code))
    for one in said: w.settings.update(one.get("set", {}))
    return said[-1]["done"], dict(urllib.parse.parse_qsl("".join(one.get("open", "") for one in said).partition("?")[2]))
  first = enters("less")[1]
  for why, *words in (("without your yes", "a", "no"), ("no leave", "less"), ("not for furb", "other")): holds(why in enters(*words)[0] and not load(path), "no word of", why)
  (no, kept), (none, again) = enters("a"), enters("a")
  holds(not no and [first["client_id"], first["agent_name_hint"], first["redirect_uri"][:17], kept["client_id"]] == ["dynamic_agent_client", "furb", "http://127.0.0.1:", "oaiapp_1"], first)
  holds(not none and again["client_id"] == "oaiapp_1" and again["ext_agent_host_id"] == first["ext_agent_host_id"], "furb is registered twice:", none, again)
  holds("one account" in enters("a", name="b")[0], "a second account is taken")
  enters("&error=x")
  holds(enters("a")[1]["client_id"] == "dynamic_agent_client", "stays")
  save(path, dict(load(path), expires=1000))
  w.puts("a")
  w.goes_on(w.done(), ["@bob", "On"])
  with open(w.at + "/traded") as file: last = json.loads(file.read().splitlines()[-1])
  holds([last["grant_type"], last["client_id"], last["resource"]] == ["refresh_token", "oaiapp_1", w.url + "/v1"], last)
  w.ask().done("refused")
  holds(len(w.asked()) == 1, "OpenAI is asked for another person")
  for one in w.runs("login", "chatgpt", "-chatgpt"): w.settings.update(one.get("set", {}))
  holds(not load(path) and not enters("a", name="b")[0], "signed out, he cannot take another account")


@play("desk")
def login(world):
  """A key goes into a file of its own, never into a line. One that is refused changes nothing."""
  w = world(a="")
  said = w.runs("login", "desk", "a", said="sk-wrong\n")
  holds("no such key" in said[-1]["done"] and not any("set" in one for one in said), said)
  said = w.runs("login", "desk", "a", said="sk-secret\n")
  holds(" desk/NAME" in str(said[-1]) and any("set" in one for one in said) and "sk-secret" not in json.dumps(said), said)
  w.settings.update(said[-2]["set"])
  w.settings["accounts"].append(dict(w.settings["accounts"][0], name="b-c"))
  holds("differs from b-c" in str(w.runs("login", "desk", "b.c", said="sk-secret\n")), "the key of b.c takes the place of that of b-c")
  w.settings["accounts"][1:] = [dict(w.settings["accounts"][0], key={"file": "/old"})]
  said = w.runs("login", "desk", "a", said="sk-secret\n")
  holds([one["name"] for line in said for one in line.get("set", {}).get("accounts", ())] == ["a"], "an account that stood there twice still does:", said)
  w.settings["accounts"].pop()
  w.runs("login", "desk", "-a")
  holds(not os.listdir(w.at + "/home/providers/keys"), "his key stays on the disk")
  said = w.runs("login", "local")
  holds(said and not any("asks" in one for one in said), "a server of this machine is asked for a key:", said)
  for its, says in ("/none", " azure/NAME"), ("/late/v1", "signed in"):  # no list, and one by a key
    said = w.runs("login", "azure", said=w.url + its + "\n$ echo sk-secret\n")
    holds("your-resource" in str(said[0]) and w.url in str(said[-2]) and says in str(said[-1]), said)
  said = w.runs("login", "openrouter", said="123456\n?state=old&code=1\n")
  holds(sum("asks" in one for one in said) == 3, "nobody says that this is no address of the page:", said)
  for own in [], [{"name": "claude", "of": "claude"}]:
    w.settings["accounts"] = own
    holds("type /login claude" in str(w.runs("login", "claude", said="x\n")), "a shell asks for a key in place of Claude Code")
  holds("is signed out" in str(w.runs("login", "claude", "-claude")), "an account of a kit that is off stays for ever")


@play("desk")
def key_of_another(world):
  """A key that OpenCode or Pi keeps here signs him in with no word. What they renew stays theirs, a refused key leads to the page that gives a new one, and a second account asks for its own."""
  import sqlite3
  w = world(a="")
  w.settings["accounts"] = []
  for path, held in ("/.pi/agent/auth.json", {"desk-x": {"type": "api_key", "key": "sk-pi"}, "openai-codex": {"type": "oauth", "access": "o", "refresh": "r"}, "openrouter": {"type": "oauth", "access": "sk-or", "refresh": ""}, "azure": {"type": "api_key", "key": "!echo sk-run"}, "groq": {"type": "api_key", "key": "$GROQ"}}), ("/.local/share/opencode/auth.json", {"https://a.b": {"type": "wellknown", "key": "A_TOKEN", "token": "t"}, "openai": {"type": "api", "key": "sk-wrong"}}):
    os.makedirs(os.path.dirname(w.at + path))
    save(w.at + path, held)
  with contextlib.closing(sqlite3.connect(w.at + "/.local/share/opencode/opencode.db")) as made, made:
    made.execute("CREATE TABLE credential (integration_id, value, active, time_created)")
    made.executemany("INSERT INTO credential VALUES (?, ?, ?, 1)", [("xai", '{"type": "key", "key": "sk-new"}', 1), ("xai", '{"type": "key", "key": "sk-old"}', 0), (None, "{}", 0)])
  said = w.prints("", "-c", "import json, look, common; print(json.dumps(look.here())); print(json.dumps(common.theirs()))")
  holds(said[0] == {"openai": "OpenCode", "xai": "OpenCode", "desk-x": "Pi", "openrouter": "Pi", "azure": "Pi"} and said[1]["xai"][1] == "sk-new" and said[1]["openrouter"][1] == "sk-or", said)
  said = w.runs("login", "azure", said=w.url + "/v1\nsk-asked\n")
  holds([one["asks"][:14] for one in said if "asks" in one] == ["The address of"] and {"run": "echo sk-run"} in [one["key"] for one in said[-2]["set"]["accounts"]], "he is asked for a key that is here:", said)
  said = w.runs("login", "azure", "b", said=w.url + "/v1\nsk-asked\n")
  holds(sum("asks" in one for one in said) == 2, "a second account takes the key of the first:", said)
  save(w.at + "/.pi/agent/auth.json", {"azure": {"type": "api_key", "key": "sk-wrong"}})
  said = w.runs("login", "azure", said=w.url + "/v1\nsk-asked\n")
  holds("The key from Pi no longer works. " in str(said) and "sk-wrong" not in str(said) and "set" in str(said), said)


@play()
def no_page(world):
  """Who is signed in already is told so and gets no page, until a reply finds that it holds no more."""
  w = world(login="")
  said = w.runs("login", w.of)
  holds("signed in already, as ada@example.com" in str(said) and not said[1:], said)
  for learned in {"no": "not signed in"}, {"no": "", "why": "on hold", "shut": time.time() + 9999}:
    w.knows(w.of, **learned)
    said = w.runs("login", w.of)
    holds("signed in already" not in str(said), "he cannot sign in again:", learned, said)


@play("codex")
def from_afar(world):
  """By Tailscale one short address leads his phone to the page and back, and lets in nobody else. A device without it brings the code of that page, and OpenAI takes the one that furb shows, over a network that breaks off. What he gives up before the page is there opens none."""
  w = world(a="")
  begins = """import ask, chatgpt, common, openai, os, signal
signal.alarm(20)
chatgpt.PORT, opened = 0, common.opened
common.opened = lambda url, *more: opened(url.replace("https://ada.net", "http://127.0.0.1" + ":9/" * (not os.path.exists(os.environ["FURB_HOME"] + "/../shown"))), *more)
openai.proves, openai.got = lambda *_: True, lambda url, body=None, **_: body and ask.say(**body) or {"key": "sk-o"}
ask.starts()"""
  def enters(service, acts=str, said=""):
    with subprocess.Popen([sys.executable, "-B", "-c", begins, "login", service, "b"], env=w.env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8") as page:
      page.stdin.write(json.dumps({"settings": w.settings}) + "\n" + said)
      page.stdin.flush()
      one = json.loads(page.stdout.readline() or "{}")
      acts(one)
      return one, [json.loads(line) for line in page.stdout]
  def gets(port, path, who):
    line = http.client.HTTPConnection("127.0.0.1", port)
    line.request("GET", path, headers={"X-Forwarded-For": "1", "Tailscale-User-Login": who})
    got = line.getresponse()
    return got.status, dict(urllib.parse.parse_qsl((got.getheader("Location") or "").partition("?")[2]))
  def taps(one):
    port = one["open"].rpartition(":")[2]
    holds(one["open"] == "https://ada.net:" + port and "callback" not in one["asks"] and gets(port, "/", "eve")[0] == 403, "anybody signs in there:", one)
    to = gets(port, "/", "ada")[1]
    gets(port, to["callback_url"].partition(port)[2] + "?code=1&state=" + to["state"], "ada")
  w.puts("net", json.dumps({"BackendState": "Running", "CertDomains": ["ada.net"], "Self": {"UserID": 7}, "User": {"7": {"LoginName": "ada"}}}))
  said = enters("openrouter", taps)[1]
  with open(w.at + "/shown") as file: shown = file.read().strip()
  holds("set" in str(said) and any(subprocess.call(["kill", "-0", shown], stderr=subprocess.DEVNULL) or time.sleep(0.1) for _ in range(50)), "he is not signed in, or that way stays open:", said)
  w.puts("shut")
  os.remove(w.at + "/shown")
  one, said = enters("openrouter", said="1" * 36 + "\n")
  holds("localhost" in one.get("open", "") and "callback" not in one["asks"] and said[:1] and said[0].get("code") == "1" * 36, "that page has a code of its own, and comes at once where Tailscale refuses:", one, said)
  w.knows("a", whose="a")
  one, said = enters("codex")
  holds("subscription of a," in str(said), "nobody says that both are one subscription:", said)
  holds("AB-12" in one["asks"] and "paste" in one["asks"] and load(w.at + "/home/providers/keys/b.json"), "a code of OpenAI is lost:", one, said)
  w.puts("late")
  said = w.runs("login", "openrouter")
  holds("given up" in str(said) and "open" not in str(said[:-1]), "a page opens that nobody wants:", said)


@play("desk")
def same_name(world):
  """A machine whose name equals that of a maker of another kit but for its signs is named and lends nothing, since both would share one list."""
  w = world(a="")
  w.settings.update(machines=["quill_labs"], makers=w.settings["makers"] + [dict(w.settings["makers"][0], path=w.at + "/quill-labs.py", models=["labs*"])])
  rows = [one for one in w.runs("models")[-1]["accounts"] if one["name"] == "quill_labs"]
  holds(len(rows) == 1 and "something else has this name" in rows[0]["why"], rows)


@play()
def small(world):
  """A program that waits is small: compiled once, and with no network of Python."""
  w = world()
  said = w.prints('{"settings": {"accounts": []}}', "-Xpycache_prefix=%s/compiled" % w.at, "-c", "import start, sys; print(int('http.client' in sys.modules))", "login", "desk", "-b")
  holds(said[1:] == [0] and os.path.exists(w.at + "/compiled"), said)


# Each breaks one place, and the play of that name has to see it.
FAULTS = [(law, file, old, new) for file, laws in {
  "start.py": {"small": [("not sys.pycache_prefix", "True")]},
  "common.py": {
    "small": [("import base64,", "import http.client, base64,")],
    "unread.desk": [("  except FileNotFoundError: raise", "  except ZeroDivisionError: raise")],
    "apart": [("one.join(max(0, until - time.time()))", "one.join()"), ('"who" in known or', "0 and")],
    "full": [('if mine: known["tried"] = time.time()', "pass")],
    "cut": [("PLAIN.get(status if status in PLAIN else found)", "None")],
    "disk": [("      held.update(known)\n", "")],
    "limit": [("(usage|spend)[", "(spend)[")],
    "signed_out": [('at > known.get("signed", 0)', "True")],
    "unused": [("account is on hold|", ""), ("now + 86400", "now")],
    "fallback": [('name if no.only != "all" else "all"', '"all"'), ('if one not in ("all", name)', "if False")],
    "one_out": [('max(known.get("signed", 0), time.time() - 1800)', "0")],
    "from_afar": [('self.headers["Tailscale-User-Login"] != self.server.him', "False"), (" & read _; kill 0'", "'"), (r'if re.fullmatch(r"[\w-]{36}", said)', "if False"), (" and server.shown.poll() is None", ""), (' or ways.put("")', "")],
    "models": [('["codex", "chatgpt"] * (of == "openai") + ', ""), ('["codex", "chatgpt"] * (of == "openai") + [CALLED.get(of, of)]', '[CALLED.get(of, of)] + ["codex", "chatgpt"] * (of == "openai")')],
    "key_of_another": [('not one.get("refresh") and', ""), ('if one.get("type") in ("api", "api_key", "key") else', 'if "key" in one else'), (" ORDER BY active, time_created", ""), ('not in ("", "$")', "")],
    "login": [("if said[0] != \"/\"", "if False"), (' * ours(said)', "")],
    "first": [("self.known().get(\"resets\") or 0, *self.free()", "self.known().get(\"resets\") or 0"), (" if end > time.time()]", "]")],
    "hours": [('name.endswith(" h")', "False"), ("limits and not self.free() and", "limits and")],
  },
  "ask.py": {
    "keyed_port": [(' or known.get("locked")', ""), (" on (.+)", " at")],
    "from_afar": [('if not out and mine.known().get("looked") == was', "if False")],
    "full": [("till() != were or ", ""), ("if own[1:]", "if 0")],
    "limit": [('(way.account.billed, cold(way))', '(cold(way) or way.account.billed)'),
      ("for place in reversed(self.places) if", "for place in self.places if")],
    "stays": [('self.model = warm.get("model") if', "self.model = None if"), ("time.time() - touched(place) < (self.maker.KEEPS or 3600)", "os.path.exists(place)"),
      ('(way.account.billed, cold(way))', '(cold(way), way.account.billed)'),
      ('"model": self.used.get("model"), **kept, "account": self.account.name', '"model": self.used.get("model"), "account": self.account.name, **kept'),
      ("way.account.name != warm.get(way.model)", "False")],
    "cut": [("if not program.text: raise", "if 0: raise"), ('no.kind == "no network"', "False"), ('known["since"] if time.time() - known.get("last", 0) < 900 else t.since', "t.since")],
    "disk": [("tidy(lambda: save(t.places[-1],", "(lambda *_: None)(save(t.places[-1],")],
    "hangs.desk": [(" or told and here() != t.at", "")],
    "hangs": [('"cut: " + gone', '"cut: %s" % no'), ('tells("")  #', "0  #"), ("came + quiet: told", "t.spoke + quiet: told"),
      ("if time.time() >= end or", "if time.time() >= end and not t.used or"), ("until or here() != t.at", "until"), ("return at, touched(stands(\"again\"))", "return at"), ('t.stall = min(t.stall, 2 * t.settings["quiet"])', "pass"), ("t.spoke = time.time()\n        if", "if"),
      ("min(came + min(t.stall, sign), t.spoke + 6 * stall)", "t.spoke + stall"), ("sign = stall, 4 * quiet", "sign = stall, stall")],
    "unseen": [("known.update(dict.fromkeys(names, why))", "pass"), (" or [*self.pictures]\n", "\n"),
      ("if name in self.pictures] or", "if False] or"), ('("refused", "person") and not', '("refused",) and not')],
    "login": [("tidy(lambda: os.remove(place", "(lambda _: 0)((place"), ("if same and not out", "if 0"), ("[*{(one[\"of\"], one[\"name\"]): one for one in settings.get(\"accounts\") or ()}.values()]", "settings[\"accounts\"]"), ('if service == "claude" and', "if 0 and"), ('and name[:1] != "-"', "and not own"), (' and name[:1] != "-"', "")], "no_page": [("if who: return", "if 0: return"), ('his.ready("", 0) and ', ""), ('not his.known().get("no") and ', "")],
    "signed_out": [("learns(signed=time.time(), ", "learns(")],
    "unused": [('max(end, known.get("shut", 0)) > time.time() and', "end > time.time() and")],
    "keeps": [(" and time.time() <= t.read + t.maker.KEEPS:", ":"), ("left and left - 1", "left - 1 if left else 0"),
      ("      t.shown = set()", "      pass"),
      (' and not over.is_set() and load(agent).get("ask") == START', ""),
      ('not over.is_set() and load(agent).get("ask") == START', '(time.time() >= t.read + t.maker.KEEPS - 50 or not over.is_set() and load(agent).get("ask") == START)'),
      ("t.kept = 0", "pass")],
    "fallback": [("digest(5, way.service, way.name, ", "digest(5, way.service, ")],
    "steps_in": [("if stops > 1 and way in", "if stops and way in"), ('if others: no.kind = "cut"', "pass"), ("stops > 1 and own and", "False and"), ('not one.account.billed or', "True or"), ('if not settings.get("steps_in")', "if False"),
      (" and way in all_", ""), (' or "flagged"', ' and "flagged"'), (' or service in openai.SERVICES.keys() - BROUGHT and not one.get("url")', ""), ("all_ = others", 'all_, lost = others, ""'), ('.get(ask["model"], (0, ""))', '.get(small := "quill-small", (0, ""))'), ("+ (back is True)", "+ 0"), ('(*known.pop("stopped", {}).get(ask["model"], (0, "")), None)[:3]', 'known.pop("stopped", {}).get(ask["model"], (0, "", None))')],
    "cache": [("t.thought.append(value)", "t.thought[:] = [value]"), (" and one not in self.shown", ""),
      ("named_in(self.turns[:n])", "()"), ('if kept.get("beside") == self.beside(n, *more) and', 'if False and')],
    "one_out": [("cold(way) and way.account.lacks(way.name)", "False")],
    "all_out": [("each[1] if each[1] in ends else 9e9", "0"), ('      lost = ""', "      pass"), ("if names[1:]", "if 0")],
    "at_once": [("fcntl.LOCK_EX |", "fcntl.LOCK_SH |")],
    "apart": [("except Exception as no:\n      def fails", "except KeyError as no:\n      def fails")],
    "made_up": [("(n < 4 or", "(n < 99 or"), ("|\\d)?\\s*$", "|\\d|\\w+ = 0)?\\s*$"), ("_ = None|", ""), ("[#\\s]*", "\\s*"), ("\\W{0,3}", ""), ("(?:# )?", ""), ("?= ?(None|", "?= ?(X|"), ("unexpected indent|unindent", "unexpected indent"), ("unexpected indent|unindent", "unindent"), ('if stray and stray[0] == "unexpected indent" and', "if 0 and"), ('stray[0] == "unexpected indent" and', ""), ("keyword.iskeyword(odd[1]) or", ""), ("idle = odd or", "idle ="), (" and not none[3]", ""), ("len(by[1]) % 2 and", ""), ("odd and n < 4 or", ""), ("self.held and self.whole(-1)", "self.held"), ("self.text + base)): odd = None", "self.text + base)): pass"), ("\\.+( [^(=]*)?", "\\.+(\\d{9})?"), ("[^(=]*", ".*"), ("self.held = self.whole(1)", "pass"), ("self.held = self.whole(-1)", "pass"), ('        if what == "end" or program.over == "made up":\n          program.add("", last=True)', '        if what == "end": program.add("", last=True)\n        if what == "end" or program.over == "made up":'), ("str(self.broken(base + line))", "\"unindent\""), ("self.whole(1)\n          return", "self.whole(1)"), ('(r"(?m)^\\s*[^\\s#]", self.held)', '("", "")'), ('re.sub(r"([^\\w\\n])\\1+", r"\\1", self.text[-7000:])', "self.text[-7000:]"), ("__doc__|", ""), ("n < 200 and", "0 and"), ("// 40 > was", "% 40 == 0"), ("or idle and not self.quotes()", "or idle"), (" or self.again(line)", ""), ("< 5 and", "< 99 and"), ("\\w(?<!print)\\(|^", "^"), ("|^[^#'\\\"]*[-+*/%&|^@]", ""), (" and not self.broken(self.held)\n", "\n"), ("found, fence = MADE_UP.match(line)", "found, fence = None"), (' and self.text[-1:] in "\\n"', ""),
      ("return re.search(\"line string|triple\", str(no))", "return False"), ("if last and self.words and", "if False and"), ("return self.line(line[at:])", "return"), ("(self.begun or found)", "self.begun"), ("(:|", "("), ('line[:1] == "[" or ', ""), ("`|\\b", "\\b"), ("|^(?!CODE)", "|X(?!CODE)"), ("(?=# |", "(?="), ("% 2 == 0", ">= 0"), ("if self.begun or found", "if self.begun"), ("self.begun and not found[1]", "self.text and not found[1]"), (" or takes(line)", ""), (" and takes(line[m.end():])", "")],
    "python": [('"\\n" * bool(at) + code', '"\\n" * bool(at) + code[15:]'), ("if shows or", "if")],
    "images": [("while total > MOST:", "while False:"), ('.get(data[:4], "png"), data', '.get("", "png"), data')],
    "aloud": [('getattr(fault, "body", "")', '""'), ("heard == last", "True"), ("(way, re.sub", "(0, re.sub"), (r"\S*\d\S*", "9{9}"), ("REFUSED, body", '"9{9}", body')],
    "used": [*[("> 86400 and os.utime(at", "> 9e99 and os.utime(at")] * (sys.platform == "darwin"),  # Linux itself notes the first read of a day
      ("max(one.stat().st_atime, one.stat().st_mtime)", "touched(one.path)"), ("> 30 * 86400", "> 9e99")],
    "together": [("if self.first or", "if True or"), ("*[self.heads[one] for one in self.marked]", ""),
      ("*self.ended, ", ""), ('("first-machine", "first-folder", "first-first", "first-here") if', '("first-folder",) if'), ("key=touched", "key=len"), ("itertools.takewhile(", "filter("), (' * history[0][0].startswith("program ")', " * 0"), ("not asked or ", ""), (" and name not in words", "")],
    "apart": [('  late = "no list', '  late = why = "no list'), (' and "who" not in known and', " and 0 and"), (' and "who" not in known and', " and"), (' and account.given not in settings["accounts"]: why', ": why")],
    "local": [("all_ if found else", "all_ or")],
    "models.desk": [("side_by_side(asks, own, 13)", "[asks(one) for one in own]")],
    "models": [('effort or own.get("effort")', "effort"), ("for name, effort in their_models() if", "for name, effort in () if"), ('"/%s" % effort * (effort in (told[name]["efforts"] or ()))', '""'), ('says("first") or', ""), ("able[0] if len(able) == 1 else ", ""),
      ("for name in sorted(told, key=lambda name: services.index(named(name)[0]) if named(name)[0] in services else len(services))}", "for name in told}"),
      ("if named(full)[0] != service: continue", "pass")],
  },
  "chatgpt.py": {
    "unread.codex": [("except (FileNotFoundError, NotADirectoryError):", "except OSError:")],
    "from_afar": [("contextlib.suppress(OSError, ValueError):  # until", "contextlib.suppress(urllib.error.HTTPError):  # until")],
    "renews": [('if "login" in account.given and "file" not in account.given["login"]', "if False"), (' and one["access"] != refused', ""), ("with locked(os.path.splitext(path)[0]):", "if True:")],
    "models": [("kept = dict(re.findall(", "kept = dict(() and re.findall("), ('one.get("default_reasoning_level")', "None"), ('one.get("input_modalities") or ["image"]', '["image"]'), ("return min((name", "return max((name")],
    "own_name": [(' and not one.get("off")]', "]"), ('"session_id": session', ""), ("said[-1] != HIM", "False"), ("  if others: raise", "  if False: raise"),
      ('.lower() != "yes"', '.lower() == "?"'), ('[said["iss"], said["nonce"]] != ["https://auth.openai.com", nonce] or ', ""),
      ('if PLAN not in new["scope"].split()', "if False"), ("dict(host, client=None)", "host"), ("dict(host, client=client)", "host")],
    "by_responses": [('"marks" not in t.without', "False"), ('elif kind.startswith("response.output_item.")', "elif 0"), ('"input": said, "store": False', '"input": said, "tools": [1], "store": False')],
  },
  "anthropic.py": {
    "cache": [('{"thinking", "signature"}', '{"thinking"}')],
    "by_messages": [("in t.marks()", "in t.marks()[:-1]"), ('t.effort and "thought" not in t.without', "t.effort")],
  },
  "afar.py": {
    "afar.desk": [('one["used"]["by"] += " on " + at', "pass"), ("if spoke: return", "if 0: return"), ("    time.sleep(min(60, 2 ** tries))", "    return"), ("    time.sleep(min(60, 2 ** tries))", "    if spare(): return\n    time.sleep(min(60, 2 ** tries))"), (' and name not in load(stands("near"))', ""), ('one.pop("none", 0) and', 'one.get("waits") and'), ("and spare():", "and 0:")],
  },
  "openai.py": {
    "keyed_port": [('["%s: %s" % one for one in heads(port).items()] + ', ""), ("  try: got(\"http:", "  gone()\n  try: got(\"http:"), ('found[port] = {"": {"url": url, "reads": None}}', "pass"), ("return found and unlocked(found, at)", "return {}")],
    "models": [(' if thinks.get("mandatory") or thinks.get("default_enabled") else None', ""), ('one if account.of == "openrouter" else more', "one"), ("if float(own.get(word, -1)) >= 0", "if word in own")],
    "same_name": [("*makers, ", "")],
    "key_of_another": [("name == service and ", ""), ("(401, 403): raise", "(): raise")],
    "login": [(r"[^$\s]+", ".*"), ('"code", 0) not in (404, 405)', '"code", 0)'), ('if service == "local" and not given.get("url")', "if False")],
    "hangs.desk": [("if not router: yield", "if router: yield")],
    "local": [('+ ["local"]', "+ []"), ('Fault("busy", ', 'Fault("person", '), ('"messages": said, "stream": True}', '"messages": said, "stream": True, "tools": [1]}'), ("status == 404", "False")],
    "together": [("in t.marks()]", "in t.marks()[:-1]]")],
    "aloud": [(" or t.aloud", ""), ("if kept.get(own)}", "if kept.get(own) and own != 'aloud'}"), ('raise broken(event)', 'raise refusal(500, json.dumps(event))')],
    "by_responses": [('parts.get("cache_write_tokens")', "0"), ('"responses" not in t.without', "False"), ('("summary", "summar"), ', "")],
  },
  "look.py": {
    "first": [('"full": {}, ', ""), ('(settings.get("order") != "list")', "0")],
    "renews": [('if free and mine.of == "codex"', "if False")],
  },
}.items() for law, those in laws.items() for old, new in those]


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
  path = next(filter(os.path.exists, (kit + "/" + file, folder + "/" + file)))
  with open(path) as source: text = source.read()
  with open(path, "w") as out: out.write(broken := text.replace(old, new))
  try:
    compile(broken, file, "exec")  # every law sees what does not even begin, so it proves none
    return "that place is gone: " + old if text.count(old) != 1 else None if "--once" in sys.argv or any((judged(one, kit, folder) or "")[:9] == "Assertion" for one in PLAYS if (one + ".").startswith(name + ".")) else "no law saw it: " + old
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
  asked = tuple({*asked} - {"--once", "--all"})
  names = [one for one in PLAYS if not asked or one.startswith(asked)]
  faults = [one for one in FAULTS if not asked or "--plant" in asked and (not names or one[0].startswith(asked))]
  with concurrent.futures.ThreadPoolExecutor(40) as pool: whys = pool.map(judged, names), pool.map(planted, *zip(*faults))  # both at once, since they wait and hardly compute
  got = [*zip(names + ["fault " + one[0] for one in faults], itertools.chain(*whys))]
  for name, why in got: print("RED %s: %s" % (name, why) if why else "green " + name)
  sys.exit(any(why for _, why in got) or not got and "no play begins so")


if __name__ == "__main__":
  if sys.argv[1:2] == ["home"]: lays("quill", sys.argv[2:])
  else: main(*sys.argv[1:])
