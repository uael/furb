"""The stories of fleet: a real furb, the real door, and a browser with the size and the finger of a phone. Tailscale and launchd have stand-ins. With --faults each law also has to fail once its fault is planted.

uv run -q --no-project -p 3.14 --with pyte,playwright python -B kits/fleet/tests/devices.py [--faults] [law or part ..]     It wants Google Chrome.

`--safari` plays the page in that engine, which forgives less. `python -m playwright run-server --port 4791` gives it, outside of the door."""
import array, base64, concurrent.futures, contextlib, faulthandler, filecmp, http.client, http.server, json, os, pathlib, random, re, shutil, signal, socket, socketserver, ssl, subprocess, sys, tempfile, threading, time, traceback
from playwright.sync_api import Error, sync_playwright
KIT, LAWS, FAULTS, SAFARI, MAC = pathlib.Path(__file__).resolve().parents[1], {}, "--faults" in sys.argv, "--safari" in sys.argv, sys.platform == "darwin"
sys.path.insert(0, str(KIT.parents[1] / "check"))
from play import Red, World

TAILSCALE = """#!/bin/sh
# One network of two computers and a phone, all on this machine. A line from a port with a file of its own comes from whom that names
[ "${FURB_HOME##*/}" = mini ] && own=mini at=192.0.2.8 from=box near=192.0.2.7 card=false || { own=box at=::1 from=pixel near=127.0.0.1 card=true; }
case $1 in
  status) echo '{"BackendState": "Running", "TUN": '$card', "CertDomains": ["x"], "Self": {"ID": "n'$own'", "DNSName": "'$own'.ts.net.", "UserID": 1, "TailscaleIPs": ["'$at'"]}, "User": {"1": {"LoginName": "me@x"}}, "Peer": {"p": {"ID": "npixel", "DNSName": "pixel.ts.net.", "UserID": 1, "OS": "android", "Online": true, "TailscaleIPs": ["127.0.0.1"]}}}';;  # furb: public
  whois) cat "$0.${3##*:}" 2>/dev/null || echo '{"Node": {"StableID": "n'$from'", "ComputedName": "'$from'", "Name": "'$from'.ts.net.", "Addresses": ["'$near'/32"], "User": 1}}';;
  cert) cat "${0%/*}/box.pem";;
  nc) exec /usr/bin/nc ::1 "$3";;  # mini has no network card, so nothing else reaches the number of box
esac
"""
class Way(socketserver.StreamRequestHandler):
  """How a browser of one device comes to the door: each name leads here, and the line bears the name of that device."""
  def handle(self):
    host, port = self.rfile.readline().decode().split()[1].rsplit(":", 1)
    while self.rfile.readline().strip(): pass
    try: out = self.server.desk.line(self.server.node) if host.endswith(".ts.net") else socket.create_connection((host, port), 20)
    except OSError: return
    self.wfile.write(b"HTTP/1.1 200 OK\r\n\r\n")
    def brings(a, b):
      with contextlib.suppress(OSError):
        while data := a.recv(65536): b.sendall(data)
      for one in a, b:
        with contextlib.suppress(OSError): one.shutdown(2)
    threading.Thread(target=brings, args=(out, self.connection), daemon=True).start()
    brings(self.connection, out)
LAUNCHCTL = """#!/usr/bin/env python3
import os, pathlib, plistlib, signal, subprocess, sys, time
job = pathlib.Path(__file__).with_name("job")  # it holds one until its bootout, and refuses a second one of that name
if sys.argv[1] == "bootout":
  if not job.exists(): sys.exit(3)
  loop = int(job.read_text())
  os.kill(loop, signal.SIGSTOP)
  subprocess.run(["pkill", "-P", str(loop)])
  os.kill(loop, signal.SIGKILL)
  job.unlink()
elif job.exists(): sys.exit(5)
elif (held := plistlib.load(open(sys.argv[3], "rb"))).get("ProcessType") != "Interactive" or "StandardErrorPath" in held: sys.exit("it would wait behind all that runs here, or bring his deleted home back")
elif os.fork():
  while not job.exists(): time.sleep(0.01)
else:
  os.setsid()
  job.write_text(str(os.getpid()))  # by itself: a look is ended after 10 s with all that it began, and nothing ends a loop with no number
  for n in range(3): os.dup2(os.open("/dev/null", os.O_RDWR), n)
  while True:
    subprocess.run(held["ProgramArguments"], env=held["EnvironmentVariables"])
    time.sleep(0.2)
"""
SYSTEMCTL = """#!/usr/bin/env python3
import os, pathlib, shlex, signal, subprocess, sys, time
job = pathlib.Path(__file__).with_name("job")
if sys.argv[2] == "enable":
  own = pathlib.Path.home() / ".config/systemd/user" / os.path.basename(sys.argv[-1])
  if own.exists() and not own.is_symlink(): sys.exit(1)  # as systemd, which writes over no file of his
  job.with_name("unit").write_text(sys.argv[-1])  # a whole path, wherever that is
if sys.argv[2] != "restart": sys.exit()
for one in job.read_text().split() if job.exists() else ():  # the loop first, so it begins no other door meanwhile
  try: os.kill(int(one), signal.SIGKILL)
  except ProcessLookupError: pass
unit = dict(row.split("=", 1) for row in pathlib.Path(job.with_name("unit").read_text()).read_text().split("\\n") if "=" in row)
words = [one.replace("%%", "%").replace("$$", "$") for one in shlex.split(unit["ExecStart"])]
if os.fork(): sys.exit()
os.setsid()
for n in range(3): os.dup2(os.open("/dev/null", os.O_RDWR), n)
while True:
  door = subprocess.Popen(words, env={"HOME": os.environ["HOME"], "PATH": f"{job.parent}:/usr/bin:/bin"})
  job.write_text(f"{os.getpid()} {door.pid}")
  if not (end := door.wait()) or unit.get("Restart") != "on-failure" or end == -signal.SIGTERM and "SIGTERM" not in unit.get("RestartForceExitStatus", ""): break
  time.sleep(0.2)
"""

class Desk(World):
  def __init__(self, browser, phone, *plants):
    """With this kit as furb brings it, or with a fault in a copy of it."""
    plants = [one for one in plants if one]
    self.kit = shutil.copytree(KIT, pathlib.Path(tempfile.mkdtemp(), "fleet"), ignore=shutil.ignore_patterns("tests", "__pycache__")) if plants else KIT
    for name, old, new in plants: (self.kit / name).write_text((self.kit / name).read_text().replace(old, new))
    super().__init__(kits=[self.kit] if plants else [])
    for name, text in ("launchctl", LAUNCHCTL), ("systemctl", SYSTEMCTL), ("loginctl", "#!/bin/sh\n"), ("tailscale", TAILSCALE): (self.at / name).write_text(text); (self.at / name).chmod(0o755)
    key, seal = self.at / "box.key", self.at / "box.pem"
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "30", "-subj", "/CN=box.ts.net", "-addext", "subjectAltName=DNS:box.ts.net,DNS:mini.ts.net", "-keyout", key, "-out", seal], check=True, capture_output=True)
    seal.write_text(seal.read_text() + key.read_text())
    (self.at / "u/.profile").write_text(f"PATH={self.at}:$PATH\n")  # so furb finds them before those of the person
    self.port = random.randrange(20000, 32000)  # what bind(0) names, any connection can take
    toml, own = self.home / "furb.toml", "[kits.fleet]\n"
    toml.write_text(toml.read_text().replace(own, "") + f"{own}port = {self.port}\n")  # else it takes his port
    self.site = f"https://box.ts.net:{self.port}"
    self.context = browser.new_context(**self.comes_by("npixel", "pixel"), **phone | {"device_scale_factor": 1})  # with no graphics card nine times the points took most of the time
    self.page = self.context.new_page()
    self.page.set_default_timeout(120_000)
    self.page.set_default_navigation_timeout(240_000)  # only `until` knows how slow a Mac is
  def comes_by(self, id, name):
    """What a browser of this device begins with."""
    way = type("Server", (socketserver.ThreadingTCPServer,), {"daemon_threads": True})(("127.0.0.1", 0), Way)
    way.desk, way.node = self, {"StableID": id, "ComputedName": name, "User": 1}
    threading.Thread(target=way.serve_forever, daemon=True).start()
    return {"proxy": {"server": "http://127.0.0.1:%s" % way.server_address[1]}, "ignore_https_errors": True}
  def line(self, node=None):
    out = socket.socket(socket.AF_INET6)
    out.bind(("::1", 0))
    (self.at / f"tailscale.{out.getsockname()[1]}").write_text(json.dumps({"Node": node})) if node else None
    out.settimeout(20)
    out.connect(("::1", self.port))
    out.settimeout(None)
    return out
  def opens(self):
    """Not as it is made: a play that falls here has to end what it began."""
    self.steps("open 120x54", "model say('One.')", "type Begin", "key enter", "see/20 One.", "type /fleet", "key enter", "see/20 .ts.net:")
    if filecmp.cmpfiles(his := (self.home / "remote/kit").resolve(), self.kit, ("door.py", "page.html"), False)[1]: raise Red(f"another kit is played: {his}")
  def steps(self, *lines):
    for line in lines: self.step(line)
  def kept(self, name): return json.loads((self.home / "remote" / name).read_text())
  def pairs(self, first=lambda: 0):
    self.page.goto(self.site, wait_until="commit")
    first()
    self.sees("One.")
  def shown(self):
    try: return self.page.evaluate("[...Array(term.rows).keys()].map(n => term.buffer.active.getLine(n).translateToString(true)).join('\\n')")
    except Error: return ""  # it loads
  def comes(self, holds, why, seconds=20): self.until(lambda: self.page.wait_for_timeout(50) or holds(), seconds, why)
  def sees(self, text, seconds=20): self.comes(lambda: text in self.shown(), f"the phone never shows {text}", seconds)
  def finds(self, words): return next((row.index(words), n) for n, row in enumerate(self.shown().split("\n")) if words in row)
  def point(self, column, row): return self.page.evaluate(f"(box => [box.x + box.width * ({column} + .5) / term.cols, box.y + box.height * ({row} + .5) / term.rows])(screen_.getBoundingClientRect())")
  def taps(self, column, row):
    self.page.touchscreen.tap(*self.point(column, row))
    return self.page.evaluate("document.activeElement == term.textarea")
  def types(self, text):
    """He taps again when no keyboard comes, as while furb still draws."""
    self.until(lambda: self.taps("term.buffer.active.cursorX", "term.buffer.active.cursorY"), 20, "no tap opens the keyboard")
    self.page.keyboard.type(text)
  def gets(self, path, body=None, node=None, **heads):
    link = http.client.HTTPSConnection("box.ts.net", self.port, context=ssl._create_unverified_context())
    link._create_connection = lambda *_: self.line(node)
    link.request("GET" if body is None else "POST", path, body, {name.replace("_", "-"): said for name, said in heads.items()})
    return link.getresponse()
  def asks_(self, *of, **more): return self.gets(*of, **more).status
  def left(self, *of):
    """What runs of these, by its words and its environment: whoever waits for one to come seeks it in the rows."""
    return [row[:200] for row in subprocess.run(["ps", *(["-axEww"] if MAC else ["axeww"]), "-o", "etime=,command="], capture_output=True, text=True).stdout.splitlines() if any(one in row for one in of)]
  def ends_(self, *of):
    self.until(lambda: not self.left(f"{self.home}/remote/kit/door.py", f"{self.at}/u/Library", *of), 15, "its way in stands")
  def strikes(self, how): subprocess.run(f"pkill {how} -P $(pgrep -f '{self.home}/remote/kit/[d]oor.py')", shell=True)  # a signal to each furb behind the door
  def opens_(self):
    """Whether another computer of his gets in."""
    with contextlib.suppress(OSError, http.client.HTTPException): return self.asks_("/now", node=MINI) == 200
  def dies(self, how="-9"): subprocess.run(["pkill", how, "-f", f"{self.home}/remote/kit/door.py"])
  def evidence(self):
    at, all_ = self.home / "remote", []
    for way in lambda: self.face.text(), self.shown, (at / "open").read_text, (at / "faults").read_text, lambda: "\n".join(self.left(str(self.home))), lambda: "\n".join(self.logs()):
      with contextlib.suppress(Exception): all_.append("\n".join(row.rstrip()[:160] for row in way().split("\n") if row.strip())[-900:])
    return "\n--\n".join(all_)
  def end(self):
    for page in [page for one in self.context.browser.contexts for page in one.pages]:
      with contextlib.suppress(Exception): page.goto("about:blank")  # never closed: on a Mac Chrome ended by SIGSEGV as it closed a window
    subprocess.run(["pkill", "-f", f"{self.at}/(launch|system)ctl"])  # first, since it begins the door again
    super().end()
    if self.kit != KIT: shutil.rmtree(self.kit.parent)

def law(old, new, name="page.html", here=True):  # not here: this machine, or this browser, does not show that fault
  if old not in (KIT / name).read_text(): sys.exit(f"{name} has no {old!r}, so its fault plants nothing")
  def put(f):
    LAWS.setdefault(f.__name__, (f, []))[1].extend([(name, old, new)] * here)
    return f
  return put

MINI = {"StableID": "nmini", "ComputedName": "mini", "User": 1}
def newer(w, name, kit="fleet", file="door.py", old="", new=""):
  """Lays a copy of furb as an update does, and waits until the door looks at it"""
  at, link, on = w.at / name, w.at / "now", w.home / "remote/on"
  shutil.copytree(w.kit, lies := at / "kits" / kit)
  (lies / file).write_text((lies / file).read_text().replace(old, new))
  if kit == "fleet": shutil.copytree(KIT.parent / "remote", at / "kits/remote", symlinks=True)
  if first := not link.is_symlink(): w.real = w.kept("on")["furb"]
  (furb := at / "furb").write_text(f'#!/bin/sh\nexec "{w.real}" "$@"\n')
  furb.chmod(0o755)
  link.unlink(missing_ok=True)
  link.symlink_to(furb)
  if first:
    on.write_text(json.dumps({**w.kept("on"), "furb": str(link)}))
    shutil.rmtree(w.home / "kits/fleet", ignore_errors=True)
  w.until(lambda: (w.home / "remote/kit/door.py").resolve() == (lies / "door.py").resolve(), 15, f"the door does not go over to {name}")

@law(".resolve(True)", ".absolute()", "look.py")
@law('[ -e "$3" ] && ', "", "look.py", MAC)
def follows(w):
  """A newer furb lies in another folder: his devices stay in, and the way begins again from there after its end, once the older one is gone. Who takes furb from this machine ends it"""
  w.pairs()
  newer(w, "one", "remote", "look.py", '("fleet", "remote")', '("remote",)')  # one from before its new name knows no other
  newer(w, "two")
  shutil.rmtree(w.at / "one")
  was = w.page.evaluate("id")
  w.dies()
  w.until(lambda: w.page.evaluate("id") != was, 60, "no new door comes")  # where no launchd is, a view of furb begins it after 20 s
  w.sees("One.")
  w.until(lambda: (w.home / "remote/kit").resolve() == (w.at / "two/kits/fleet").resolve(), 10, "the door stays at its older name")
  w.kill("window")
  shutil.rmtree(w.at / "two"); (w.at / "now").unlink()
  w.dies()  # so nothing of his furb is left to end the job
  w.ends_()

@law("holds(written[0].parent) == began", "stood is None", "door.py")
@law(" or any(one.carries for one in [*links.values()])", "", "door.py")
@law("any(one.carries for", "any(1 for", "door.py")
@law("one.kill(); one.wait()", "0", "door.py")
def lends(w):
  """A request of another computer of his goes on while a newer furb is laid here. A door that holds something else waits for its end, and for no daemon that is only linked"""
  slow = w.home / "ports/slow"
  slow.parent.mkdir(exist_ok=True)
  slow.write_text('#!/bin/sh\nread a; echo up $a; until [ -e "$0.$a" ]; do sleep 0.1; done; echo end $a\n'); slow.chmod(0o755)
  coded, began = lambda words: base64.b64encode(f"{words}\n".encode()).decode(), lambda: (w.home / "remote/lock").stat().st_mtime_ns
  def says(got, words): assert any(coded(words).encode() in row for row in got), f"no {words}: {w.evidence()}"
  def stays(name, *swap):
    got, was = w.gets(f"/link?w={name}", node=MINI), began()
    w.gets(f"/link?w={name}&n=1", f'{{"git":"port slow"}}\n{coded(name)}\n', node=MINI).read()
    says(got, f"up {name}")
    if not swap: w.kill("daemon")
    newer(w, name, *swap)
    time.sleep(1)  # five looks of the door, each of which could end it
    assert began() == was, f"the door began anew under {name}"
    slow.with_name(f"slow.{name}").touch()
    says(got, f"end {name}")
    return was
  newer(w, "one")
  time.sleep(1)
  w.until(w.opens_, 20, "no door of one")
  was = stays("two")
  time.sleep(1)
  assert began() == was, "a door that holds the same began anew"
  idle = w.gets("/link?w=idle", node=MINI)
  stays("three", "fleet", "door.py", "sleep(0.2)", "sleep(0.21)")
  w.until(lambda: began() != was, 15, "the newer door never begins")
  time.sleep(1)
  w.steps(f"holds ! ps -A -o ppid=,state= | grep -q \"^ *$(pgrep -of '{w.home}/remote/kit/[d]oor.py') *Z\"")

@law("by > 0", "by < 0")
@law("if (touch.moved) return", "")
@law("term.textarea.onfocus = ", "")
@law("> 100 && ", "> 0 && ")
@law("term.textarea.onblur = ", "")
@law("pc ? inner", "!pc ? inner")
@law("up() || term.blur()", "up() && term.blur()")
def comes(w):
  """One command lets his phone in with nothing to type, and a picture from it reaches the model. A file that is lost on the way says so. His finger scrolls, and opens no keyboard by it"""
  w.pairs()
  assert w.page.evaluate("term.cols") >= 69, "a phone has 70 columns"
  w.steps("holds $PNG > one.png", "model say('Heard. See https://example.com/x')")
  with w.page.expect_file_chooser() as asked: w.page.get_by_text("+", exact=True).click()
  asked.value.set_files(w.folder / "one.png")
  w.sees("image-1.png")
  w.types("From the phone\r")
  w.sees("Heard.")
  w.steps("holds cat ../m/ask*.json | grep -qE 'n.image [0-9a-f]{64}'", "read From the phone")
  w.page.evaluate("open = () => null")  # as a browser that lets no window open
  w.taps(*w.finds("example.com"))
  assert w.page.wait_for_selector("#link:not([hidden])").get_attribute("href") == "https://example.com/x"
  w.step("model say((chr(10) * 2).join(map(str, range(200, 300))))")
  w.types("More\r")
  w.sees("more lines")
  has = lambda how: w.page.evaluate(how + ", [document.activeElement == term.textarea, document.body.offsetHeight == innerHeight]")
  assert has("short = 300, Object.defineProperty(visualViewport, 'height', { get: () => innerHeight - short }), visualViewport.onresize()") == [True, False], "the keyboard lies over the page"
  w.page.get_by_text("⌨").tap()
  assert has("0") == [False, True], "a keyboard that went still has its room"
  assert has("term.focus()") == [True, False], "the next one lies over the page"
  assert has("short = 68, term.blur()") == [False, False], "the foot of the page lies where nothing is drawn"
  w.page.evaluate("""y = term.textarea.getBoundingClientRect().y + 3; for (const [name, clientY] of [["start", 99], ["move", y], ["end", y]]) screen_.dispatchEvent(Object.assign(new Event("touch" + name, { bubbles: true }), { changedTouches: [{ clientX: 99, clientY }] }))""")
  w.sees("One.")
  assert not w.page.evaluate("document.activeElement == term.textarea"), "it opens the keyboard"
  assert has("short = 0, term.focus()") == [True, True]  # as the back key of Android leaves it, or a keyboard that floats
  w.page.get_by_text("⌨").tap()
  assert w.page.evaluate("(document.activeElement == term.textarea) == pc"), "Android needs a second press, or a keyboard that floats stays"
  w.page.evaluate("n = 0, term.focus(), term.textarea.addEventListener('focus', () => n++)")
  w.taps("term.buffer.active.cursorX", "term.buffer.active.cursorY")
  assert w.page.evaluate("(n > 0) == pc"), "a tap on his line opens no keyboard on Android"
  w.page.route("**/put?**", lambda route: route.abort())
  w.page.evaluate("all = new DataTransfer(); all.items.add(new File([1], 'late.txt')); dispatchEvent(new DragEvent('drop', { dataTransfer: all }))")
  w.page.get_by_text("late.txt did not arrive").wait_for(timeout=60000)

@law("typed = enters(said)", "tells(); typed = enters(said)")
@law("waits = !waits && coming", "waits = 0 && coming")
@law("waits = !waits && coming", "waits = coming")
@law("coming.push(...files); waits = false", "coming.push(...files)")
@law("/  (enter", "/(enter")
@law("Submit) +", "Submit)")
@law("|Submit)", ")")
@law("enters(said) ? 0 : ", "")
@law("got && Date.now() - typed", "0 && typed")
@law("n++ < 9", "n++ < 1")
@law('["", one.name]', '[""]')
def waits(w):
  """While a picture is on its way, also over a cut line, his first enter does not go and says so, and a second one goes without it. One that never comes says so until he presses there"""
  w.pairs()
  w.steps("holds $PNG > one.png", *["model say('To enter the room, press. Heard.')"] * 2, "model await ask(list[typing.Literal['Red', 'Blue']], 'Which ones?', to='@people')")
  way, dead, png, again, lost = [], [], (w.folder / "one.png").read_bytes(), "\nEnter again goes on without it", " did not arrive. Add it again, 16 MB at most"
  bar, key = lambda: w.page.locator("#way").inner_text(), w.page.keyboard
  def says(*coming, then=""):
    text = "\n".join(one + " is on its way" for one in coming) + then
    w.comes(lambda: bar() == text, lambda: f"it says {bar()!r} and not {text!r}")
  adds = lambda name, data=png: w.page.locator("#files").set_input_files({"name": name, "mimeType": "image/png", "buffer": data})
  goes = lambda: (w.comes(lambda: way, "nothing is sent"), way.pop())[1]
  heard = lambda n, said="Heard.": w.comes(lambda: w.shown().count(said) == n, w.shown)
  w.page.route("**/put?**", lambda route: route.abort() if dead else way.append(route))
  adds("one.png")
  says("one.png")
  w.page.evaluate("runs = Date.now; still = runs(); Date.now = () => still")
  w.types("What is this?")
  key.type("\r")
  says("one.png", then=again)
  goes().abort()
  goes().continue_()
  heard(1, "image-1.png")
  says()
  heard(0)
  key.type("\r")
  heard(1)
  w.steps("holds cat ../m/ask*.json | grep -qE 'n.image [0-9a-f]{64}'")
  adds("two.png")
  w.types("Look\r")
  says("two.png", then=again)
  key.type("\r")
  heard(2)
  w.types("And this")
  w.sees("enter send")
  with w.page.expect_response("**/put?**"): goes().continue_()
  w.page.wait_for_timeout(500)
  says("two.png")
  w.page.evaluate("Date.now = runs")
  heard(2, "image-1.png")
  adds("three.png")
  says("three.png")
  w.taps(*w.finds("enter the"))
  w.page.wait_for_timeout(200)
  says("three.png")
  column, foot = w.finds("enter send")
  w.taps(column + len(" enter send"), foot)
  says("three.png", then=again)
  adds("big.mov", bytes(1 << 24))
  says("three.png", then="\nbig.mov" + lost)
  dead.append(goes().abort())
  says(then="three.png" + lost + "\nbig.mov" + lost)
  w.page.evaluate("words = q('way').firstChild")
  key.press("ArrowLeft")
  assert w.page.evaluate("words == q('way').firstChild"), "a key writes them anew"
  w.page.locator("#way").tap()
  says()
  heard(2)
  w.types("\r")
  w.sees("Submit")
  dead.clear()
  adds("five.png")
  says("five.png")
  w.page.mouse.click(*w.point(*w.finds("Submit")))
  says("five.png", then=again)
  w.page.evaluate("all = new DataTransfer(); all.items.add(new File([1], 'image.png')); all.setData('text/plain', 'image.png'); q('term').dispatchEvent(new ClipboardEvent('paste', { clipboardData: all, bubbles: true }))")
  assert "image.png is on its way" in bar(), bar()

@law("setTimeout(() => location.reload(), 3000)", "0")
@law("misses = 0; cut", "cut")
def loads(w):
  """A page that comes without its terminal says so, and comes again by itself. Another app for a moment is no lost line"""
  w.page.route("**/xterm.css", (waits := []).append)
  w.pairs(lambda: (w.page.wait_for_function("performance.getEntriesByName('first-contentful-paint')[0] && lost.innerText.includes('cdn.jsdelivr.net')"), waits[0].abort(), w.page.unroute("**/xterm.css")))
  w.page.route("**/out?*", lambda route: None)
  w.page.evaluate("cut.abort(); setTimeout(() => document.dispatchEvent(new Event('visibilitychange')), 900)")
  w.page.wait_for_timeout(2500)
  assert w.page.inner_text("#lost") == "Connecting"

@law('> one.took.get(page, 0)', "> 0", "door.py")
@law("turn ||= (", "turn = (")
@law("now = field = signs()", "now = signs()")
@law(r'"\x7f".repeat(had.length - n) + ', "")
@law('[...had, ""]', "[...had, 0]")
@law(r"\u036f", r"\u0e39")
@law(r"\u{1f3fb}-\u{1f3ff}", "")
@law('"composition" + what', "what")
@law('type == "keypress" || ', "")
@law(' || e.inputType == "insertFromPaste"', "")
@law("hidden: false, className", "hidden: true, className")
def stays(w):
  """A cut line and a page that opens anew leave him where he was, and each letter comes once, also as a phone writes a better guess over his words"""
  w.pairs()
  lost, key = set(), w.page.keyboard
  def loses(route):
    """The answer to each piece is lost once."""
    if (n := re.search(r"&n=\d+", route.request.url)[0]) in lost: return route.continue_()
    lost.add(n)
    with contextlib.suppress(Error): route.fetch()  # a slow machine loses it too
    route.abort()
  w.page.route("**/in?*", loses)
  w.types("abc def")
  w.sees("abc def")
  w.page.wait_for_function("flight === null && !queue")
  w.page.evaluate("void (line = fetch, fetch = async (to, ...more) => { const got = await line(to, ...more); if (to[0] == 'o') await wait(1500); return got })")  # the new line answers late, while he types
  w.page.evaluate("cut.abort()")
  w.page.locator("#lost").wait_for()
  key.type(" ghi jkl", delay=300)
  w.sees("abc def ghi jkl")
  for now in " one", " one too", " one two👍🏽กิ", " one two👍ก": w.page.evaluate("term.textarea.select()"); key.insert_text(now)  # as iOS dictates
  if not SAFARI: w.context.new_cdp_session(w.page).send("Input.imeSetComposition", {"text": " ni", "selectionStart": 3, "selectionEnd": 3}); key.insert_text(" nin")  # as Android
  w.page.evaluate("""const field = term.textarea, was = field.value, comes = (what, value = field.value, inputType) => Object.assign(field, { value }).dispatchEvent(new InputEvent(what, { inputType, bubbles: true }))
    comes("beforeinput"); comes("beforeinput", was + " teh"); comes("input"); comes("input", was + " The")  // as a Mac corrects a word and its capital in one go
    comes("input", "glued", "insertFromPaste")""")  # xterm sent it
  w.page.evaluate("new Promise(go => term.write('\\x1b[=0u', go))"); key.type(" end")  # as after a reset
  w.sees(said := f"jkl one two👍ก{' nin' * (not SAFARI)} The end")
  w.strikes("-STOP")
  w.page.reload()
  w.page.wait_for_timeout(500)
  w.strikes("-CONT")
  w.sees(said)
  assert len(lost) > 1 and w.shown().count("abc") == 1, w.shown()

@law("if not may(one.device) or ", "if ", "door.py")
@law('elif kept(f"devices/{self.node.id}").get("removed"):', "elif 0:", "door.py")
@law("if (no?.big) why = no", "")
@law("if at not in self.had", "if 0", "window.py")
def ends(w):
  """A phone shows where he adds it once it is in. One press removes it with what it had open, which reads why, and one more press lets it in again"""
  w.steps("press Add a phone", "see Point its camera at the code")
  w.pairs()
  w.steps("see pixel", "see connected", "press pixel", "see Your phones", "type pixel", "see open now", "key delete")
  w.page.get_by_text("This device was removed on box").wait_for()
  w.steps("see pixel", "see removed")
  w.until(lambda: not w.kept("open")["here"], 5, "its window is open")
  w.step("key enter")
  w.comes(lambda: w.page.locator("#lost").is_hidden(), "it does not come back")
  w.sees("One.")
  w.steps("key esc", "type /fleet off", "key enter", "see turn it on")
  w.ends_()
  w.page.get_by_text("Tailscale on here").wait_for()

@law("page = Server(now[0])", 'page = Server("::")', "door.py")
@law('if one["User"] == site.owner and', "if", "door.py")
@law(' and not one.get("Tags")', "", "door.py")
@law(' and one["StableID"] != site.id', "", "door.py")
@law('head.get("Host") == site.url[8:] and ', "", "door.py")
@law('head.get("Origin", site.url) == site.url and ', "", "door.py")
@law('head.get("Sec-Fetch-Site", "none") in ("none", "same-origin")', "1", "door.py")
@law('windows.get(self.said.get("w"))\n    return one if one and one.device == self.node.id', 'windows.get(self.said.get("w"))\n    return one if one', "door.py")
def closed(w):
  """A friend, a server with a tag, a program of this machine and another site get nothing, one device of his no window of another, and no port is open to the house or the world"""
  his = lambda **more: {"StableID": "ndesk", "ComputedName": "desk", "User": 1, **more}
  for path in "/", "/icon.png", "/asked", "/now": assert w.asks_(path, node=his()) in (200, 404), path
  for bad in {"User": 2}, {"Tags": ["tag:ci"]}, {"StableID": "nbox"}:
    for path in "/", "/icon.png", "/now", "/link?w=1", "/out?at=0&size=70x50": assert w.asks_(path, node=his(**bad)) == 403, (bad, path)
  for bad in {"Host": f"evil.com:{w.port}"}, {"Origin": "https://evil.com"}, {"Origin": "null"}, {"Sec_Fetch_Site": "cross-site"}, {"Sec_Fetch_Site": "same-site"}: assert w.asks_("/now", **bad) == 403, bad
  assert w.asks_("/", Sec_Fetch_Site="cross-site") == 200, "a link to furb does not open it"
  one = w.gets("/out?at=0&size=70x50").getheader("X-Window")
  assert w.asks_(f"/in?w={one}&page=a&n=1&size=70x50", "x") == 204 and w.asks_(f"/in?w={one}&page=b&n=1&size=70x50", "x", node=his()) == 410
  assert w.asks_("/join", "{}") == 426, "a furb of before is not told to update"
  with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as out: out.connect(("192.0.2.1", 9)); house = out.getsockname()[0]
  with contextlib.suppress(OSError): socket.create_connection((house, w.port), 3).close(); raise SystemExit(f"somebody listens at {house}")

@law('"ProcessType": "Interactive", ', "", "look.py", MAC)
@law("[ -e {on} ] && [ -e {door} ] && ", "", "look.py", not MAC)
@law('b"bootout" not in', 'b"" not in', "door.py", MAC)
@law("if not handed() if", "if 0 if", "door.py", not MAC)
@law(' if (KEPT.parent / "lock").exists() else []', "", "door.py")
def gone(w):
  """The way in that an older furb began is taken over by what holds it now: no Mac holds it back, and Linux begins it again. Who deletes his furb ends its way in with it: nothing of it runs on, and nothing begins it again"""
  w.kill("window")  # one that stands, here or for a phone, begins furb again
  if MAC:
    agent, job = next((w.at / "u/Library/LaunchAgents").iterdir()), lambda: subprocess.run(["cat", w.at / "job"], capture_output=True, text=True).stdout
    was = job()
    agent.write_bytes(agent.read_bytes().replace(b"bootout", b""))
    w.dies()
    w.until(lambda: job() not in ("", was), 20, "the way in of an older furb stays held back")
  else:
    def ends():  # a look that was on its way can begin it once more
      subprocess.run(["pkill", "-f", f"{w.at}/systemctl"])
      w.dies()
      return not w.left(f"{w.at}/systemctl")
    try: w.until(ends, 10, "what held the way in does not end")
    except Red as no: raise Red(f"{no}: {[row[:400] for row in w.left(str(w.at))]}")
    (w.home / "remote/unit").write_text('"older"')
    subprocess.Popen([w.home / "remote/begin"], stdin=-3, stdout=-3, stderr=-3, start_new_session=True)
    w.until(lambda: any("systemctl --user restart" in row for row in w.left(f"{w.at}/systemctl")), 15, "nothing begins the way in again over an older one")
  asked = lambda: w.opens_() and not [row for row in w.left("furb sessions --json") if str(w.at) in row]
  w.until(asked, 30, "the way in does not stand again")
  (w.home / "lock").unlink()  # it goes file by file, while another computer asks what runs here
  w.until(asked, 30, "the way in does not answer")
  assert not (w.home / "lock").exists(), "a home that is being deleted comes back"
  w.until(lambda: shutil.rmtree(w.home, ignore_errors=True) or not w.home.exists(), 5, "his furb is not deleted")
  w.dies()
  with contextlib.suppress(Red): w.ends_(str(w.at))
  time.sleep(2)
  assert not (stands_ := [*w.left(str(w.at)), *w.home.rglob("*")]) and not w.home.exists(), stands_[:20]

@law("if not (said.exists() and ", "if not (0 and ", "door.py")
@law('(KEPT / "on").unlink(missing_ok=True)  # so', "0  # so", "door.py")
@law('[ -e "$0" ] && ', "", "look.py", MAC)
@law("(sessions, ()), ", "", "door.py")
def off(w):
  """After a restart of this machine furb runs again with no window open. Who turns this kit off ends the way in with it"""
  w.kill("window"); w.kill("link"); w.dies()
  w.until(w.serves, 20, "furb waits until somebody asks for it")
  w.step("set kits.fleet.on false")
  w.ends_()

@law("(one.device, one.page) == (device, page)", "one.page == page", "door.py")
@law('if "had no end" in why', "if 0", "window.py")
def both(w):
  """His phone and another machine have one session open at once: both write in it, and the one whose line broke lacks nothing"""
  here = lambda: w.kept("open")["here"]
  w.pairs()
  phone, desk = w.page, w.context.browser.new_context(**w.comes_by("ndesk", "desk"), viewport={"width": 1200, "height": 800}, has_touch=True).new_page()
  phone.route("**/*", lambda route: route.abort())
  phone.evaluate("cut.abort()")
  w.until(lambda: not here(), 20, "the door does not see that the phone is away")
  def says(page, words, answer):
    w.page = page
    w.step(f"model say('{answer}')")
    w.types(words + "\r")
    w.sees(answer)
  w.page = desk
  w.pairs()
  says(desk, "From the desk", "Heard the desk.")
  phone.unroute("**/*")
  w.page = phone
  for words in "From the desk", "Heard the desk.": w.sees(words, 30)
  says(phone, "From the phone", "Heard the phone.")
  w.page = desk
  for words in "From the phone", "Heard the phone.": w.sees(words)
  w.until(lambda: len(here()) == 2, 10, "one of both lost its window")

@law(").matches && term.focus()", ").matches && 0")
@law("kittyKeyboard: true", "kittyKeyboard: false")
@law("term.loadAddon(new Unicode", "0 && term.loadAddon(new Unicode")
@law(".catch(() => shows(", ".catch(() => 0 && shows(")
@law("osc(8,", "osc(88,")
@law(").opener = null", ")")
@law("if (held)", "if (0)")
@law("F5|R", "F5")
@law("[0] + one.title", "[0]", "door.py")
@law("key = code", "code")
def desk(w):
  """A browser of a computer does what a terminal does: shift+enter begins a line, an emoji stands whole, a drag copies, a link opens and gets no way back. ctrl+W alone asks first, and a load loses nothing"""
  w.context = w.context.browser.new_context(**w.comes_by("ndesk", "desk"), viewport={"width": 1500, "height": 900})
  w.page = w.context.new_page()
  js, key, mouse = w.page.evaluate, w.page.keyboard, w.page.mouse
  w.page.add_init_script("copied = []; refuses = 0; Object.defineProperty(navigator, 'platform', { value: 'Win32' }); navigator.clipboard.writeText = async said => { if (refuses) throw refuses = 0; copied.push(said) }")
  w.pairs()
  def drags(words, by=0):
    column, row = w.finds(words)
    mouse.move(*w.point(column, row)); mouse.down(); mouse.move(*w.point(column + by, row)); mouse.up()
  w.step(f"model rename('desk'); say('Signs \U0001f469\u200d\U0001f4bb end https://mini.ts.net:{w.port}/')")
  key.type("First"); key.press("Shift+Enter"); key.type("second"); key.press("Enter")
  w.sees("end http")
  assert re.search(r"First *\n\W*second", w.shown())
  column, row = w.finds("\U0001f469")
  assert js(f"term.select({column}, {row}, 1) || term.getSelection()") == "\U0001f469\u200d\U0001f4bb"
  drags("Signs", 4)
  w.comes(lambda: js("copied") == ["Signs"], "no copy")
  js("refuses = 1")
  drags("Signs", 3)
  w.comes(lambda: js("link.textContent") == "Press to copy", "nothing to press")
  mouse.click(*js("[link.offsetLeft + 9, link.offsetTop + 9]"))  # a locator's click once stood still for 2 minutes in a Chrome on a Mac at GitHub
  key.type("Third")
  w.sees("Third")
  assert js("copied") == ["Signs", "Sign"]
  asked = []
  w.page.on("dialog", lambda one: (asked.append(one.type), one.dismiss()))
  with w.context.expect_page() as there: drags("http")
  assert there.value.evaluate("[opener, document.referrer]") == [None, ""]
  for one in ("Control", "Shift", "R"): key.down(one)
  w.page.reload()
  w.sees("Third")
  assert w.page.title() == "desk · furb"
  assert js("term.textarea.dispatchEvent(new KeyboardEvent('keydown', { key: '\u043c', code: 'KeyV', ctrlKey: true, cancelable: true }))")  # a Russian ctrl+V
  js("term.focus()"); key.up("R"); key.up("Shift")
  w.page.close(run_before_unload=True)
  w.page.get_by_text("Installed as an app").wait_for()
  with w.page.expect_event("close"): w.page.close(run_before_unload=True)
  assert asked == ["beforeunload"]

@law('"needs": "get"', '"needs": "open"', "look.py")
@law('.get("AuthURL")', '.get("none")', "look.py")
@law("here.waits and s and", "0 and", "window.py")
@law("def tailscale()", "@lambda f: lambda at=f(): at\ndef tailscale()", "way.py")
@law('if not now.get("CertDomains")', "if 0", "look.py")
@law("if re.search('\"ShieldsUp", "if 0 and re.search('\"ShieldsUp", "look.py")
@law('"needs": "wall"', '"needs": "shields"', "look.py", MAC)
@law("if got.returncode: raise", "if 0: raise", "door.py")
@law('except OSError as x: raise Shut(f"Set', 'except OSError as x: return print(f"Set', "door.py")
@law('(puts("open", {"why"', '(0 and puts("open", {"why"', "door.py")
def lacks(w):
  """What Tailscale or this machine still wants stands there with the press that does it, and the way in opens by itself once he did that"""
  own, on, bin_ = w.at / "tailscale", w.home / "remote/on", w.home / "remote/bin"
  def has(old, new): own.write_text(TAILSCALE.replace(old, new))
  own.unlink()  # play() lets its door look here alone, never for the Tailscale of who plays
  (ways := w.home / "ways").mkdir(exist_ok=True); (ways / "mini").touch()
  w.dies()
  w.steps("see/60 Install Tailscale", "see/90 Your computers")
  own.write_text("""#!/bin/sh\ncase $1 in status) [ -e "$0.up" ] && a=https://login.tailscale.com/a/x; echo '{"BackendState": "NeedsLogin", "AuthURL": "'$a'"}';; *) sleep 6; touch "$0.up"; sleep 9;; esac\n"""); own.chmod(0o755)
  w.steps("see/20 Connect Tailscale", "key enter", "see waiting for Tailscale", "holds/20 grep login.tailscale.com/a/x ../opened", "window 1")
  has('"CertDomains": ["x"], ', "")
  w.steps("see/20 Turn on HTTPS in Tailscale", "key enter", "holds/20 grep login.tailscale.com/admin/dns ../opened", "window 1")
  has("  cert)", """  debug) [ -e "$0.let" ] || echo '{"ShieldsUp": true}';;\n  set) touch "$0.let";;\n  cert)""")
  w.steps("see/20 Let your devices in", "key enter", "see/20 https://box.ts.net:")
  if MAC:
    (wall := w.at / "wall").write_text("#!/bin/sh\necho Firewall is set to block all non-essential incoming connections"); wall.chmod(0o755)
    w.dies()
    w.step("see/40 Open your firewall settings")
    wall.unlink()
    w.step("see/40 https://box.ts.net:")
  has("  cert)", "  cert) echo cert access denied >&2; exit 1;;\n  no)")
  w.dies()
  w.step("see/40 cert access denied")
  has("", "")
  w.step("see/20 https://box.ts.net:")
  takes = lambda port: on.write_text(json.dumps({**w.kept("on"), "port": port}))
  with socket.socket(socket.AF_INET6) as other:
    other.bind(("::1", 0)); other.listen()
    takes(other.getsockname()[1])
    w.step("see/20 Address already in use")
  w.step("see/20 https://box.ts.net:")
  shutil.rmtree(bin_); bin_.touch()  # so it falls at its start
  takes(w.port)
  w.step("see/40 The page for your devices fell: [Errno 17] File exists")

@law("one.at - at):], one.at", "one.at - at) :][:9], one.at", "door.py")
def app(w):
  """An app gets the parts of furb, and a file that furb opened but no other one. A cut line and a lost answer cost it nothing, and one that lost all gets it anew"""
  parts, held, n = {}, {"at": 0}, 0
  asks = w.gets
  def says(*event):
    nonlocal n
    n += 1
    for _ in range(2): assert asks(f"/in?w={held['w']}&page=app&n={n}", json.dumps(event) + "\n").status == 204  # the first answer is lost
  def opens(**more):
    held["out"] = out = asks(f"/out?as=page&at={held['at']}" + "".join(f"&{name}={said}" for name, said in more.items()))
    held.update(w=out.getheader("X-Window"), at=int(out.getheader("X-At")))
  def until(holds):
    end = time.time() + 20
    while time.time() < end and (line := held["out"].readline()):
      held["at"] += len(line)
      one = json.loads(line) if line.strip() else {}
      if isinstance(one.get("act"), dict): parts.update(one["act"].get("parts", {}))
      if holds(one): return one
    raise SystemExit(f"it stays at {json.dumps(parts)[:3000]}")
  talk = lambda: json.dumps([parts.get(f"row {key}") for key in parts.get("talk", {}).get("rows", [])])
  writes = lambda text: lambda _: parts.get("draft", {}).get("text") == text
  opens()
  until(lambda _: "One." in talk())
  says("draft", "From the app", 12, 1)
  until(writes("From the app"))
  held["out"].close()
  says("draft", "From the app and on", 19, 2)
  opens(w=held["w"])
  until(writes("From the app and on"))
  held["out"].close(); parts.clear(); held["at"] = 0
  since = time.time(); opens(w=held["w"]); until(lambda _: True)
  assert time.time() - since < 4
  says("lacks")
  until(lambda _: "One." in talk() and writes("From the app and on")(_))
  file = f"{w.home}/furb.toml"
  brings = lambda: asks(f"/file?w={held['w']}&at={file}").read()
  assert not brings()
  subprocess.run(["curl", "-s", "--data-raw", file, f"http://127.0.0.1:{w.kept('open')['near']}/?w={held['w']}"])
  assert until(lambda one: "opens" in one)["opens"] == file and b"kits.fleet" in brings()
  was = parts["head"]["id"]
  w.step("$ furb begin newer && furb run newer 'say(2)'")
  w.strikes("-9")
  parts.clear(); held["at"] = 0
  opens(s=was)
  until(lambda _: parts.get("head", {}).get("id"))
  assert parts["head"]["id"] == was, parts["head"]

@law("Restart=on-failure\\n", "", "look.py", not MAC)
@law("RestartForceExitStatus=SIGTERM", "RestartForceExitStatus=", "look.py", not MAC)
@law("notices.calling.acquire()", "0", "door.py")
@law("executable, points()", "executable, points()[0]", "door.py")
@law("min(2 *", "min(30 *", "notices.py")
@law("; continue", "", "notices.py")
@law('.get("to") == to:', '.get("to") == 0:', "door.py")
@law(' if id not in seen and (not here or now - asked[tag]["at"] > 60)', "", "notices.py")
def calls(w):
  """A question calls his locked phone within seconds with its answers, once, also after a restart, one in the middle of a call too, and with no window open, and not while he looks at furb. One press opens it, and one that waits no more goes from the phone"""
  os.environ["FURB_HOME"] = str(w.home)
  sys.path.insert(0, str(KIT))
  import notices as n
  own, auth, came, no = n.key(), os.urandom(16), [], []
  mine, on = n.point(n.times(own)), w.home / "remote/on"
  class Service(http.server.BaseHTTPRequestHandler):
    """That of the phone, which alone can read what comes."""
    log_message = lambda *_: None
    def do_POST(self):
      data = self.rfile.read(int(self.headers["Content-Length"]))
      if len(came) == 2 and len(no) < 2: no.append(time.time()); return self.send_error(503)
      came.append(json.loads(n.seals(data[86:-16], data[:16], data[21:86], mine, auth, own, data[21:86])[:-17]))
      if len(came) == 3: no.append(time.time()); on.write_text(on.read_text()[:-1] + ', "new": 1}'); time.sleep(1)  # the door begins anew
      self.send_response(201); self.end_headers()
  service = http.server.socketserver.TCPServer(("127.0.0.1", 0), Service)  # HTTPServer waits 35 s for DNS on a Mac at GitHub
  threading.Thread(target=service.serve_forever, daemon=True).start()
  to = {"endpoint": "http://%s:%s/x" % service.server_address, "keys": {"p256dh": n.b64(mine), "auth": n.b64(auth)}}
  w.context.add_init_script(f"Notification.requestPermission = async () => 'granted'; PushManager.prototype.subscribe = async () => ({json.dumps(to)})")
  notes = lambda: [one["notification"] for one in came]
  told = lambda: [(one["title"].split()[0], one["silent"]) for one in notes()]
  comes = lambda what, seconds: w.until(lambda: told()[-1:] == [what], seconds, f"{what} does not come: {told()}")
  asks = lambda name: w.step(f"""$ furb begin {name}; furb run {name} 'x = ask(typing.Literal["Red", "Blue"], "Paint the **{name}**?", "@people")'""")
  def knows(id, device, **more):
    for name, said in ("devices", device), ("notices", {"to": to, **more}): (w.home / "remote" / name / id).write_text(json.dumps(said))
  w.pairs()
  knows("older", {"name": "phone"}, told={})  # by a door of before
  w.page.get_by_text("🔔").click()
  comes(("Notices", False), 10)
  assert not (w.home / "remote/devices/older").exists(), "the phone stands there twice, and is called twice"
  knows("ngone", {"name": "gone", "removed": True})
  asks("door")
  time.sleep(6)
  assert len(came) == 1, f"it calls while he looks: {told()}"
  w.kill("window")
  w.page.route("**/*", lambda route: route.abort())
  w.page.evaluate("cut.abort()")
  comes(("door", False), 45)  # and not after the minute of one who looks
  assert notes()[-1]["body"] == "Paint the door?\n• Red\n• Blue", came[-1]
  w.step(f"holds grep -rq --exclude='*.*' door {w.home}/remote/notices")  # a door that dies before calls twice, also while it writes that
  w.dies("-15")  # launchd or systemd alone begins it again
  w.kill("daemon")
  asks("wall")
  comes(("wall", False), 40)
  assert no[2] - no[0] < 20, f"a refusal holds it back: {no}"
  w.step("$ furb run door 'x.cancel()'")
  comes(("door", True), 10)
  assert told() == [("Notices", False), ("door", False), ("wall", False), ("door", True)], told()
  assert "execv" not in (said := (w.home / "remote/faults").read_text()), said
  w.page.unroute("**/*")
  site = w.site
  w.context.grant_permissions(["notifications"], origin=site)
  with w.page.expect_response("**/asked"): w.page.goto(f"{site}/{notes()[2]['navigate'].rpartition('/')[2]}")  # it clears once as it opens
  w.sees("Paint the wall?")
  line, ids = w.context.new_cdp_session(w.page), []
  line.on("ServiceWorker.workerRegistrationUpdated", lambda told: ids.extend(one["registrationId"] for one in told["registrations"]))
  line.send("ServiceWorker.enable")
  w.comes(lambda: ids, "the page has no worker")
  shown = lambda: w.page.evaluate("worker.then(one => one.getNotifications()).then(all => all.map(one => one.tag))")
  worker = w.context.service_workers[0]
  worker.evaluate("() => { const shows = registration.showNotification.bind(registration); self.told = 0; registration.showNotification = async (...one) => { await shows(...one); told++ } }")
  for one in came[1:]:
    line.send("ServiceWorker.deliverPushMessage", {"origin": site, "registrationId": ids[-1], "data": json.dumps(one)})
    if MAC: w.page.wait_for_timeout(2000)  # macOS shows it later than Chrome says, and Chrome forgets one that is asked for before
  w.until(lambda: worker.evaluate("told") == 3, 10, "the worker does not show all three")
  w.until(lambda: sorted(shown()) == sorted(one["tag"] for one in notes()[2:]), 10, lambda: f"not those that wait: {shown()} of {came[1:]}")
  w.page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
  w.until(lambda: shown() == [notes()[2]["tag"]], 10, lambda: f"what waits no more stays: {shown()}")

@law("ear && (enters(said) ||", "ear && (0 ||")
@law("⌃)space +dictates", "⌃)space +writes")
@law("1, 1, 16000", "1, 1, 8000")
@law("e.timeStamp)", "Date.now())", here=not SAFARI)
@law('new := name == "paste" and ', "new := 0 and ", "window.py")
@law('"strikes", "kit_list"', '"strikes"', "window.py")
def speaks(w):
  """🎤 on his phone hears him there, a second press or enter ends it, esc drops it, and the kit dictation gets the sound. No press there opens the microphone of his machine. Without that kit he reads what to install, and what he said comes with it"""
  w.page.add_init_script("""Object.defineProperty(navigator, "mediaDevices", { value: { async getUserMedia() {
    if (window.no) throw new DOMException("", "NotAllowedError")
    const out = new AudioContext(), to = out.createMediaStreamDestination(), one = out.createOscillator()
    one.connect(to); one.start(); return to.stream } } })""")  # 440 Hz
  w.pairs()
  mic, bar, runs, says = w.page.get_by_text("🎤", exact=True), lambda: w.page.locator("#way").inner_text(), lambda: re.search("🔴 0:(?!00)", bar()), lambda what: w.page.evaluate("said => types(said)", what)
  for _ in range(2):
    mic.tap()
    _ or w.comes(runs, bar)
  w.sees("/install dictation")
  (kit := w.home / "kits/dictation").mkdir(parents=True)
  (kit / "kit.toml").write_text('title = "Dictation"\nabout = "It writes."\n')
  (kit / "window.py").write_text('@command\ndef dictate(words=""): one("Input").type("type", f"heard {words} ")\n@draws("hints")\ndef _(below): return [("ctrl+space", "dictates", "dictate"), *below()]\n')
  w.comes(lambda: w.shown().count("heard ") == 1, w.shown)
  w.sees("space dictates")
  for n, begins, ends in (2, lambda: w.taps(*w.finds("space dictates")), lambda: w.taps(*w.finds("enter send"))), (3, mic.tap, lambda: (mic.tap(), says("\r"))):
    begins()
    w.comes(runs, bar)
    says("so ")
    w.sees("enter send")
    n == 2 and not SAFARI and w.page.evaluate("q('term').addEventListener('touchstart', () => { for (const end = Date.now() + 700; Date.now() < end;); }, { capture: true, once: true })")  # a page at work hears the end of a tap late. In Safari the finger of this play waits for the page
    ends()
    w.comes(lambda: w.shown().count("heard ") == n, w.shown)
  row = array.array("h", pathlib.Path(re.search(r"/\S+/voice\.pcm", w.shown())[0]).read_bytes())
  assert len(row) > 14000 and 0.05 < 2 * sum(a < 0 <= b for a, b in zip(row, row[1:])) / len(row) < 0.06, f"no second of 440 Hz: {len(row)}"
  says("\0")
  w.comes(lambda: "🔴" in bar(), bar)
  says("\x1b")
  w.comes(lambda: not bar(), bar)
  w.page.wait_for_timeout(1000)
  assert w.shown().count("heard ") == 3 and "enter send" in w.shown(), w.shown()
  w.page.evaluate("no = 1")
  mic.tap()
  w.page.get_by_text("Allow the microphone").wait_for()

def stands(*_): raise Red("it stands still")
@contextlib.contextmanager
def beside(w):
  """Another computer of his, mini, whose door runs here too."""
  home, env = w.at / "mini", {**w.env, "FURB_HOME": str(w.at / "mini"), "PATH": f"{w.at}:{w.env['PATH']}", "FURB": w.kept("on")["furb"]}
  for name in "devices", "machines": (home / "remote" / name).mkdir(parents=True)
  (home / "kits").mkdir()
  with socket.socket() as free: free.bind(("127.0.0.1", 0)); port = free.getsockname()[1]
  (w.at / "usual").write_text(str(port))  # only mini has it
  (home / "kits/fleet").symlink_to(w.kit)
  (home / "remote/on").write_text(json.dumps({"port": port, "furb": env["FURB"]}))
  runs = lambda said: subprocess.run([sys.executable, "-B", "-c", "import json, look; " + said], env=env, cwd=w.kit, capture_output=True, text=True, timeout=60)
  runs("look.puts('unit', look.unit())")  # so no systemd takes this door over
  subprocess.run([env["FURB"], "begin", "Compiler"], env=env, cwd=w.folder, check=True, stdout=-3)
  def network(online="true"):
    own = w.at / "tailscale.new"
    own.write_text(TAILSCALE.replace("status) echo", """status) [ $own = box ] && it=mini to=127.0.0.1 || { it=box to=192.0.2.7; }; echo""").replace('"Peer": {', '"Peer": {"x": {"ID": "nold", "DNSName": "old.ts.net.", "UserID": 1, "OS": "macOS", "Online": false, "TailscaleIPs": ["127.0.0.1"]}, "o": {"ID": "n\'$it\'", "DNSName": "\'$it\'.ts.net.", "UserID": 1, "OS": "linux", "Online": ' + online + ', "TailscaleIPs": ["\'$to\'"]}, ').replace("from=pixel", "from=mini"))
    own.chmod(0o755)
    own.replace(w.at / "tailscale")
  sees = lambda: (json.loads(runs("print(json.dumps(look.fleet()))").stdout or "[]") or [{}])[0]
  network()
  with subprocess.Popen([sys.executable, "-B", str(w.kit / "door.py")], env=env, stderr=-3) as door, contextlib.ExitStack() as last:
    last.callback(door.kill)
    w.steps("send /sessions", "see/60 Compiler")
    if not (home / "ways/box").is_symlink(): raise Red("who was asked by another computer has no way to it yet")
    w.until(lambda: sees().get("known"), 30, sees)
    yield home, env, runs, network, sees, door, last

@law("if not NAME.fullmatch(name): return {}", "", "shares.py")
@law("OWN.fullmatch(key) or", "", "shares.py")
@law("or any(f", "or 0 and any(f", "shares.py")
@law("if RUNS.search", "if 0 and RUNS.search", "shares.py")
@law("; (new / to).chmod(mode)", "", "shares.py")
@law(' or one[1] and (KITS / name / ".git").exists()', "", "shares.py")
@law("and not kit(key)]", 'and key.count(".") != 1]', "shares.py")
@law("fromkeys(gone if", "fromkeys(() if", "shares.py")
@law('if one["file"] else None', "", "shares.py")
@law("> (had[0]", "> (0 * had[0]", "shares.py")
def settings(w):
  """What he changes in his settings on one computer holds on his others, the newer of two changes also behind a time apart, and a kit that he made comes with its files. What he keeps for one computer alone stays there, as does each account, key, folder and port"""
  with beside(w) as (home, _, runs, network, *_):
    (home / "furb.toml").touch()
    def holds(at, one): w.until(lambda: one in (at / "furb.toml").read_text(), 90, lambda: f"{one}: {(at / 'furb.toml').read_text()} {[(up / 'remote/shared').read_text() for up in (home, w.home) if (up / 'remote/shared').exists()]}")
    def adds(at, text): (new := at / "new.toml").write_text(text + "\n" + (at / "furb.toml").read_text()); new.replace(at / "furb.toml")
    adds(w.home, "quiet = 777\nmemory = 41\noutside = []\nmachines = []\nkits.providers.accounts = []")
    holds(home, "quiet = 777")
    (kit := home / "kits/hey").mkdir()
    (kit / "kit.toml").write_text('about = "It"\n[settings.word]\ntype = "text"\ndefault = ""\nabout = "It"\n[settings.servers]\ntype = "table"\ndefault = {}\nabout = "It"'); (kit / "go").write_text("#!/bin/sh"); (kit / "go").chmod(0o755)
    for one in kit, *kit.iterdir(): os.utime(one, (1, 1))
    adds(home, 'kits.hey.on = true\nkits.hey.word = "hi"\nkits.fleet.alone = ["edge"]\nkits.hey.servers.a.env.K = "x"')
    holds(w.home, 'word = "hi"'); holds(w.home, "on = true")
    if not os.access(w.home / "kits/hey/go", os.X_OK): raise Red("a program of a kit came as none")
    text = (w.home / "furb.toml").read_text()
    (w.home / "furb.toml").write_text(text.replace("quiet = 777", "edge = false\nmotion = false"))
    holds(home, "motion = false")
    w.until(lambda: "quiet" not in (home / "furb.toml").read_text(), 20, "a line that he took away stays there")
    if re.search("memory|outside|machines|accounts|port|edge = ", said := (home / "furb.toml").read_text()): raise Red(f"what belongs to one computer alone went to another: {said}")
    if "servers" in (w.home / "furb.toml").read_text(): raise Red("a server went to another computer with its keys")
    if (got := runs("from way import Door; print(Door(**look.kept('machines/box')).asks('/kit?name=..').read().decode()[:99])")).stdout != "{}\n": raise Red(f"a name that is no kit gives files of the home: {got.stdout[:99]} {got.stderr[-300:]}")
    (w.home / "kits/hey/.git").mkdir(); (kit / "go").write_text("new")
    for one in kit, *kit.iterdir(): os.utime(one, (2, 2))
    shutil.copytree(kit, home / "kits/joe")
    adds(home, "agents.most = 3")
    holds(w.home, "most = 3")
    w.until((w.home / "kits/joe/go").exists, 90, "a second kit does not come")
    if (w.home / "kits/hey/go").read_text() == "new": raise Red("a clone in which he works was written over")
    shutil.rmtree(kit)
    w.until(lambda: not (w.home / "kits/hey").exists(), 90, "a kit that he took away stays there")
    network("false")
    adds(w.home, "quiet = 1")
    w.until(lambda: '"quiet": [' in (said := (w.home / "remote/shared").read_text()) and json.loads(said)["quiet"][1] == 1, 20, "a change is not seen while the other is away")
    adds(home, "quiet = 2")
    time.sleep(3)
    if "quiet = 1" not in (w.home / "furb.toml").read_text(): raise Red("it asks a computer that is away")
    network()
    holds(w.home, "quiet = 2"); holds(home, "quiet = 2")

@law("every=every, to=lives_here())", "every=every)", "window.py")
@law("  over.set()", "  os._exit(0)", "way.py")
@law("Shut(OFF) if", "x if", "way.py")
@law('(now or status()).get("TUN", True)', "1", "way.py")
@law('if got.get("TUN", True) else "127.0.0.1"', 'if 1 else ""', "door.py")
@law("may(one.device) or one.terminate()", "0", "door.py")
@law("self.says(502)", "self.says(404)", "door.py")
@law('"removed"]: return said', '"removed"]: pass', "look.py")
@law("opens(to.", "0 and opens(to.", "door.py")
@law('now.get("BackendState") != "Running":\n    why', '0:\n    why', "look.py")
@law("?port=", "?no=", "look.py")
@law('if "seen" in m', "if m", "window.py")
@law('(now.get("Peer") or {}).values() if label', 'now["Peer"].values() if label', "way.py")
@law('{"computer": kept', '{"no": kept', "look.py")
@law('("[!.]*") if (WAYS / at.name).exists()]', '("[!.]*") if 0]', "look.py")
@law("if door.line else", "if 0 else", "look.py")
@law('m["machine"]) for m in others()]', 'm["machine"]) for m in ()]', "window.py")
@law("; os.utime(KEPT / file)", "", "look.py")
def fleet(w):
  """Another computer of his is there with nothing to type, both ways. Its sessions stand in his list, he begins and ends one there and comes back, one that sleeps, does not answer or has no furb says so, and one that he removes stays away until he lets it in again"""
  with beside(w) as (home, env, runs, network, sees, door, last):
    w.steps("key esc", "send /onboard", "see/20 Start working", "press Fleet", "see/20 While mini answers", "see This computer", "press Add a computer", "see/10 Type /fleet in furb there", "key esc", "see/10 Your phones", "press Add a phone", "see/10 Point its camera at the code", "key esc", "see/20 Your phones", "key esc", "see/10 1 other device connected", "key esc")  # he sees both at work before he goes on
    asks = lambda: subprocess.run([w.home / "ways/mini"], env=w.env | {"PATH": env["PATH"]}, stdin=-3, stdout=-1, stderr=-2, timeout=60)  # as git, which says all and then reads
    got = asks()
    if got.returncode or b'{"hello"' not in got.stdout: raise Red(f"the end of what he says ends the answer too: {got}")
    far = 'mkdir ../app; cd ../app; git init -q .; echo open > new.txt; $FURB begin lead; $FURB run lead "print(await bash_at(\'mini\', \'cat new.txt; pwd\'))"'
    got = subprocess.run(["sh", "-c", far], env={**w.env, "FURB": env["FURB"]}, cwd=w.folder, capture_output=True, text=True, timeout=120)
    if not re.search("open\n.*/tree/app", got.stdout): raise Red(f"no file of here reaches a command there: {got}")
    w.steps("key esc", "size 60x46", "send /new", "see/20 this ma", "press this ma", "see/20 Start on", "press mini", "see/30 mini ▾", "size 120x40")
    there = lambda: [(one["name"], one["folder"]) for one in json.loads(subprocess.run([env["FURB"], "sessions", "--json"], env=env, capture_output=True, text=True).stdout)]
    w.steps("wait 2", "key ctrl+b", "see/20 + New", "type /new @", "see your other machine", "key ctrl+u", "send /fleet", "see/20 Your computers", "type mini", "see 1 found", "key enter", "see/30 u ▾", "key ctrl+b", "see/20 Back to your own", "press Back to your own", "see/30 open furb there", "key esc", "key esc", "see/30 mini ▾")
    w.until(lambda: [bool(re.search(rf"/trees/\w+/{w.folder.name}-\d+$", at)) for name, at in there() if name == "main"] == [True], 20, there)  # a folder of its own of the project there
    w.until(lambda: not any("furb --at mini " in row for row in w.left("furb --at mini ")), 20, "the window there goes on below his own")
    w.steps("send /remote", "see/20 mini ", "type old", "see asleep", *["key esc"] * 3, "send /sessions", "see/20 Compiler", "type Compiler", "see 1 found", "press pause", "see/20 paused", "press go on", "gone/20 paused", "press archive")
    w.until(lambda: "Compiler" not in str(there()), 20, "the session there goes on")
    w.steps(*["key esc"] * 4)
    link = subprocess.Popen([home / "ways/box"], env=env, stdin=-1, stdout=-3, stderr=-3)
    last.callback(link.kill)
    w.steps("send /fleet", "see/20 Your computers", "type mini", "see 1 found", "key delete", "see/30 let it in again")
    w.until(lambda: link.poll() and "was removed on box" in sees().get("why", "") and not (w.home / "ways/mini").exists(), 20, sees)
    w.steps("key ctrl+u", "press Add a computer", "see/10 Waiting for your other computer")
    subprocess.run([sys.executable, "-B", "-c", "import look; look.lets('nmini', 'mini', True)"], env={**w.env, "PATH": env["PATH"]}, cwd=w.kit, check=True, timeout=60)
    w.steps("see/30 connected", "key enter", "see/30 open furb there", "type mini", "see 1 found", "key delete", "see/30 let it in again")
    w.steps("key enter", "see/30 open furb there", "key esc", "key esc")
    w.until(lambda: not sees().get("why", "x"), 20, sees)
    os.utime(at := home / "remote/machines/box", (1, 1)); sees()
    if at.stat().st_mtime < 2: raise Red("one that answers now would be asleep since it joined")
    alone = runs("import way; way.status = lambda: {'BackendState': 'Running', 'Peer': None}; print(way.silent('mini', OSError()))")
    if "no machine of your" not in alone.stdout: raise Red(f"who has no other machine any more reads no reason: {alone}")
    (home / "remote/machines/shy").write_text('{"id": "nshy"}')  # only reached from here
    if "nshy" in (got := runs("look.lets('nshy', 'shy', False); print(look.stands()['devices'])")).stdout or got.returncode: raise Red(f"a computer that he removed stands among his phones: {got}")
    if "too much to do" not in (got := runs("""look.Door = lambda **_: type('', (), {'line': 1, 'asks': lambda *_: (_ for _ in ()).throw(TimeoutError())})(); print(look.fleet())""")).stdout: raise Red(f"a firewall is blamed for a machine at work: {got}")
    door.send_signal(signal.SIGSTOP)
    on = (home / "remote/on").read_text()
    w.steps("send /fleet", "see/20 Your computers", "type mini", "see/60 does not answer")
    network("false")
    w.step("see/60 asleep since")
    with open(home / "furb.toml", "a") as said: said.write("\n[kits.fleet]\non = false\n")
    door.send_signal(signal.SIGCONT)
    if b"Fleet is off there" not in (got := asks()).stdout: raise Red(got)
  network()
  w.step("see/60 Fleet is off there")
  door.wait(30)  # its end takes `on` away
  (home / "remote/on").write_text(on)
  (own := w.at / "tailscale.new").write_text("#!/bin/sh\necho '{\"BackendState\": \"Stopped\"}'\n"); own.chmod(0o755); own.replace(w.at / "tailscale")
  w.until(lambda: "Tailscale is not connected" in sees().get("why", ""), 60, sees)  # and no word of ssh

# What a law plays with in place of what no machine of a test has: no Tailscale at all, and a list of whom to trust
HELD = {"both": [("look.py", '    puts("on", {"port"', "    if not kept('slow'): puts('slow', 1); time.sleep(12)\n    puts(\"on\", {\"port\"")],
        "lacks": [("way.py", 'which("tailscale") or "/Applications', 'which("tailscale", path=os.environ["FURB_HOME"] + "/..") or "/none'), ("look.py", 'WALL = "', 'WALL = os.environ["FURB_HOME"] + "/../wall" or "')],
        **dict.fromkeys(("fleet", "settings"), [("way.py", '"/etc/ssl/cert.pem"', 'os.environ["FURB_HOME"] + "/../box.pem"'), ("look.py", ", 7791)", ', int(open(os.environ["FURB_HOME"] + "/../usual").read()))')])}
def play(name):
  began = time.time()
  (f, plants), why, as_ = LAWS[name], "", "RED"
  with sync_playwright() as on, on.webkit.connect("ws://127.0.0.1:4791/") if SAFARI else on.chromium.launch(channel="chrome", args=["--no-sandbox", "--disable-gpu", "--ignore-certificate-errors"]) as browser:
    for fault in (None, *plants) if FAULTS else (None,):
      w, fell = None, ""
      try: w = Desk(browser, on.devices["iPhone 15"], *HELD.get(name, ()), fault); w.opens(); f(w)
      except (Exception, SystemExit) as x: fell = f"{type(x).__name__} at {[one.lineno for one in traceback.extract_tb(x.__traceback__) if one.filename == __file__]}: {x}\n{w.evidence() if w else ''}"
      finally: w and w.end()
      if not browser.is_connected(): why = f"Chrome ended. {fell}"; break
      if bool(fell) == bool(fault): continue
      why, as_ = fell or f"it holds with {fault[2]!r} for {fault[1]!r}", "RED" if fell else "BLIND"
      break
  print(f"holds {name}, {time.time() - began:.0f} s: {f.__doc__}" if not why else f"{as_} {name}: {why}", flush=True)
  return bool(why)

PARTS = {"enters": "closed comes waits loads ends", "together": "both stays app", "desk": "desk", "lasts": "gone off follows lends lacks", "calls": "calls", "speaks": "speaks", "fleet": "fleet", "settings": "settings"}  # each a story of its own

if __name__ == "__main__":
  if sorted(" ".join(PARTS.values()).split()) != sorted(LAWS): sys.exit("A law stands in no part, or in two")
  flags = [one for one in sys.argv[1:] if one[:2] == "--"]
  those = " ".join(PARTS.get(one, one.lstrip("=")) for one in sys.argv[1:] if one not in flags).split() or [one for one in LAWS if not SAFARI or one != "calls"]  # it asks Chrome what its worker shows
  if len(those) == 1:
    signal.signal(signal.SIGALRM, stands); signal.alarm(330 << 2 * FAULTS)  # a slow machine takes 260 s for all four, and the story waits 380 s
    faulthandler.dump_traceback_later(350 << 2 * FAULTS, exit=True)
    sys.exit(play(those[0]))
  def plays(name):  # by `=`, since a part with the name of a law of several would begin itself for ever
    got = subprocess.run([sys.executable, "-B", __file__, *flags, "=" + name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(got.stdout, end="", flush=True)
    return got.returncode and f"{got.returncode}, {got.stdout[:400]}"
  with concurrent.futures.ThreadPoolExecutor(4) as pool: fell = {name: why for name, why in zip(those, pool.map(plays, those)) if why}
  print("\n".join(f"RED fleet, {name}: {why}" for name, why in fell.items()) or "holds: fleet" + ", each law with its fault" * FAULTS)  # last, since who reads a red sees its end alone
  sys.exit(bool(fell))
