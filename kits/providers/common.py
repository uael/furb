"""What every maker shares: files, faults and their classes, secrets, the network, an account with its limits, and a sign-in on a page."""
import base64, contextlib, fcntl, hashlib, http.client, http.server, json, os, queue, re, secrets, socketserver, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request

HOME = os.path.join(os.environ.get("FURB_HOME") or os.path.expanduser("~/.furb"), "providers")
LOST = OSError, http.client.HTTPException  # what a network that comes and goes raises
LONG = "it was longer than the model may write"
# What the words of a maker mean. The first that fits counts, and a status counts before the last two.
CLASSES = (
  ("shut", "account is on hold|organization has been disabled|disabled Claude subscription access"),
  ("person", "/login|not logged in|(invalid|incorrect|pass a valid) api key|oauth (access )?token|authentication_error|invalid bearer|insufficient_quota|issue with the selected model"),
  ("limit", "(?<!not your )(usage|spend)[ _]limit|credit balance|out of (extra )?usage|limit.*resets"),
  ("too long", "(prompt|input) is too long|context.(length|limit|window)|request too large|too many (input )?tokens"),
  ("refused", "invalid_prompt|cyber_policy|content_filter"),
  ("no network", "connect|network|socket|fetch failed|ENOTFOUND|ECONN"),
  ("busy", "timed? ?out|overload|server.error|unavailable|rate.?limit|capacity"))
STATUS = {**dict.fromkeys((401, 402, 403, 404), "person"), 413: "too long", **dict.fromkeys((408, 409, 425, 429, 500, 502, 503, 504, 520, 522, 524, 529), "busy")}


class Fault(Exception):
  """Why a try gave no whole reply: its class, words for a person, when it is over, and for which model alone."""
  def __init__(self, kind, why, until=0, only="all"):
    super().__init__(why)
    self.kind, self.until, self.only = kind, until, only


def say(**line): print(json.dumps(line), flush=True)


def load(path):
  """What was kept, or nothing when it is gone or torn."""
  try:
    with open(path) as file: kept = json.load(file)
    return kept if isinstance(kept, dict) else {}
  except (OSError, ValueError): return {}


def private(path):
  """A new file for this person alone."""
  os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
  return open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w")


def save(path, value):
  """Write a file whole or not at all."""
  part = "%s.%d" % (path, os.getpid())
  with private(part) as file: file.write(value if isinstance(value, str) else json.dumps(value))
  os.replace(part, path)


def stands(*place):
  """The path of what is kept under these names."""
  return os.path.join(HOME, *(re.sub(r"\W+", "_", one) for one in place)) + ".json"


def far(who, no):
  if isinstance(no, urllib.error.HTTPError): return refusal(no.code, no.read().decode(errors="replace"), no.headers)
  return Fault("no network", "%s cannot be reached (%s)" % (who, getattr(no, "reason", None) or no))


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
  os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
  with open(path + ".lock", "a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    yield


def classed(said, status=None, until=0):
  found = next((kind for kind, words in CLASSES if re.search(words, said, re.I | re.S)), None)
  if until and status == 429: found = "limit"
  if found in (None, "no network", "busy"): found = STATUS.get(status) or found or ("busy" if not said or (status or 0) >= 500 else "refused")
  return Fault(found, said or "no word of why", until)


def refusal(status, body, headers={}):
  """What an answer that is no reply means, in the words of the maker and the host behind it, and never the JSON or the page around them."""
  try:
    error = json.loads(body)
    error = error[0] if isinstance(error, list) else error
    error = error.get("error") or error.get("detail") or error
  except (ValueError, AttributeError, IndexError): error = "" if body.lstrip()[:1] == "<" else body.strip()[:500]
  error = error if isinstance(error, dict) else {"message": str(error)}
  behind, after, reset = error.get("metadata") or {}, headers.get("Retry-After") or "", headers.get("X-RateLimit-Reset") or ""
  until = error.get("resets_at") or (int(reset) / 1000 if reset.isdigit() else 0)
  wait = error.get("resets_in_seconds") or (int(after) if after.isdigit() else 0)
  why = "%s%s (%s)" % (error.get("message") or "no reason", ": %s says %s" % (behind.get("provider_name"), str(behind["raw"])[:300]) if behind.get("raw") else "", error.get("code") or error.get("type") or status)
  return classed(why, status, 0 if behind.get("raw") else until or wait and time.time() + wait)  # a full host is no limit of the account


class Stays(urllib.request.HTTPRedirectHandler):
  def redirect_request(self, *_): return None

DIRECT = urllib.request.build_opener(urllib.request.ProxyHandler({}), Stays)


def opened(url, body, heads, timeout):
  """An answer. What this machine is asked goes through no proxy and follows no way out of it."""
  near = urllib.parse.urlsplit(url).hostname in ("127.0.0.1", "localhost", "::1")
  return (DIRECT.open if near else urllib.request.urlopen)(urllib.request.Request(url, body and json.dumps(body).encode(), {"Content-Type": "application/json", "User-Agent": "furb", **heads}), timeout=timeout)


def got(url, body=None, heads={}, timeout=20):
  """The JSON of an answer."""
  with opened(url, body, heads, timeout) as answer: return json.load(answer)


def secret(place):
  """What a setting names, as kit.toml says. A failure tells the place alone."""
  kind, name = next(iter(place.items()))
  how = {"file": ["cat", os.path.expanduser(name)], "keychain": ["security", "find-generic-password", "-w", "-s", name], "run": ["sh", "-c", name]}.get(kind)
  try: found = subprocess.run(how, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60).stdout.decode() if how else os.environ.get(name, "")
  except subprocess.TimeoutExpired: raise Fault("person", "%s `%s` gives no answer: it may ask on the screen" % (kind, name))
  if not found.strip(): raise Fault("person", "%s `%s` gives no key" % (kind, name))
  return found.strip()


def listed(service):
  """What is known of the models of a service by name: `reads`, `efforts`, `model`, its exact name, and `price`, dollars for a million tokens that are new, written by it, read from its cache and written there."""
  return load(stands("lists", service))


def lists(service, models): tidy(lambda: save(stands("lists", service), models))


@contextlib.contextmanager
def changes(path, held):
  """What is kept there, changed under its lock. `held` has what a full disk does not take, so no reply is lost, and none asks in a loop."""
  with contextlib.ExitStack() as lock:
    tidy(lambda: lock.enter_context(locked(path)))
    known = dict(load(path), **held)
    was = json.dumps(known)
    yield known
    if json.dumps(known) != was:
      held.update(known)
      tidy(lambda: save(path, known) or held.clear())


class Account:
  """One account, and what each reply of this person learned of it, in a file that all of them read."""
  def __init__(self, of, given):
    self.of, self.given, self.name = of, given, given["name"]
    self.path, self.held = stands("accounts", "%s %s" % (of, self.name))[:-5], {}
    self.out = 0, 0, ""  # how often this reply found nobody signed in, when, and why. No other one hears of it

  def known(self): return dict(load(self.path + ".json"), **self.held)
  def changes(self): return changes(self.path + ".json", self.held)
  def learns(self, **more):
    with self.changes() as known: known.update(more)
  def stale(self, seconds): return time.time() - self.known().get("looked", 0) > seconds

  def ends(self, name):
    """When its limit for this model ends, or 0."""
    full = self.known().get("full") or {}
    return max(full.get("all", 0), full.get(name, 0))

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
    """It answers, so its limit is over for all, but one of another model alone. An answer that began before the limit says nothing of it."""
    known, down = self.known(), stands("down", self.of)
    if (known.get("full") or known.get("why") or known.get("no")) and known.get("parked", 0) < began:
      full = {one: end for one, end in (known.get("full") or {}).items() if one not in ("all", name) and end > time.time()}
      self.learns(full=full, why=full and known.get("why") or "", no="", lacks={})
    if touched(down): tidy(lambda: os.remove(down))

  def fails(self, no, name):
    """Learn from a fault that another account may not meet, and say whether that is new."""
    now, was = time.time(), self.known()
    if no.kind == "person":
      self.out = self.out[0] + 1, now, str(no)
      with self.changes() as known: known.update(no=str(no), lacks=dict(known.get("lacks") or {}, **{name: now}))  # what the window says of it, and nothing that stops another reply
    else:
      with self.changes() as known:
        known["why"] = str(no)
        if no.kind == "shut": known["shut"] = now + 86400  # each ask only adds to that
        else: known.update(parked=now, tried=now, full=dict(known.get("full") or {}, **{name if no.only != "all" else "all": max(no.until or now + 300, now + 5)}))
    return str(no) not in (was.get("no"), was.get("why"))

  def lacks(self, name):
    """Whether a reply of the last half hour found nobody signed in there. It stops none, but others come first."""
    known = self.known()
    return (known.get("lacks") or {}).get(name, 0) > max(known.get("signed", 0), time.time() - 1800)

  def free(self): return [end for end in self.known().get("free") or () if end > time.time()]

  def lost(self):
    """When what it still holds is lost: its week ends, or a free reset once it is used up. One with a limit of hours comes first, and a key, which is billed, last."""
    limits = self.known().get("limits")
    weekly = limits and not self.free() and not any(name.endswith(" h") for name in limits)
    return "key" in self.given, bool(weekly), min([self.known().get("resets") or 0, *self.free()])


def stream(t, url, body, heads, told=lambda headers: None):
  """The data of an answer that comes in events. Who stops listening ends it with this process."""
  with opened(url, body, heads, t.settings["stall"] + 60) as answer:
    told(answer.headers)
    for line in answer:
      if line.startswith(b"data:"): yield line[5:].strip()


def parted(read):
  """What a model reads, as what its program gave, and what somebody said, since these models take a result as data."""
  data = [row for row in read if re.fullmatch(r"(?:reply|run|bash|read|write|kit|look|furb)\d+|first|turn|past|kit .*", row[0])]
  return data, [row for row in read if row not in data]


@contextlib.contextmanager
def seat(account):
  """One of the requests that an account takes at once from all sessions of this machine. A kill lets go of it."""
  most, told = int(account.given.get("at_once") or 0), False
  if most: os.makedirs(os.path.dirname(account.path), mode=0o700, exist_ok=True)
  while most:
    for n in range(most):
      file = open("%s.%d.seat" % (account.path, n), "a")
      try:
        fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        break
      except BlockingIOError: file.close()
    else:
      if not told: say(waits="%s takes %d at once, and others came first" % (account.name, most), until=None)
      told = True
      time.sleep(0.2)
      continue
    if told: say(waits="", until=None)
    with file: yield
    return
  yield


class Door(socketserver.ThreadingTCPServer): allow_reuse_address = daemon_threads = True  # HTTPServer asks DNS for the name of this machine: 30 s on a Mac that has none


def answers(question):
  """What a person writes back, which no log keeps."""
  say(asks=question)
  return sys.stdin.readline().strip()


def keyed(given, page, key=""):
  """An account with a key that a person makes on a page. What he writes stands in a file of its own."""
  if not key:
    if page: say(open="https://" + page, says="Make a key on this page")
    key = answers("The key, its file, or $ and a command that prints it")
  if not key: raise Fault("person", "no key was given")
  if key[0] == "$": return dict(given, key={"run": key[1:].strip()})
  if not re.match(r"[~/.]", key):
    path = os.path.join(HOME, "keys", re.sub(r"\W+", "-", given["of"] + "-" + given["name"]) + ".key")
    save(path, key)
    key = path
  return dict(given, key={"file": key})


def proved(proof): return base64.urlsafe_b64encode(hashlib.sha256(proof.encode()).digest()).rstrip(b"=").decode()


def by_page(page, port=0, host="localhost"):
  """What a page gives once a person allows it there, with its `code`, and the proof that it was asked here. It comes to a port of this machine, or he pastes the address that found nobody."""
  proof, state, found = secrets.token_urlsafe(48), secrets.token_urlsafe(16), queue.Queue()

  class Back(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_): pass
    def do_GET(self):
      self.send_response(200)
      self.end_headers()
      self.wfile.write(b"You can close this page and go back to furb.")
      found.put(self.path)
  try: server = Door(("127.0.0.1", port), Back)
  except OSError: raise Fault("person", "another sign-in runs on port %d" % port)
  back = "http://%s:%d/auth/callback" % (host, server.server_address[1])
  threading.Thread(target=server.serve_forever, daemon=True).start()
  threading.Thread(target=lambda: [found.put(line) for line in sys.stdin] + [found.put("")], daemon=True).start()
  say(open=page({"response_type": "code", "redirect_uri": back, "state": state, "code_challenge": proved(proof), "code_challenge_method": "S256"}), says="Allow furb on this page")
  say(asks="When the browser stands on another machine: the address of the page that it cannot open")
  until = time.time() + 900
  while time.time() < until:
    try: said = found.get(timeout=1).strip()
    except queue.Empty: continue
    if not said: raise Fault("person", "the sign-in was given up")
    words = dict(urllib.parse.parse_qsl(said.partition("?")[2]))
    if words.get("state", state) != state: continue
    if "code" in words: return words, {"grant_type": "authorization_code", "code": words["code"], "code_verifier": proof, "redirect_uri": back}
    if "error" in words: raise Fault("refused", "the page gave no sign-in: %s" % (words.get("error_description") or words["error"]))
    if said[0] != "/": say(asks="No code stands in that. A few digits from a mail belong into the page. Here goes the whole address of the page that the browser cannot open")
  raise Fault("person", "nobody signed in within 15 minutes")
