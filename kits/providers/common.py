"""What every maker shares: files, faults and their classes, secrets, the network, an account with its limits, and a sign-in on a page."""
import base64, contextlib, fcntl, hashlib, json, os, queue, re, shlex, shutil, socket, subprocess, sys, threading, time, urllib.error, urllib.parse

HOME = os.path.join(os.environ.get("FURB_HOME") or os.path.expanduser("~/.furb/home"), "providers")
LONG = "more than one reply holds, so go on in parts"
# What the words of a maker mean. The first that fits counts, and a status counts before the last two.
CLASSES = (
  ("shut", "account is on hold|organization has been disabled|disabled Claude subscription access"),
  ("person", "/login|not logged in|(invalid|incorrect|pass a valid) api key|oauth (access )?token|authentication_error|invalid bearer|insufficient_quota|issue with the selected model"),
  ("limit", "(?<!not your )(usage|spend)[ _]limit|credit balance|out of (extra )?usage|limit.*resets"),
  ("too long", "(prompt|input) is too long|context.(length|limit|window)|request too large|too many (input )?tokens"),
  ("refused", "invalid_prompt|cyber_policy|content.(filter|policy|exists.risk)|flagged|sensitive.content|inappropriate|safety.system"),
  ("no network", "connect|network|socket|fetch failed|ENOTFOUND|ECONN"),
  ("busy", "timed? ?out|overload|server.error|unavailable|rate.?limit|capacity"))
CLOCK = lambda at: time.strftime("%H:%M" if at < time.time() + 43200 else "%a %H:%M", time.localtime(at))
PLAIN = {"limit": "at its limit", "busy": "not answering", 401: "not signed in, or its key is wrong"}  # its own words stand at the account
STATUS = {**dict.fromkeys((401, 402, 403, 404), "person"), 413: "too long", **dict.fromkeys((408, 409, 425, 429, 500, 502, 503, 504, 520, 522, 524, 529), "busy")}


class Fault(Exception):
  """Why a try gave no whole reply: its class, words for a person, when it is over, for which model alone, and what the service said."""
  body = ""  # of a refusal inside a stream, which has no status of its own
  def __init__(self, kind, why, until=0, only="all", said=""):
    super().__init__(why)
    self.kind, self.until, self.only, self.said = kind, until, only, said


def say(**line): print(json.dumps(line), flush=True)


def load(path):
  """What was kept, or nothing when it is gone or torn."""
  try:
    with open(path) as file: kept = json.load(file)
    return kept if isinstance(kept, dict) else {}
  except (OSError, ValueError): return {}


def room(path):
  """Makes the folder of a file, never a deleted home anew."""
  if os.path.isdir(at := os.path.dirname(path)) or at == os.path.dirname(HOME): return
  room(at)
  with contextlib.suppress(FileExistsError): os.mkdir(at, 0o700)


def private(path):
  """A new file for this person alone."""
  room(path)
  return open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w")


def save(path, value, mode=0o600):
  """Write a file whole or not at all."""
  part = "%s.%d.%d" % (path, os.getpid(), threading.get_ident())  # two accounts are asked at once in one program
  with private(part) as file: file.write(value if isinstance(value, str) else json.dumps(value))
  os.chmod(part, mode)
  os.replace(part, path)


def points(link, to):
  os.symlink(to, part := "%s.%d" % (link, os.getpid()))
  os.replace(part, link)


def links():
  """What `furb carries` runs finds this kit by a link, which follows each update."""
  link, here = os.path.join(HOME, "kit"), os.path.dirname(os.path.abspath(__file__))
  if not os.path.islink(link) or os.readlink(link) != here: points(link, here)


def publishes(way, words, env=""):
  """Puts a program of this kit where `furb carries` finds it as a port of this home."""
  links()
  save(way, "#!/bin/sh\n%sFURB_HOME=%s exec python3 -BS %s %s\n" % (env, shlex.quote(os.path.dirname(HOME)), shlex.quote(os.path.join(HOME, "kit", "start.py")), words), 0o700)


def stands(*place):
  """The path of what is kept under these names."""
  return os.path.join(HOME, *(re.sub(r"\W+", "_", one) for one in place)) + ".json"


def far(who, no):
  if isinstance(no, Fault): return no
  if isinstance(no, urllib.error.HTTPError): return refusal(no.code, no.read().decode(errors="replace"), no.headers)
  return Fault("no network", "%s doesn't answer" % who, said=str(getattr(no, "reason", None) or no))


def touched(path):
  try: return os.path.getmtime(path)
  except OSError: return 0


def tidy(*calls):
  """Do what stands beside a reply. That was paid, so nothing that fails here may lose it."""
  for call in calls:
    try: call()
    except Exception as no: print("note: %s: %s" % (type(no).__name__, no), file=sys.stderr)


def side_by_side(do, each, seconds):
  work = [threading.Thread(target=do, args=(one,), daemon=True) for one in each]
  for one in work: one.start()
  until = time.time() + seconds
  for one in work: one.join(max(0, until - time.time()))


@contextlib.contextmanager
def locked(path):
  room(path)
  with open(path + ".lock", "a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    yield


def classed(said, status=None, until=0):
  found = next((kind for kind, words in CLASSES if re.search(words, said, re.I | re.S)), None)
  if until and status == 429: found = "limit"
  if found in (None, "no network", "busy"): found = STATUS.get(status) or found or ("refused" if said and (status or 0) < 500 else "busy")
  return Fault(found, ("credit" not in said and PLAIN.get(status if status in PLAIN else found) or said or "no word of why") + " until %s" % CLOCK(until) * (found == "limit" and until > 0), until, said=said)


def refusal(status, body, headers={}):
  """What an answer that is no reply means, in the words of the maker and the host behind it, and never the JSON or the page around them."""
  try:
    error = error[0] if isinstance(error := json.loads(body), list) else error
    error = error.get("error") or error.get("detail") or error
  except (ValueError, AttributeError, IndexError): error = "" if body.lstrip()[:1] == "<" else body.strip()[:500]
  error = error if isinstance(error, dict) else {"message": str(error)}
  behind, after, reset = error.get("metadata") or {}, headers.get("Retry-After") or "", headers.get("X-RateLimit-Reset") or ""
  until = error.get("resets_at") or (int(reset) / 1000 if reset.isdigit() else 0)
  wait = error.get("resets_in_seconds") or (int(after) if after.isdigit() else 0)
  why = "%s%s (%s)" % (error.get("message") or "no reason", ": %s says %s" % (behind.get("provider_name"), str(behind["raw"])[:300]) if behind.get("raw") else "", error.get("code") or error.get("type") or status)
  return classed(why, status, 0 if behind.get("raw") else until or wait and time.time() + wait)  # a full host is no limit of the account


def broken(event):
  """An error that comes once the answer has begun. Its maker may take it for one of the request, as `refuses` does."""
  no = refusal(500, json.dumps(event))
  no.body = json.dumps(event)
  return no


@contextlib.contextmanager
def opened(url, body, heads, timeout):
  """An answer, whose every break is an OSError. What this machine is asked goes through no proxy and follows no way out of it. furb://box:11434 is that port of another machine of his."""
  from http.client import HTTPConnection, HTTPException
  from urllib import request  # here, since both hold 2.4 MB, and a maker can ask by a program of its own
  ways, lent = [], url.startswith("furb:")

  class Carried(HTTPConnection):
    def connect(self):
      self.sock, its = socket.socketpair()
      self.sock.settimeout(self.timeout)
      with its: ways.append(subprocess.Popen([os.environ.get("FURB", "furb"), "carries", self.host, "port %d" % self.port], stdin=its, stdout=its, stderr=subprocess.PIPE))  # it ends with the socket
  near = lent or urllib.parse.urlsplit(url).hostname in ("127.0.0.1", "localhost", "::1")
  own = [request.ProxyHandler({}), type("Stays", (request.HTTPRedirectHandler,), {"redirect_request": lambda *_: None})] * near
  if lent: own.append(type("Lent", (request.AbstractHTTPHandler,), {"furb_request": request.AbstractHTTPHandler.do_request_, "furb_open": lambda self, one: self.do_open(Carried, one), "furb_response": request.HTTPErrorProcessor.http_response}))
  asked = request.Request(url, body if isinstance(body, bytes) else body and json.dumps(body).encode(), {"Content-Type": "application/json", "User-Agent": "furb", **heads})
  try:
    with request.build_opener(*own).open(asked, timeout=timeout) as answer: yield answer
  except (HTTPException, OSError) as no:
    if isinstance(no, urllib.error.HTTPError) or not ways and isinstance(no, OSError): raise
    said = ""
    with contextlib.suppress(IndexError, subprocess.TimeoutExpired): said = ways[0].communicate(timeout=1)[1].decode(errors="replace").strip()  # why the link ended
    raise OSError(said or repr(no))


def got(url, body=None, heads={}, timeout=20):
  with opened(url, body, heads, timeout) as answer: return json.load(answer)


def secret(place):
  """What a setting names, as kit.toml says. A failure tells the place alone."""
  kind, name = next(iter(place.items()))
  how = {"file": ["cat", os.path.expanduser(name)], "keychain": ["security", "find-generic-password", "-w", "-s", name], "run": ["/bin/sh", "-c", name]}.get(kind)
  try: found = subprocess.run(how, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60).stdout.decode() if how else os.environ.get(name, "")
  except FileNotFoundError: raise Fault("person", "no keychain of macOS is here for `%s`. Name the key by { file = .. }, { env = .. } or { run = .. }" % name)
  except subprocess.TimeoutExpired: raise Fault("person", "%s `%s` gives no answer: it may ask on the screen" % (kind, name))
  if not found.strip(): raise Fault("person", "%s `%s` gives no key" % (kind, name))
  return found.strip()


def listed(service):
  """The models of a service by name: `reads`, `efforts`, `effort`, `takes` and `price` of kits/PROVIDER.md, and `model`, its exact name."""
  return load(stands("lists", service))


def lists(service, models): tidy(lambda: save(stands("lists", service), models))


@contextlib.contextmanager
def changes(path, held):
  """What is kept there, changed under its lock. `held` has what a full disk does not take, so no reply is lost, and none asks in a loop."""
  with contextlib.ExitStack() as lock:
    tidy(lambda: lock.enter_context(locked(path)))
    was = json.dumps(known := dict(load(path), **held))
    yield known
    if json.dumps(known) != was:
      held.update(known)
      tidy(lambda: save(path, known) or held.clear())


class Account:
  """One account, and what each reply of this person learned of it, in a file that all of them read."""
  def __init__(self, of, given, billed=False):
    self.of, self.given, self.name, self.billed = of, given, given["name"], billed
    self.path, self.held = stands("accounts", "%s %s" % (of, self.name))[:-5], {}
    self.out = 0, 0, ""  # how often this reply found nobody signed in, when, and why. No other one hears of it

  def known(self): return dict(load(self.path + ".json"), **self.held)
  def changes(self): return changes(self.path + ".json", self.held)
  def learns(self, **more):
    if "limits" in more: more.setdefault("told", time.time())  # so an old number can say so
    with self.changes() as known: known.update(more)
  def stale(self, seconds): return time.time() - self.known().get("looked", 0) > seconds
  def belongs(self, its):
    """Learns whose sign-in this is, by a digest. With another one in its place nothing holds that was learned of the one before."""
    mark = hashlib.sha256(its.encode()).hexdigest()
    if self.known().get("mark", mark) != mark: self.learns(signed=time.time(), looked=0, told=0, limits={}, full={}, shut=0, why="", no="", whose="")
    self.learns(mark=mark)
  def why(self): return self.out[2] or self.known().get("why") or "not signed in"

  def ends(self, name):
    """When its limit for this model ends, or 0."""
    return max((full := self.known().get("full") or {}).get("all", 0), full.get(name, 0))

  def ready(self, name, pause):
    """Whether it can be asked now. At its limit it is tried again after `pause`, which costs nothing."""
    known, now, (times, at, _) = self.known(), time.time(), self.out
    if times and at > known.get("signed", 0) and now < at + min(600, 2 ** times) or known.get("shut", 0) > now: return False
    return self.ends(name) <= now or now - known.get("tried", 0) >= pause

  def takes(self, name, pause):
    """The same, and of all replies that wait for its limit this one alone tries."""
    if self.ends(name) <= time.time(): return self.ready(name, pause)
    with self.changes() as known:
      mine = self.ready(name, pause)
      if mine: known["tried"] = time.time()
      return mine

  def answers(self, began, name):
    """It answers, so its limit is over for all, but one of another model alone. An answer that began before says nothing of it."""
    known, down = self.known(), stands("down", self.of)
    if (known.get("full") or known.get("why") or known.get("no")) and known.get("parked", 0) < began:
      full = {one: end for one, end in (known.get("full") or {}).items() if one not in ("all", name) and end > time.time()}
      self.learns(full=full, why=full and known.get("why") or "", no="", lacks={})
    "who" in known or self.learns(who="")  # a reply alone proves that somebody signed in: some give their list to anybody
    if touched(down): tidy(lambda: os.remove(down))

  def fails(self, no, name):
    """Learn from a fault that another account may not meet, and say whether that is new."""
    now = time.time()
    with self.changes() as known:
      new = str(no) not in (known.get("no"), known.get("why"))
      if no.kind == "person":
        self.out = self.out[0] + 1, now, str(no)
        known.update(no=str(no), lacks=dict(known.get("lacks") or {}, **{name: now}))  # for the window alone, it stops no reply
      elif no.kind == "shut": known.update(why=str(no), shut=now + 86400)  # each ask only adds to that
      else: known.update(why=str(no), parked=now, tried=now, full=dict(known.get("full") or {}, **{name if no.only != "all" else "all": max(no.until or now + 300, now + 5)}))
    return new

  def lacks(self, name):
    """Whether a reply of the last half hour found nobody signed in there. It stops none, but others come first."""
    known = self.known()
    return (known.get("lacks") or {}).get(name, 0) > max(known.get("signed", 0), time.time() - 1800)

  def free(self): return [end for end in self.known().get("free") or () if end > time.time()]

  def lost(self):
    """When what is left ends: its week ends, or a free reset once used up. A limit of hours comes first, a key, which is billed, last."""
    limits = self.known().get("limits")
    weekly = limits and not self.free() and not any(name.endswith(" h") for name in limits)
    return self.billed, bool(weekly), min([self.known().get("resets") or 0, *self.free()])


def stream(t, url, body, heads, told=lambda headers: None):
  """The data of an answer that comes in events. Who stops listening ends it with this process."""
  with opened(url, body, heads, t.settings["stall"] + 60) as answer:
    told(answer.headers)
    for line in answer:
      if line.startswith(b"data:"): yield line[5:].strip()


def parted(read):
  """What a model reads, as what its program gave, and what somebody said, since these models take a result as data."""
  data = [row for row in read if re.fullmatch(r"(?:reply|run|bash|read|write|kit|look|furb)\d+|first\S*|turn|past|kit .*", row[0])]
  return data, [row for row in read if row not in data]


def serves(port, by):
  from socketserver import ThreadingTCPServer  # HTTPServer asks DNS for the name of this machine: 30 s on a Mac that has none
  return type("Door", (ThreadingTCPServer,), {"allow_reuse_address": True, "daemon_threads": True})(("127.0.0.1", port), by)


def answers(question):
  """What a person writes back, which no log keeps."""
  say(asks=question)
  return sys.stdin.readline().strip()


CALLED = {"vercel-ai-gateway": "vercel", "fireworks": "fireworks-ai", "openai-codex": "codex"}  # what Pi names otherwise


def their_models():
  """The model that a person set in Pi and the one that he took last in OpenCode, each as furb can name it, with its effort. A plan of OpenAI is `openai` there too, and goes before a key billed by use."""
  pi, last = load(os.path.expanduser("~/.pi/agent/settings.json")), load(os.path.expanduser("~/.local/state/opencode/model.json")).get("recent")
  last = last[0] if isinstance(last, list) and last and isinstance(last[0], dict) else {}
  for of, name, effort in (pi.get("defaultProvider"), pi.get("defaultModel"), pi.get("defaultThinkingLevel")), (last.get("providerID"), last.get("modelID"), None):
    for service in ["codex", "chatgpt"] * (of == "openai") + [CALLED.get(of, of)]: yield "%s/%s" % (service, name), effort


def theirs():
  """The keys that OpenCode and Pi keep on this machine, by service: whose, and the key as `keyed` takes it. What its program renews is left out, since two that renew one sign-in throw each other out."""
  found = {}
  for whose, path in ("OpenCode", "~/.local/share/opencode/auth.json"), ("OpenCode", "~/.local/share/opencode/opencode.db"), ("Pi", "~/.pi/agent/auth.json"):
    rows = load(path := os.path.expanduser(path))
    if path[-3:] == ".db" and os.path.exists(path):
      import sqlite3
      with contextlib.suppress(sqlite3.Error, ValueError), contextlib.closing(sqlite3.connect("file:%s?mode=ro" % urllib.parse.quote(path), uri=True, timeout=1)) as held:
        rows = {of: json.loads(one) for of, one in held.execute("SELECT integration_id, value FROM credential WHERE integration_id IS NOT NULL ORDER BY active, time_created")}
    for of, one in rows.items():
      if not isinstance(one, dict): continue
      key = one.get("key") if one.get("type") in ("api", "api_key", "key") else not one.get("refresh") and one.get("access")  # the one that OpenRouter gave Pi by its page ends never
      if isinstance(key, str) and key[:1] not in ("", "$"): found[CALLED.get(of, of)] = whose, re.sub("^!", "$", key)
  return found


def keyed(given, page, key="", told=""):
  """An account with a key that a person makes on a page. What he writes stands in a file of its own. told: what he has to know first."""
  if not key:
    if page: say(open="https://" + page, says=told + "Make a key on this page")
    key = answers("The key, its file, or $ and a command that prints it")
  if not key: raise Fault("person", "no key was given")
  if key[0] == "$": return dict(given, key={"run": key[1:].strip()})
  if not re.match(r"[~/.]", key):
    save(path := os.path.join(HOME, "keys", re.sub(r"\W+", "-", given["of"] + "-" + given["name"]) + ".key"), key)
    key = path
  return dict(given, key={"file": key})


def proved(proof): return base64.urlsafe_b64encode(hashlib.sha256(proof.encode()).digest()).rstrip(b"=").decode()


def reach(server):
  """By Tailscale his other devices open a server of this machine: the address, once it answers there, or nothing. `server.him` alone may come that way, and its end is that of this program."""
  tool, port = shutil.which("tailscale") or "/Applications/Tailscale.app/Contents/MacOS/Tailscale", server.server_address[1]
  with contextlib.suppress(OSError, ValueError, LookupError, TypeError, subprocess.SubprocessError):
    one = json.loads(subprocess.run([tool, "status", "--json"], stdin=subprocess.DEVNULL, capture_output=True, timeout=5).stdout)
    way, server.him, end = "https://%s:%d" % (one["CertDomains"][0], port), one["User"][str(one["Self"]["UserID"])]["LoginName"], time.time() + 20 * (one["BackendState"] == "Running")
    server.shown = subprocess.Popen(["/bin/sh", "-c", '{ "$@"; kill 0; } & read _; kill 0', "-", tool, "serve", "--https=%d" % port, "http://127.0.0.1:%d" % port], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)  # a shell around it can be the tool, and its own end leaves that
    while time.time() < end and server.shown.poll() is None:  # a first certificate takes seconds
      with contextlib.suppress(OSError), opened(way + "/ready", None, {}, 15): return way
      time.sleep(0.2)


def by_page(page, port=0, host="localhost", far=False, other=iter(()), told=""):
  """What a page gives once a person allows it there, with its `code`, and the proof that it was asked here. far: that page leads to any address, and shows its code where it has none. other: what he does on another device, and then what comes of it. An empty line ends it."""
  import http.server, secrets
  proof, state, found = secrets.token_urlsafe(48), secrets.token_urlsafe(16), queue.Queue()
  ways = queue.Queue()  # how he gets to the page, or nothing when he gave it up before
  ours = lambda said: "state=" not in said or state in said

  class Back(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_): pass
    def do_GET(self):
      if "X-Forwarded-For" in self.headers and self.headers["Tailscale-User-Login"] != self.server.him: return self.send_error(403, "This page is for another person")
      self.send_response(200 if self.path[1:] else 302)
      self.send_header(*("Content-Type", "text/html") if self.path[1:] else ("Location", full))
      self.end_headers()
      if self.path[1:]: self.wfile.write(b"<meta name=viewport content=width=device-width>" + (b"Go back to furb. You can close this page." if ours(self.path) else b"furb waits for a newer page."))
      if "?" in self.path: found.put(self.path)
  try: server = serves(port, Back)
  except OSError: raise Fault("person", "another sign-in runs on port %d" % port)
  threading.Thread(target=server.serve_forever, daemon=True).start()
  threading.Thread(target=lambda: ([found.put(line.strip()) for line in sys.stdin] or ways.put(""), found.put("")), daemon=True).start()
  threading.Thread(target=lambda: ways.put([reach(server) if far else next(other, "")]) or [found.put(one) for one in other], daemon=True).start()
  way, asks = ways.get(), {"code_challenge": proved(proof), "code_challenge_method": "S256"}
  if not way: raise Fault("person", "the sign-in was given up")
  short = far and way[0]
  back = (short or "http://%s:%d" % (host, server.server_address[1])) + "/auth/callback"
  full, says = page(dict(asks, response_type="code", state=state, redirect_uri=back)), told + "Allow furb on this page"
  if far: hint = ("If your device can't open it, open" if short else "On another device, open") + " %s and enter its code here" % page(asks)
  else: hint = way[0] + "\n\n" * bool(way[0]) + "If your browser ends on a page that it can't open, paste the whole address of that page"
  say(open=short or full, says=says, asks=hint)
  with contextlib.suppress(queue.Empty):
    for said in iter(lambda: found.get(timeout=900), ""):
      if isinstance(said, dict): return {}, said
      words = {"code": said} if re.fullmatch(r"[\w-]{36}", said) else dict(urllib.parse.parse_qsl(said.partition("?")[2] * ours(said)))
      if "code" in words: return words, dict(grant_type="authorization_code", code=words["code"], code_verifier=proof, redirect_uri=back)
      if "error" in words: raise Fault("refused", "furb was not allowed there" if words["error"] == "access_denied" else "the page gave no sign-in: %s" % (words.get("error_description") or words["error"]))
      if said[0] != "/": say(says=says, asks="That holds no code for furb. Digits from a mail go into the page itself. " + hint)
    raise Fault("person", "the sign-in was given up")
  raise Fault("person", "nobody signed in within 15 minutes")
