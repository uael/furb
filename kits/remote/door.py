"""The way in for his devices: a page on 127.0.0.1 alone, which `tailscale serve` shows to his own network. Each window there is a furb that stays when the line is lost: in a terminal, or for an app the lines of `furb page`.

An app says its code to /pair once and keeps the cookie. /out?as=page&at=0&s=SESSION gives the lines, X-Window its window. A cut line comes again by &w= and &at= of the first byte that it lacks. Where X-At names another one, `["lacks"]` brings all parts anew. What it says goes to /in?w=&page=&n=, once for each n. `{"opens": ..}` is an address, or a file that /file?w=&at= brings, and a line that is no JSON is for him.

It shares only files with look.py, in $FURB_HOME/remote: `on` says how it runs, `code` lets one device in, `devices/` has a file for each one, and `open` says what is so here."""
import contextlib, fcntl, hashlib, http.server, json, mimetypes, os, pathlib, re, secrets, select, signal, socket, socketserver, struct, subprocess, sys, tempfile, termios, threading, time, types, urllib.parse
import notices
from look import AGENT, KEPT, asks, computers, forgets, handed, holds, kept, lets, needs, place, points, puts, tailscale
from way import Door

ON, MOST, windows, links, lock = kept("on"), 1 << 18, {}, {}, threading.Lock()
PORT, HERE = ON.get("port"), pathlib.Path(__file__).parent
site = types.SimpleNamespace(name="-", owner="-", url="", why="", over=False)
sys.excepthook = lambda *why: (puts("open", {"why": f"The page for your devices fell: {why[1]}"}), sys.__excepthook__(*why))
held = os.pipe()  # its end closes it, and what reads there ends with all that it began: on a Mac tailscale is a shell around the program

class Window:
  """It knows the last of what furb wrote, so a line that comes again goes on at the same byte."""
  def __init__(self, device, size, page, session):
    self.device, self.page, self.id, self.news, self.hand = device, page, secrets.token_hex(8), threading.Condition(), threading.Lock()
    self.first = self.wrote = self.saw = self.title = b""
    self.took, self.files = {}, set()  # the last piece of each page, and what furb opened here
    self.at = self.turn = self.left = self.less = self.over = 0
    self.fd, inner = (end.detach() for end in socket.socketpair()) if page else os.openpty()
    self.size(size)
    self.child = subprocess.Popen([ON["furb"], *["page"][:page], *last(session)], cwd=pathlib.Path.home(), env={**os.environ, "OPENS": f"http://127.0.0.1:{PORT}/opens?w={self.id}", "PATH": f"{KEPT}/bin:{os.environ['PATH']}", "TERM": "xterm-256color", "COLORTERM": "truecolor"}, stdin=inner, stdout=inner, stderr=inner, start_new_session=True, preexec_fn=None if page else lambda: fcntl.ioctl(0, termios.TIOCSCTTY, 0))
    os.close(inner)
    threading.Thread(target=self.hears, daemon=True).start()
  def size(self, size):
    if self.page: return
    wide, high = map(int, size.split("x"))
    fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", max(2, high - self.less), max(2, wide), 0, 0))
  def looks(self, now):
    """Nobody looks where the line ended. Once it is back, what the app said of that before holds again."""
    said = (self.saw if now else b'["focused",""]\n') if self.page else b"\x1b[I" if now else b"\x1b[O"
    with self.hand, contextlib.suppress(OSError): self.over or os.write(self.fd, said)
  def hears(self):
    with contextlib.suppress(OSError), open(self.fd, "rb", closefd=False) as told:
      while data := told.readline() if self.page else told.read1(65536): self.adds(data)
    self.ends()
    self.child.wait()
    os.close(self.fd)
  def adds(self, data):
    with self.news:
      self.first, self.wrote, self.at = (self.first + data)[:4096], (self.wrote + data)[-max(MOST, len(data)):], self.at + len(data)
      self.title = b"".join(re.findall(rb"\x1b]2;[^\a]+\a", self.wrote[-len(data) - 999:])[-1:]) or self.title
      self.news.notify_all()
  def ends(self):
    windows.pop(self.id, None)
    self.over = True
    with contextlib.suppress(OSError): self.child.send_signal(signal.SIGHUP)
    with self.news: self.news.notify_all()

def sessions(): return json.loads(subprocess.run([ON["furb"], "sessions", "--json"], capture_output=True, text=True, timeout=30).stdout or "[]")
def last(session):
  """The one where an app was, or that spoke last, in any folder."""
  return [one["id"] for one in sorted(sessions(), key=lambda one: (one["id"] == session, one["last"]))[-1:]]

class Server(http.server.ThreadingHTTPServer): server_bind = socketserver.TCPServer.server_bind  # no DNS, since 20 s of silence end a door

def hashed(secret): return hashlib.sha256(secret.encode()).hexdigest()

class Site(http.server.BaseHTTPRequestHandler):
  def log_message(self, *_): pass
  def do_GET(self): self.goes({"": lambda _: self.says(200, (HERE / "page.html").read_text().replace("SERVER", notices.b64(notices.point(notices.times(notices.own()))))), "asked": self.asked, "out": self.out, "file": self.file, "link": self.link, "now": self.now, "joined": self.joined})
  def do_POST(self): self.goes({"in": self.takes, "put": self.put, "pair": self.pair, "tells": self.tells, "opens": self.opens, "link": self.hears, "join": self.join, "part": self.part})
  def goes(self, ways):
    path, _, said = self.path[1:].partition("?")
    self.said, body = dict(urllib.parse.parse_qsl(said)), self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 1 << 24))
    with contextlib.suppress(OSError):  # the line went
      if not self.his(): self.says(403, "Only a device of the owner of this machine may come here.")
      elif path in ("worker.js", "manifest.json", "icon.png"): self.says(200, (HERE / path).read_bytes(), mimetypes.guess_type(path)[0])
      elif path not in ways: self.says(404)
      else: ways[path](body)
  def his(self):
    """Only this page, on this machine or for his login at Tailscale: no other site, login or tagged device."""
    head = self.headers
    host, login = head.get("X-Forwarded-Host") or head.get("Host", ""), head.get("Tailscale-User-Login")
    return host.partition(":")[0] in ("127.0.0.1", site.name) and head.get("Origin", "//" + host).partition("//")[2] == host and (login == site.owner or not login and "X-Forwarded-For" not in head)
  def heads(self, code, **more):
    self.send_response(code)
    for name, said in dict(Cache_Control="no-store", X_Frame_Options="DENY", **more).items(): self.send_header(name.replace("_", "-"), said)
    self.end_headers()
  def says(self, code, said="", kind="text/html", **more):
    data = said if isinstance(said, bytes) else said.encode()
    self.heads(code, Content_Type=f"{kind}; charset=utf-8", Content_Length=len(data), **more)
    self.wfile.write(data)
  def device(self):
    """Which device brings its secret. Here it goes by the hash of that alone."""
    id = hashed("".join(re.findall(r"\bfurb_remote=([\w-]+)", self.headers.get("Cookie", ""))))
    return (KEPT / "devices" / id).exists() and id
  def pair(self, body):
    """A code lets one device in, once. Nobody guesses one of 31 ** 8 in its ten minutes."""
    with lock:
      held, code = kept("code"), re.sub(r"\W", "", body.decode(errors="replace")).upper()
      if held.get("until", 0) <= time.time() or held["code"] != code: return self.says(403, "This code is wrong or no longer valid. Type /remote in furb to see the current one.")
      (KEPT / "code").unlink(missing_ok=True)
    secret, name = secrets.token_urlsafe(32), "unnamed device"
    with contextlib.suppress(OSError, ValueError, KeyError, subprocess.SubprocessError): name = asks("whois", self.headers.get("X-Forwarded-For", ""))["Node"]["ComputedName"]
    puts(f"devices/{hashed(secret)}", {"name": name})
    self.says(200, Set_Cookie=f"furb_remote={secret}; Path=/; Max-Age=31536000; HttpOnly; Secure; SameSite=Strict")
  def join(self, body):
    """Another computer of his asks in. Only it knows the number that it sends, so it is asked back."""
    said = json.loads(body)
    if not (one := computers().get(said["url"].rpartition(":")[0])): return self.says(403)
    name = one["DNSName"].partition(".")[0]
    if kept(f"machines/{name}").get("parted") and not said["again"]: return self.says(200, "null")
    Door(said["url"]).asks(f"/joined?n={said['n']}").read()
    holds(name, said["url"], said["secret"])
    lets(name, mine := secrets.token_urlsafe(32))
    self.says(200, json.dumps(mine))
  def joined(self, _): self.says(200 if self.said.get("n") == kept("joining") else 403)
  def part(self, _):
    if not (device := self.device()): return self.says(401)
    if name := kept(f"devices/{device}").get("machine"): forgets(name)
    self.says(204)
  def tells(self, body):
    """Where the service of this device takes a call for it."""
    if not (device := self.device()): return self.says(401)
    if (had := kept(f"notices/{device}")).get("to") != (to := json.loads(body)): puts(f"notices/{device}", {**had, "to": to})
    self.says(204)
  def asked(self, _):
    """The questions that still wait: the page takes each other notice away."""
    if not self.device(): return self.says(401)
    self.says(404) if notices.asked is None else self.says(200, json.dumps([*notices.asked]), "application/json")
  def window(self):
    device, one = self.device(), windows.get(self.said.get("w"))
    return one if device and one and one.device == device else self.says(410 if device else 401)
  def file(self, _):
    if one := self.window():
      at = self.said["at"]
      self.says(200, pathlib.Path(at).read_bytes()) if at in one.files and os.path.isfile(at) else self.says(404)
  def takes(self, body):
    """What he types: a piece that comes again counts once."""
    if not (one := self.window()): return
    with one.hand:
      page, n = self.said["page"], int(self.said["n"])
      if n > one.took.get(page, 0):
        one.took[page], one.saw = n, next((row + b"\n" for row in body.split(b"\n")[::-1] if row.startswith(b'["focused"')), one.saw)
        while body: body = body[os.write(one.fd, body):]
      one.size(self.said.get("size"))
    self.says(204)
  def put(self, body):
    """A file from where he sits lies here then, and the answer is its path. One that was cut gets none."""
    if self.window() and len(body) == int(self.headers["Content-Length"]):
      at = pathlib.Path(tempfile.mkdtemp(prefix="furb-"), re.sub(r"[^\w.-]", "-", self.said["name"]))
      at.write_bytes(body)
      self.says(200, str(at))
  def opens(self, body):
    """What he presses in a window opens where he sits. Its furb alone knows this name."""
    if not (one := windows.get(self.said.get("w"))): return self.says(410)
    to = body.decode()
    one.files.add(to)
    one.adds(json.dumps({"opens": to}).encode() + b"\n" if one.page else b"\x1b]7791;%s\7" % body)
    self.says(204)
  def now(self, _):
    """How his other machine sees this one."""
    if not (device := self.device()): return self.says(401)
    os.utime(KEPT / "devices" / device)
    self.says(200, json.dumps({"cores": os.cpu_count(), "load": os.getloadavg()[0], "sessions": sessions()}), "application/json")
  def link(self, _):
    """The daemon here for a furb on another machine of his: all that it says, as long as that line holds and the device may come."""
    if not (device := self.device()): return self.says(401)
    if not text(): return self.says(404)
    with subprocess.Popen([ON["furb"], "link"], cwd=pathlib.Path.home(), stdin=-1, stdout=-1, start_new_session=True) as one:
      links[self.said["w"]], one.hand, one.took, row = one, threading.Lock(), 0, True
      try:
        self.heads(200, Content_Type="application/octet-stream")
        while (KEPT / "devices" / device).exists():
          if not (ready := select.select([one.stdout], [], [], 5)[0]) and not row: continue  # in the middle of one
          if not (data := os.read(one.stdout.fileno(), 1 << 16) if ready else b"\n"): break
          row = data[-1:] == b"\n"
          self.wfile.write(data)
          self.wfile.flush()
      finally: links.pop(self.said["w"]); one.terminate()
  def hears(self, body):
    if not self.device(): return self.says(401)
    if not (one := links.get(self.said.get("w"))): return self.says(410, "the line to it ended")
    with one.hand:
      if not body: one.stdin.close()  # the answer still comes until it ends
      elif (n := int(self.said["n"])) > one.took: one.took = n; one.stdin.write(body); one.stdin.flush()
    self.says(204)
  def out(self, _):
    if not (device := self.device()): return self.says(401)
    if not text(): return self.says(404)  # the door goes, and a window would begin his furb again
    at, size, page, head = int(self.said["at"]), self.said.get("size"), self.said.get("as") == "page", b""
    with lock:
      own, asks_ = [one for one in windows.values() if (one.device, one.page) == (device, page)], self.said.get("s")
      one = next((one for one in own if one.id == self.said.get("w")), None) or (page or not asks_) and next((one for one in own if one.left), None) or Window(device, size, page, asks_)
      if one not in own and asks_:  # he pressed a notice, and what he left there goes
        for old in own: old.left and old.ends()
      windows[one.id] = one
    if one.left: one.looks(True)
    with one.news:
      one.turn += 1  # the newest line of a window ends the one before, which a phone that slept never closed
      one.left, turn = 0, one.turn
      one.news.notify_all()
      if at > one.at or at < one.at - len(one.wrote) or not at and one.at: at, head = one.at, b"" if page else one.first.partition(b"\x1b[?2026h")[0] + one.title  # a new page: how furb sets a terminal up, then all of it drawn anew
      if page: one.adds(b"\n")  # an app hears of an answer by its first byte
    os.utime(KEPT / "devices" / device)
    self.heads(200, Content_Type="application/octet-stream", X_Window=one.id, X_At=at - len(head))
    try:
      self.wfile.write(head)
      if head:  # one row less until all is drawn for that, whatever size its page says meanwhile
        one.less = 1
        one.size(size)
        with one.news: one.news.wait_for(lambda: one.over or b"\x1b[1;1H" in one.wrote[len(one.wrote) + at - one.at:], 5)
        one.less = 0
      one.size(size)
      while one.turn == turn and not one.over and one.at - at <= len(one.wrote):
        with one.news:
          if not one.news.wait_for(lambda: one.at > at or one.turn != turn or one.over, 5): one.adds(b"\n" if page else b"\0")  # heartbeat
          data, at = one.wrote[len(one.wrote) - (one.at - at):], one.at
        self.wfile.write(data)
    finally:
      if one.turn == turn: one.left = time.time(); one.looks(False)

def shows():
  """Tailscale shows the page to his own network as long as this runs."""
  while not site.over:
    site.url = ""
    if needs(): site.why = ""; time.sleep(2); continue  # the page of the devices says what
    try:
      got = asks("status")
      site.name, site.owner = got["Self"]["DNSName"].rstrip("."), got["User"][str(got["Self"]["UserID"])]["LoginName"]
      said = ""
      for line in subprocess.Popen(["/bin/sh", "-c", '{ "$@"; kill 0; } & read _; kill 0', "-", tailscale(), "serve", f"--https={PORT}", f"http://127.0.0.1:{PORT}"], stdin=held[0], stdout=-1, stderr=-2, text=True, start_new_session=True).stdout:
        said = "Your code appears here once you allow HTTPS in your Tailscale network, at " + line.strip() if "login.tailscale.com" in line else (said + line)[-600:]
        site.url, site.why = (f"https://{site.name}:{PORT}", "") if "https://" + site.name in said else ("", said.strip())  # or a refusal
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as x: site.why = f"Tailscale does not say who is signed in here: {type(x).__name__} {x}"
    time.sleep(5)

def serves():
  """Another program may hold the port for a while."""
  while not site.over:
    try: page = Server(("127.0.0.1", PORT), Site)
    except Exception as x: site.why = f"Set another port for this kit in /settings. {PORT} does not open: {x}"; time.sleep(5)
    else:
      for one, words in (shows, ()), (notices.follows, (site, windows)): threading.Thread(target=one, args=words, daemon=True).start()
      page.serve_forever()

def text():
  """Where this text lies and when it was written, or 0 once he turned this kit off, or took it or his furb away."""
  with contextlib.suppress(OSError, KeyError, StopIteration):
    at, said = place() / "door.py", KEPT.parent / "furb.toml"
    if not (said.exists() and re.search(r"(?m)^\[kits.remote]\n(?:(?!\[).*\n)*on = false", said.read_text())): return at, at.stat().st_mtime
  return 0

if __name__ == "__main__" and ON:
  alone = open(KEPT / "lock", "w")
  fcntl.flock(alone, fcntl.LOCK_EX)
  if not handed() if sys.platform != "darwin" else AGENT.exists() and b"bootout" not in AGENT.read_bytes():  # an older furb began it: held back, with no end, or so that no restart does
    subprocess.run([sys.executable, "-B", "-c", "import look; look.begins()"], cwd=HERE, start_new_session=True)  # it ends this door
    if sys.platform != "darwin": sys.exit()  # one that no systemd holds: the new one waits for this lock
  threading.Thread(target=serves, daemon=True).start()
  for name in "bin", "notices": (KEPT / name).mkdir(exist_ok=True)
  for name in "open", "xdg-open":
    at = KEPT / "bin" / name
    at.write_text('#!/bin/sh\nexec curl -s --data-raw "$1" "$OPENS"\n')
    at.chmod(0o755)
  began, stood, told, at = text(), None, None, 0
  while (written := text()) and kept("on") == ON and (windows or written == began):  # a new text runs once no window is open
    for one in [*windows.values()]:
      if not (KEPT / "devices" / one.device).exists() or one.left and time.time() - one.left > 3600: one.ends()
    now = {**vars(site), "here": sorted({one.device for one in [*windows.values()] if not one.left})}
    with contextlib.suppress(OSError, KeyError, StopIteration):  # his furb was deleted in this moment
      if written != stood: points(); stood = written
      if now != told or time.time() - at > 2: puts("open", now); told, at = now, time.time()
    time.sleep(0.2)
  for one in [*windows.values()]: one.ends()
  site.over = True
  os.close(held[1])
  (KEPT / "open").unlink(missing_ok=True)
  notices.calling.acquire()  # a call on its way is noted first, or the next door makes it again
if __name__ == "__main__":
  if not text(): time.sleep(3)  # an update takes the text away for a moment
  if text(): os.execv(sys.executable, points())
  for name in "on", "code": (KEPT / name).unlink(missing_ok=True)  # so no view that still stands opens it again
  sys.exit(sys.platform != "darwin")  # systemd then runs the job once more, which takes itself away
