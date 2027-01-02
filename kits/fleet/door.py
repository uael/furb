"""The way in for his own devices: a page at the address that Tailscale gave this machine. Tailscale says of each line which device began it, so nobody types a code. Each window there is a furb that stays when the line is lost: in a terminal, or for an app the lines of `furb page`.

/out?as=page&at=0&s=SESSION gives the lines, X-Window its window. A cut line comes again by &w= and &at= of the first byte that it lacks. Where X-At names another one, `["lacks"]` brings all parts anew. What it says goes to /in?w=&page=&n=, once for each n. `{"opens": ..}` is an address, or a file that /file?w=&at= brings, and a line that is no JSON is for him.

It shares only files with look.py, in $FURB_HOME/remote: `on` says how it runs, `devices/` has a file for each one by its id at Tailscale, and `open` says what is so here."""
import contextlib, fcntl, gc, http.server, json, mimetypes, os, pathlib, re, secrets, select, signal, socket, socketserver, ssl, struct, subprocess, sys, tempfile, termios, threading, time, types, urllib.parse
import notices, shares
from look import AGENT, KEPT, handed, kept, may, needs, opens, place, points, puts
from way import Shut, asks, status, tailscale

ON, MOST, windows, links, lock, starting = kept("on"), 1 << 18, {}, {}, threading.Lock(), threading.RLock()
PORT, HERE = ON.get("port"), pathlib.Path(__file__).parent
PARTS = [at.name for at in HERE.glob("*.py") if at.stem in {*sys.modules, "door"}]
site = types.SimpleNamespace(id="", owner="", login="", url="", why="", near=0, over=False, apart={})
sys.excepthook = lambda *why: (puts("open", {"why": f"The page for your devices fell: {why[1]}"}), sys.__excepthook__(*why))

class Window:
  """It knows the last of what furb wrote, so a line that comes again goes on at the same byte."""
  def __init__(self, device, size, page, session):
    self.device, self.page, self.id, self.news, self.hand = device, page, secrets.token_hex(8), threading.Condition(), threading.Lock()
    self.first = self.wrote = self.saw = self.title = b""
    self.took, self.files = {}, set()  # the last piece of each page, and what furb opened here
    self.at = self.turn = self.left = self.less = self.over = 0
    self.fd, inner = (end.detach() for end in socket.socketpair()) if page else os.openpty()
    self.size(size)
    self.child = subprocess.Popen([ON["furb"], *["page"][:page], *last(session)], cwd=pathlib.Path.home(), env={**os.environ, "OPENS": f"http://127.0.0.1:{site.near}/?w={self.id}", "PATH": f"{KEPT}/bin:{os.environ['PATH']}", "TERM": "xterm-256color", "COLORTERM": "truecolor"}, stdin=inner, stdout=inner, stderr=inner, start_new_session=True, preexec_fn=None if page else lambda: fcntl.ioctl(0, termios.TIOCSCTTY, 0))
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

def sessions():
  """Begins furb where none runs, but not where his home is being deleted, which would come back by it: that one has no lock."""
  return json.loads(subprocess.run([ON["furb"], "sessions", "--json"], capture_output=True, text=True, timeout=30).stdout or "[]") if (KEPT.parent / "lock").exists() else []
def last(session):
  """The one where an app was, or that spoke last, in any folder."""
  return [one["id"] for one in sorted(sessions(), key=lambda one: (one["id"] == session, one["last"]))[-1:]]

class Near(http.server.BaseHTTPRequestHandler):
  """What he presses in a window opens where he sits. It comes from this machine alone, and only the furb of that window knows its name."""
  def log_message(self, *_): pass
  def do_POST(self):
    body = self.rfile.read(int(self.headers["Content-Length"]))
    if one := windows.get(self.path.rpartition("=")[2]):
      one.files.add(body.decode())
      one.adds(json.dumps({"opens": body.decode()}).encode() + b"\n" if one.page else b"\x1b]7791;%s\7" % body)
    self.send_response(204 if one else 410)
    self.end_headers()

def begins(*a, of=subprocess.Popen.__init__, **k):
  with starting: of(*a, **k)
subprocess.Popen.__init__ = begins

class Server(http.server.ThreadingHTTPServer):
  server_bind = socketserver.TCPServer.server_bind  # no DNS, since 20 s of silence end a door
  def __init__(self, at):
    self.address_family = socket.AF_INET6 if ":" in at else socket.AF_INET
    super().__init__((at, PORT), Site)
  def finish_request(self, line, at):
    """In the thread of this line, so one that says nothing holds up no other. A phone keeps it for its next keys."""
    line.settimeout(120)
    with contextlib.suppress(OSError), self.seal.wrap_socket(line, server_side=True) as line: super().finish_request(line, at)

def who(at):
  """Which device of his began this line, as Tailscale says it, and None for a friend, a tagged server and a program of this machine."""
  with contextlib.suppress(OSError, ValueError, KeyError, subprocess.SubprocessError):
    one = asks("whois", "[%s]:%s" % at[:2] if ":" in at[0] else "%s:%s" % at)["Node"]
    if one["User"] == site.owner and not one.get("Tags") and one["StableID"] != site.id: return types.SimpleNamespace(id=one["StableID"], name=one["ComputedName"], of=one)

class Site(http.server.BaseHTTPRequestHandler):
  protocol_version = "HTTP/1.1"
  def setup(self):
    super().setup()
    self.node = who(self.client_address)
  def log_message(self, *_): pass
  def do_GET(self): self.goes({"asked": self.asked, "out": self.out, "file": self.file, "link": self.link, "now": self.now, "kit": self.kit})
  def do_POST(self): self.goes({"in": self.takes, "put": self.put, "tells": self.tells, "link": self.hears, "shares": self.shares})
  def goes(self, ways):
    path, _, said = self.path[1:].partition("?")
    self.said, size = dict(urllib.parse.parse_qsl(said)), int(self.headers.get("Content-Length", 0))
    with contextlib.suppress(OSError):  # the line went
      if size > 1 << 24: return self.says(413, Connection="close")
      body = self.rfile.read(size)
      if not self.node: self.says(403, "Only another device of the owner of this machine may come here, signed in to the same account of Tailscale")
      elif not self.his(path): self.says(403, f"Open furb by its own address, {site.url}")
      elif self.command == "GET" and not path: self.says(200, (HERE / "page.html").read_text().replace("SERVER", notices.b64(notices.point(notices.times(notices.own())))))
      elif path in ("worker.js", "manifest.json", "icon.png"): self.says(200, (HERE / path).read_bytes(), mimetypes.guess_type(path)[0])
      elif path == "join": self.says(426, "The furb there is newer. Type /update on this machine, and the two find each other")
      elif path not in ways: self.says(404)
      elif kept(f"devices/{self.node.id}").get("removed"): self.says(403, f"This device was removed on {site.url[8:].partition('.')[0]}. To let it in again, type /fleet in furb there")
      elif self.command == "GET" and path in ("now", "link", "out") and (site.over or not text()): self.says(502)  # it goes
      else: ways[path](body)
  def his(self, path):
    """Only this page: a name that leads here from elsewhere or another site gets nothing, but a link to the page itself."""
    head = self.headers
    return head.get("Host") == site.url[8:] and head.get("Origin", site.url) == site.url and (head.get("Sec-Fetch-Site", "none") in ("none", "same-origin") or self.command == "GET" and not path)
  def heads(self, code, **more):
    self.send_response(code)
    for name, said in dict(Cache_Control="no-store", X_Frame_Options="DENY", **more).items(): self.send_header(name.replace("_", "-"), said)
    self.end_headers()
  def says(self, code, said="", kind="text/html", **more):
    if code == 204: return self.heads(code)
    data = said if isinstance(said, bytes) else said.encode()
    self.heads(code, Content_Type=f"{kind}; charset=utf-8", Content_Length=len(data), **more)
    self.wfile.write(data)
  def came(self, computer=False):
    """Its file says when it was here. One of a computer with furb stands in another list than a phone."""
    had = kept(at := f"devices/{self.node.id}")
    if had and had.get("computer", False) >= computer: os.utime(KEPT / at)
    else: puts(at, {**had, "name": self.node.name, "computer": computer})
  def tells(self, body):
    """Where the service of this device takes a call for it."""
    self.came()
    had, to = kept(at := f"notices/{self.node.id}"), json.loads(body)
    for one in (KEPT / "notices").glob("[!.]*"):  # a door of before knew it by another name, and would call it twice
      if one.name != self.node.id and kept(f"notices/{one.name}").get("to") == to: (KEPT / "devices" / one.name).unlink(missing_ok=True); one.unlink(missing_ok=True)
    if had.get("to") != to: puts(at, {**had, "to": to})
    self.says(204)
  def asked(self, _):
    """The questions that still wait: the page takes each other notice away."""
    self.says(404) if notices.asked is None else self.says(200, json.dumps([*notices.asked]), "application/json")
  def window(self):
    one = windows.get(self.said.get("w"))
    return one if one and one.device == self.node.id else self.says(410)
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
  def now(self, _):
    """For his other machine. It names its own port, since only the usual one is tried."""
    self.came(True)
    if port := self.said.get("port"):
      to, one = self.node.of["Name"].rstrip("."), self.node.of["Addresses"][0].partition("/")[0]
      opens(to.partition(".")[0], {"url": f"https://{to}:{port}", "at": one, "id": self.node.id})
    self.says(200, json.dumps({"cores": os.cpu_count(), "load": os.getloadavg()[0], "sessions": sessions()}), "application/json")
  def shares(self, body): self.says(200, json.dumps(shares.joins(json.loads(body))), "application/json")
  def kit(self, _): self.says(200, json.dumps(shares.files(self.said["name"])), "application/json")
  def link(self, _):
    """The daemon here for a furb on another machine of his: all that it says, as long as that line holds and the device may come."""
    self.came(True)
    with subprocess.Popen([ON["furb"], "link"], cwd=pathlib.Path.home(), stdin=-1, stdout=-1, start_new_session=True) as one:
      one.device, one.hand, one.took, one.carries, row = self.node.id, threading.Lock(), 0, False, True
      links[self.said["w"]] = one
      try:
        self.heads(200, Content_Type="application/octet-stream", Connection="close")
        while True:
          if not (ready := select.select([one.stdout], [], [], 5)[0]) and not row: continue  # in the middle of one
          if not (data := os.read(one.stdout.fileno(), 1 << 16) if ready else b"\n"): break
          row = data[-1:] == b"\n"
          self.wfile.write(data)
      finally: links.pop(self.said["w"]); one.terminate()
  def hears(self, body):
    one = links.get(self.said.get("w"))
    if not one or one.device != self.node.id: return self.says(410, "the line to it ended")
    with one.hand:
      if not body: one.stdin.close()  # the answer still comes until it ends
      elif (n := int(self.said["n"])) > one.took: one.took, one.carries = n, one.carries or body[:6] == b'{"git"'; one.stdin.write(body); one.stdin.flush()
    self.says(204)
  def out(self, _):
    self.came()
    device = self.node.id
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
    self.heads(200, Content_Type="application/octet-stream", X_Window=one.id, X_At=at - len(head), Connection="close")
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

def seals(name):
  """The certificate by which a browser trusts this page. Tailscale keeps it, and renews it in time when it is asked each day."""
  got = subprocess.run([tailscale(), "cert", "--cert-file", "-", "--key-file", "-", name], capture_output=True, text=True, timeout=120)
  if got.returncode: raise Shut(f"Tailscale gives no certificate for {name}: {got.stderr.strip()[-500:]}")
  seal = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
  with tempfile.NamedTemporaryFile("w") as both: both.write(got.stdout); both.flush(); seal.load_cert_chain(both.name)
  Server.seal = seal

def stays():
  """Holds the page at the address of now, also once he signed in with another account."""
  page, stood, sealed = None, None, 0
  while not site.over:
    try:
      got = status()
      if needs(got): site.url = site.why = ""  # the page of the devices says what
      else:
        own = got["Self"]
        # Where Tailscale has no network card, as in a container, it brings each line to this address, and still says who began it
        now = own["TailscaleIPs"][0] if got.get("TUN", True) else "127.0.0.1", own["DNSName"].rstrip("."), own["ID"], own["UserID"]
        if now != stood:
          seals(now[1])
          if page: page.shutdown(); page.server_close(); page = stood = None
          site.id, site.owner, site.login = own["ID"], own["UserID"], got["User"][str(own["UserID"])]["LoginName"]
          try: page = Server(now[0])
          except OSError as x: raise Shut(f"Set another port for this kit in /settings. {PORT} does not open: {x}")
          threading.Thread(target=page.serve_forever, daemon=True).start()
          stood, sealed = now, time.time()
        elif time.time() > sealed + 86400:
          sealed = time.time()
          with contextlib.suppress(OSError, subprocess.SubprocessError): seals(now[1])  # the one of before holds for weeks
        site.url, site.why = f"https://{now[1]}" + f":{PORT}" * (PORT != 443), ""  # no browser names that one
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as x: site.url, site.why = "", str(x) if isinstance(x, Shut) else f"Tailscale does not say who is signed in here: {type(x).__name__} {x}"
    time.sleep(30 if site.url else 2)

def holds(at):
  """What the modules of this door hold in that folder, so a newer furb with the same ones cuts no line."""
  return {one.name: one.read_bytes() for one in at.glob("*.py") if one.name in PARTS}
def text():
  """Where this text lies and when it was written, or 0 once he turned this kit off, or took it or his furb away."""
  with contextlib.suppress(OSError, KeyError, StopIteration):
    at, said = place() / "door.py", KEPT.parent / "furb.toml"
    if not (said.exists() and re.search(r"(?m)^\[kits\.(?:fleet|remote)]\n(?:(?!\[).*\n)*on = false", said.read_text())): return at, at.stat().st_mtime
  return 0

if __name__ == "__main__" and ON:
  alone = open(KEPT / "lock", "w")
  fcntl.flock(alone, fcntl.LOCK_EX)
  if not handed() if sys.platform != "darwin" else AGENT.exists() and b"bootout" not in AGENT.read_bytes():  # an older furb began it: held back, with no end, or so that no restart does
    subprocess.run([sys.executable, "-B", "-c", "import look; look.begins()"], cwd=HERE, start_new_session=True)  # it ends this door
    if sys.platform != "darwin": sys.exit()  # one that no systemd holds: the new one waits for this lock
  near = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Near)
  site.near = near.server_address[1]
  for name in "bin", "notices": (KEPT / name).mkdir(exist_ok=True)
  for name in "open", "xdg-open":
    at = KEPT / "bin" / name
    at.write_text('#!/bin/sh\nexec curl -s --data-raw "$1" "$OPENS"\n')
    at.chmod(0o755)
  # After a restart, furb begins by `sessions`: work goes on and what is due comes
  for one, words in (near.serve_forever, ()), (stays, ()), (sessions, ()), (notices.follows, (site, windows)), (shares.follows, (site,)): threading.Thread(target=one, args=words, daemon=True).start()
  began, same, stood, told, at = holds(HERE), True, None, None, 0
  # Another text runs once no window is open and no request or file is on its way. A daemon joins again by itself
  while (written := text()) and kept("on") == ON and (same or windows or any(one.carries for one in [*links.values()])):
    for one in [*windows.values()]:
      if not may(one.device) or one.left and time.time() - one.left > 3600: one.ends()
    for one in [*links.values()]: may(one.device) or one.terminate()
    now = {**vars(site), "here": sorted({one.device for one in [*windows.values()] if not one.left})}
    with contextlib.suppress(OSError, KeyError, StopIteration):  # his furb was deleted in this moment
      if written != stood: points(); same, stood = holds(written[0].parent) == began, written
      if now != told or time.time() - at > 2: puts("open", now); told, at = now, time.time()
    time.sleep(0.2)
  site.over = True  # first, or a new window begins furb again
  for one in [*windows.values()]: one.ends()
  (KEPT / "open").unlink(missing_ok=True)
  notices.calling.acquire()  # a call on its way is noted first, or the next door makes it again
  starting.acquire()  # for good, or the next door keeps dead what a thread begins now
  for one in [*filter(lambda one: isinstance(one, subprocess.Popen) and hasattr(one, "pid"), gc.get_objects())]: one.kill(); one.wait()
if __name__ == "__main__":
  if not text(): time.sleep(3)  # an update takes the text away for a moment
  if text(): os.execv(sys.executable, points())
  (KEPT / "on").unlink(missing_ok=True)  # so no view that still stands opens it again
  sys.exit(sys.platform != "darwin")  # systemd then runs the job once more, which takes itself away
