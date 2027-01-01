"""The stories of remote: a real furb, the real door, and a browser with the size and the finger of a phone. Tailscale and launchd have stand-ins. With --faults each law also has to fail once its fault is planted.

uv run -q --no-project -p 3.14 --with pyte,playwright python -B kits/remote/tests/devices.py [--faults] [law or part ..]     It wants Google Chrome.

`--safari` plays the page in that engine, which forgives less. `python -m playwright run-server --port 4791` gives it, outside of the door."""
import array, concurrent.futures, contextlib, faulthandler, filecmp, http.client, http.server, json, os, pathlib, re, shutil, signal, socket, subprocess, sys, tempfile, threading, time, traceback
from playwright.sync_api import Error, sync_playwright
KIT, LAWS, FAULTS, SAFARI, MAC = pathlib.Path(__file__).resolve().parents[1], {}, "--faults" in sys.argv, "--safari" in sys.argv, sys.platform == "darwin"
sys.path.insert(0, str(KIT.parents[1] / "check"))
from play import Red, World

TAILSCALE = """#!/bin/sh
case $1 in
  status) echo '{"BackendState": "Running", "Self": {"DNSName": "box.ts.net.", "UserID": 1}, "User": {"1": {"LoginName": "me@x"}}}';;  # furb: public
  whois) [ "$3" ] && echo '{"Node": {"ComputedName": "pixel"}}';;
  serve) printf 'Available within your tailnet:\\n\\nhttps://box.ts.net:%s/\\n|-- proxy %s\\n' "${2#--https=}" "$3"; while [ -e "$0" ]; do sleep 1; done;;
esac
"""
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
    plants = [one for one in (*plants, SAFARI and ("door.py", " Secure;", "")) if one]  # which that engine does not keep over http
    self.kit = shutil.copytree(KIT, pathlib.Path(tempfile.mkdtemp(), "remote"), ignore=shutil.ignore_patterns("tests", "__pycache__")) if plants else KIT
    for name, old, new in plants: (self.kit / name).write_text((self.kit / name).read_text().replace(old, new))
    super().__init__(kits=[self.kit] if plants else [])
    for name, text in ("launchctl", LAUNCHCTL), ("systemctl", SYSTEMCTL), ("loginctl", "#!/bin/sh\n"), ("tailscale", TAILSCALE): (self.at / name).write_text(text); (self.at / name).chmod(0o755)
    (self.at / "u/.profile").write_text(f"PATH={self.at}:$PATH\n")  # so furb finds them before those of the person
    with socket.socket() as free: free.bind(("127.0.0.1", 0)); self.port = free.getsockname()[1]
    toml, own = self.home / "furb.toml", "[kits.remote]\n"
    toml.write_text(toml.read_text().replace(own, "") + f"{own}port = {self.port}\n")  # else it takes his port
    self.context = browser.new_context(**phone | {"device_scale_factor": 1})  # with no graphics card nine times the points took most of the time
    self.page = self.context.new_page()
    self.page.set_default_timeout(120_000)
    self.page.set_default_navigation_timeout(240_000)  # only `until` knows how slow a Mac is
  def opens(self):
    """Not as it is made: a play that falls here has to end what it began."""
    self.steps("open 120x54", "model say('One.')", "type Begin", "key enter", "see/20 One.", "type /remote", "key enter", "see/20 .ts.net:")
    if filecmp.cmpfiles(his := (self.home / "remote/kit").resolve(), self.kit, ("door.py", "page.html"), False)[1]: raise Red(f"another kit is played: {his}")
  def steps(self, *lines):
    for line in lines: self.step(line)
  def kept(self, name): return json.loads((self.home / "remote" / name).read_text())
  def code(self): return self.until(lambda: "".join(sum(re.findall(r"type ([A-Z]{4}) ([A-Z]{4})", " ".join(self.face.text().split())), ())), 20, "no code comes")  # a row can be half drawn
  def pairs(self, first=lambda: 0):
    self.page.goto(f"http://127.0.0.1:{self.port}/#{self.code()}", wait_until="commit")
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
  def gets(self, path, body=None, at="127.0.0.1", **heads):
    link = http.client.HTTPConnection(at, self.port, timeout=20)
    link.request("GET" if body is None else "POST", path, body, {name.replace("_", "-"): said for name, said in heads.items()})
    return link.getresponse()
  def asks_(self, *of, **more): return self.gets(*of, **more).status
  def left(self, *of):
    """What runs of these, by its words and its environment, and what Tailscale serves: whoever waits for one to come seeks it in the rows."""
    return [row[:200] for row in subprocess.run(["ps", *(["-axEww"] if MAC else ["axeww"]), "-o", "etime=,command="], capture_output=True, text=True).stdout.splitlines() if any(one in row for one in (f"--https={self.port} ", *of))]
  def ends_(self, *of):
    self.until(lambda: not self.left(f"{self.home}/remote/kit/door.py", f"{self.at}/u/Library", *of), 15, "its way in stands")
  def strikes(self, how): subprocess.run(f"pkill {how} -P $(pgrep -f '{self.home}/remote/kit/[d]oor.py')", shell=True)  # a signal to each furb behind the door
  def dies(self, how="-9"): subprocess.run(["pkill", how, "-f", f"{self.home}/remote/kit/door.py"])
  def falls(self):
    """The door dies, and what begins it again brings the phone back to where it was."""
    was = self.page.evaluate("id")
    self.dies()
    self.until(lambda: self.page.evaluate("id") != was, 60, "no new door comes")  # where no launchd is, a view of furb begins it after 20 s
    self.sees("One.")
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

@law(".resolve(True)", ".absolute()", "look.py")
@law('[ -e "$3" ] && ', "", "look.py", MAC)
def follows(w):
  """A newer furb lies in another folder: his devices stay in, and the way begins again from there after its end, once the older one is gone. Who takes furb from this machine ends it"""
  w.pairs()
  on, link, own = w.home / "remote/on", w.at / "now", w.home / "kits/remote"
  held = w.kept("on")
  for name in "one", "two":
    shutil.copytree(w.kit, w.at / name / "kits/remote")
    (furb := w.at / name / "furb").write_text(f'#!/bin/sh\nexec "{held["furb"]}" "$@"\n')
    furb.chmod(0o755)
    link.unlink(missing_ok=True)
    link.symlink_to(furb)
    if name == "one":
      on.write_text(json.dumps({**held, "furb": str(link)}))
      shutil.rmtree(own, ignore_errors=True)
    w.until(lambda: (w.home / "remote/kit").resolve() == (w.at / name / "kits/remote").resolve(), 10, f"the door does not go over to {name}")
  shutil.rmtree(w.at / "one")
  w.falls()
  w.kill("window")
  shutil.rmtree(w.at / "two"); link.unlink()
  w.dies()  # so nothing of his furb is left to end the job
  w.ends_()

@law('"code").unlink', '"no").unlink', "door.py")
@law("by > 0", "by < 0")
@law("if (touch.moved) return", "")
@law("term.textarea.onfocus = ", "")
@law("> 100 && ", "> 0 && ")
@law("term.textarea.onblur = ", "")
@law("pc ? inner", "!pc ? inner")
@law("up() || term.blur()", "up() && term.blur()")
def comes(w):
  """One command shows a code, his phone comes in by it with a picture for the model, and nobody comes by it again. A file that is lost on the way says so. His finger scrolls, and opens no keyboard by it"""
  code = w.code()
  w.pairs()
  assert w.page.evaluate("term.cols") >= 69, "a phone has 70 columns"
  w.steps("holds $PNG > one.png", "model say('Heard. See https://example.com/x')")
  with w.page.expect_file_chooser() as asked: w.page.get_by_text("+", exact=True).click()
  asked.value.set_files(w.folder / "one.png")
  w.sees("image-1.png")
  w.types("From the phone\r")
  w.sees("Heard.")
  w.steps("holds cat ../m/ask*.json | grep -qE 'n.image [0-9a-f]{64}'", "read From the phone", "see unnamed device", "see open now")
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
  assert w.asks_("/pair", code) == 403, "the code lets a second one in"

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
  """A page that comes without its terminal says so, and comes again by itself with his code. Another app for a moment is no lost line"""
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
    route.fetch()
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

@law('not (KEPT / "devices" / one.device).exists() or ', "", "door.py")
@law('return q("why")', 'return q("code").value = q("why")')
def ends(w):
  """One press ends a device and what it had open. A wrong code stands there still, with what is wrong"""
  w.pairs()
  w.steps("see unnamed device", "see open now", "key enter")
  w.page.fill("#code", "WRONG")
  w.page.keyboard.press("Enter")
  w.page.get_by_text("no longer valid").wait_for()
  assert w.page.input_value("#code") == "WRONG"
  w.steps("gone unnamed device")
  assert not w.kept("open")["here"], "its window is open"
  w.steps("key esc", "type /remote off", "key enter", "see turn it on")
  w.ends_()
  w.page.get_by_text("Connect", exact=True).click()
  w.page.get_by_text("Tailscale on here").wait_for()

@law('(("127.0.0.1", PORT)', '(("", PORT)', "door.py")
@law('''if not (device := self.device()): return self.says(401)
    os.utime(KEPT / "devices" / device)
    self.says(200, json''', "self.says(200, json", "door.py")
def closed(w):
  """Who is no device of his gets nothing, and no port is open to the house or the world"""
  his, code = {"X_Forwarded_For": "100.1.1.1", "Tailscale_User_Login": "me@x", "Host": f"box.ts.net:{w.port}"}, w.code()  # furb: public
  assert w.asks_("/", **his) == w.asks_("/icon.png", **his) == 200 and w.asks_("/out?at=0&size=70x50", **his) == w.asks_("/now", **his) == w.asks_("/link", **his) == 401 and w.asks_("/in?w=1&n=1&size=70x50", "x", **his) == 401
  for bad in {"Tailscale_User_Login": "you@x"}, {"Tailscale_User_Login": ""}, {"Host": "evil.com"}, {"Origin": "https://evil.com"}: assert w.asks_("/", **{**his, **bad}) == 403, bad
  assert w.asks_("/pair", "WRONG", **his) == 403 and w.asks_("/pair", code, **his) == 200
  w.step("see pixel")
  with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as out: out.connect(("192.0.2.1", 9)); house = out.getsockname()[0]
  with contextlib.suppress(OSError): socket.create_connection((house, w.port), 3).close(); raise SystemExit(f"somebody listens at {house}")

@law('"ProcessType": "Interactive", ', "", "look.py", MAC)
@law("[ -e {on} ] && [ -e {door} ] && ", "", "look.py", not MAC)
@law('b"bootout" not in', 'b"" not in', "door.py", MAC)
@law("if not handed() if", "if 0 if", "door.py", not MAC)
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
  w.until(lambda: shutil.rmtree(w.home, ignore_errors=True) or not w.home.exists(), 5, "his furb is not deleted")
  w.dies()
  with contextlib.suppress(Red): w.ends_(str(w.at))
  time.sleep(2)
  assert not (stands_ := [*w.left(str(w.at)), *w.home.rglob("*")]) and not w.home.exists(), stands_[:20]

@law("read _; kill 0", "wait", "door.py")
def dies(w):
  """What kills the door ends what Tailscale shows of it, though nothing begins it again"""
  subprocess.run(["pkill", "-f", f"{w.at}/(launch|system)ctl"])
  w.dies()
  w.ends_()

@law("if not (said.exists() and ", "if not (0 and ", "door.py")
@law('in "on", "code"', "in ()", "door.py")
@law('[ -e "$0" ] && ', "", "look.py", MAC)
def off(w):
  """Who turns this kit off ends the way in with it"""
  w.step("set kits.remote.on false")
  w.ends_()

@law("(one.device, one.page) == (device, page)", "one.page == page", "door.py")
@law('if "had no end" in why', "if 0", "window.py")
def both(w):
  """His phone and another machine have one session open at once: both write in it, and the one whose line broke lacks nothing"""
  first, here = w.code(), lambda: w.kept("open")["here"]
  w.pairs()
  phone, desk = w.page, w.context.browser.new_context(viewport={"width": 1200, "height": 800}, has_touch=True).new_page()
  w.until(lambda: w.code() not in ("", first), 20, "no code comes for a second device")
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
  w.context = w.context.browser.new_context(viewport={"width": 1500, "height": 900})
  w.page = w.context.new_page()
  js, key, mouse = w.page.evaluate, w.page.keyboard, w.page.mouse
  w.page.goto(f"http://127.0.0.1:{w.port}/")
  w.page.get_by_label("Code").wait_for()
  w.page.add_init_script("copied = []; refuses = 0; Object.defineProperty(navigator, 'platform', { value: 'Win32' }); navigator.clipboard.writeText = async said => { if (refuses) throw refuses = 0; copied.push(said) }")
  w.pairs()
  def drags(words, by=0):
    column, row = w.finds(words)
    mouse.move(*w.point(column, row)); mouse.down(); mouse.move(*w.point(column + by, row)); mouse.up()
  w.step(f"model rename('desk'); say('Signs \U0001f469\u200d\U0001f4bb end http://localhost:{w.port}/icon.png')")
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
@law("lacks and not those", "lacks", "window.py")
@law("def tailscale()", "@lambda f: lambda at=f(): at\ndef tailscale()", "look.py")
@law('if "login.tailscale.com" in line', "if 0", "door.py")
@law('if "https://" + site.name in said', 'if "login" not in said', "door.py")
@law("while not site.over:\n    try: page", "if 1:\n    try: page", "door.py")
@law('(puts("open", {"why"', '(0 and puts("open", {"why"', "door.py")
def lacks(w):
  """What the way lets in stands there before anybody comes, and what Tailscale or this machine still wants. Once he did that his code comes by itself"""
  own, on, bin_ = w.at / "tailscale", w.home / "remote/on", w.home / "remote/bin"
  def has(serve): own.write_text(TAILSCALE.replace("serve) ", "serve) " + serve)); own.chmod(0o755)
  own.unlink()  # play() lets its door look here alone, never for the Tailscale of who plays
  (ways := w.home / "ways").mkdir(exist_ok=True); (ways / "mini").touch()
  w.dies()
  w.steps("see/60 Install Tailscale", "see/90 Your other")
  own.write_text("""#!/bin/sh\ncase $1 in status) [ -e "$0.up" ] && a=https://login.tailscale.com/a/x; echo '{"BackendState": "NeedsLogin", "AuthURL": "'$a'"}';; *) sleep 6; touch "$0.up"; sleep 9;; esac\n"""); own.chmod(0o755)
  w.steps("see/20 Connect Tailscale", "key enter", "see waiting for Tailscale", "holds/20 grep login.tailscale.com/a/x ../opened", "window 1")
  has("echo serve config denied; exit 1;")
  w.step("see/20 serve config denied")
  has('echo https://login.tailscale.com/f/serve; echo; until [ -e "$0.yes" ]; do sleep 0.2; done;')
  w.step("see/20 once you allow HTTPS in your Tailscale network, at https://login.tailscale.com/f/serve")
  (w.at / "tailscale.yes").touch()
  w.code()
  takes = lambda port: on.write_text(json.dumps({**w.kept("on"), "port": port}))
  with socket.socket() as other:
    other.bind(("127.0.0.1", 0)); other.listen()
    takes(other.getsockname()[1])
    w.step("see/20 Address already in use")
  w.code()
  shutil.rmtree(bin_); bin_.touch()  # so it falls at its start
  takes(w.port)
  w.step("see/40 The page for your devices fell: [Errno 17] File exists")

@law("one.at - at):], one.at", "one.at - at) :][:9], one.at", "door.py")
def app(w):
  """An app gets the parts of furb, and a file that furb opened but no other one. A cut line and a lost answer cost it nothing, and one that lost all gets it anew"""
  parts, held, n = {}, {"at": 0}, 0
  def asks(*of): return w.gets(*of, Cookie=held.get("cookie", ""))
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
  held["cookie"] = asks("/pair", w.code()).getheader("Set-Cookie").partition(";")[0]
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
  asks(f"/opens?w={held['w']}", file)
  assert until(lambda one: "opens" in one)["opens"] == file and b"kits.remote" in brings()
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
@law(' if where not in seen and (not here or now - asked[tag]["at"] > 60)', "", "notices.py")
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
  w.pairs()
  w.page.get_by_text("🔔").click()
  comes(("Notices", False), 10)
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
  site = f"http://127.0.0.1:{w.port}"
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
MINI = """
import pathlib, socket, sys, threading, time
sys.path.insert(0, sys.argv[1])
import door
door.text, door.site.name = lambda: 1, "["
class Server(door.Server): address_family = socket.AF_INET6
Server(("::1", door.PORT), door.Site).serve_forever()
"""
@law('"secret": secret}), 0o600', '"secret": secret}), 0o644', "look.py")
@law("every=every, to=lives_here())", "every=every)", "window.py")
@law("  over.set()", "  os._exit(0)", "way.py")
@law('Door(said["url"]).asks(f"/joined', 'str(f"/joined', "door.py")
@law("raise Shut(WHY[502])", "raise", "way.py")
def fleet(w):
  """Another computer of his joins with no code and no ssh, both ways. Its sessions stand in his list, he begins and ends one there and comes back, one that sleeps says so, and one that he removes stays away"""
  home, env = w.at / "mini", {**w.env, "FURB_HOME": str(w.at / "mini"), "PATH": f"{w.at}:{w.env['PATH']}", "FURB": w.kept("on")["furb"]}
  (home / "remote/devices").mkdir(parents=True)
  (home / "remote/on").write_text(json.dumps({"port": w.port, "furb": env["FURB"]}))
  subprocess.run([env["FURB"], "begin", "Compiler"], env=env, cwd=w.folder, check=True, stdout=-3)
  with subprocess.Popen([sys.executable, "-B", "-c", MINI, str(w.kit)], env=env, stderr=-3) as door:
    try:
      (w.at / "tailscale").write_text(TAILSCALE.replace('"User":', '"Peer": {"a": {"DNSName": "mini.ts.net.", "UserID": 1, "Online": true, "OS": "linux"}, "b": {"DNSName": "desk.ts.net.", "UserID": 1, "Online": true, "OS": "linux"}}, "User":'))
      w.steps("see/60 Machines", "key esc", "send /sessions", "see/20 Compiler")
      if not (home / "ways/desk").exists(): raise Red("mini has no way back")
      if (mode := (w.home / "remote/machines/mini").stat().st_mode & 0o777) != 0o600: raise Red(f"others read the secret of mini: {mode:o}")
      forged = json.dumps({"url": f"http://[::1]:{w.port}", "n": "forged", "secret": "x", "again": True})
      if said := subprocess.run(["curl", "-s", "-m", "20", "-d", forged, f"http://127.0.0.1:{w.port}/join"], capture_output=True).stdout: raise Red(f"a program here gets a secret of its own: {said}")
      got = subprocess.run([w.home / "ways/mini"], stdin=-3, stdout=-1, timeout=60)  # as git, which says all and then reads
      if got.returncode or b'{"hello"' not in got.stdout: raise Red(f"the end of what he says ends the answer too: {got}")
      far = 'mkdir ../app; cd ../app; git init -q .; echo open > new.txt; $FURB begin lead; $FURB run lead "print(await bash_at(\'mini\', \'cat new.txt; pwd\'))"'
      got = subprocess.run(["sh", "-c", far], env={**w.env, "FURB": env["FURB"]}, cwd=w.folder, capture_output=True, text=True, timeout=120)
      if not re.search("open\n.*/tree/app", got.stdout): raise Red(f"no file of here reaches a command there: {got}")
      w.steps("key esc", "size 60x46", "send /new", "see/20 this ma", "press this ma", "see/20 Start on", "press mini", "see/30 mini ▾", "size 120x40")
      there = lambda: [(one["name"], one["folder"], one["born"]) for one in json.loads(subprocess.run([env["FURB"], "sessions", "--json"], env=env, capture_output=True, text=True).stdout)]
      early = there()
      w.steps("wait 2", "see Machines", "type /new @", "see your other machine", "key ctrl+u", "send /remote", "see/20 Your other computers", "type mini", "see 1 found", "key enter", "see/30 back to your own", "press back to your own", "see/30 open furb there", "key esc", "key esc", "see/30 mini ▾")
      w.until(lambda: [at for name, at, _ in there() if name == "main"] == [str(w.folder.resolve())], 20, f"another one stays beside these: {early}")
      w.until(lambda: not any("furb --at mini " in row for row in w.left("furb --at mini ")), 20, "the window there goes on below his own")
      w.steps("send /sessions", "see/20 Compiler", "type Compiler", "see 1 found", "press pause", "see/20 paused", "press go on", "gone/20 paused", "press archive")
      w.until(lambda: "Compiler" not in subprocess.run([env["FURB"], "sessions"], env=env, capture_output=True, text=True).stdout, 20, "the session there goes on")
      w.steps(*["key esc"] * 4)
    finally: door.send_signal(signal.SIGSTOP)
    try: w.steps("see/60 away since")
    finally: door.kill()
    w.steps("see/60 /remote is off there", "send /remote", "see/20 Your other computers", "type mini", "see 1 found", "key delete", "gone/30 open furb there", "wait 8", "gone open furb there")
    if not json.loads((w.home / "remote/machines/mini").read_text()).get("parted"): raise Red("what he removed comes back by itself")

# What a law plays with in place of what no machine of a test has: no Tailscale at all, and another computer behind its https
HELD = {"both": [("look.py", '    puts("on", {"port"', "    if not kept('slow'): puts('slow', 1); time.sleep(12)\n    puts(\"on\", {\"port\"")],
        "lacks": [("look.py", 'which("tailscale") or "/Applications', 'which("tailscale", path=KEPT.parents[1]) or "/none')],
        "fleet": [("look.py", """f"https://{one['DNSName'].rstrip('.')}:{port}\"""", 'f"http://[::1]:{port}"'), ("look.py", '"https://" + one["DNSName"].rstrip("."): one', '("http://127.0.0.1" if one["DNSName"] == "desk.ts.net." else "http://[::1]"): one'), ("look.py", '"url": kept("open")["url"], "n"', '"url": f\'http://127.0.0.1:{kept("on")["port"]}\', "n"')]}
def play(name):
  began = time.time()
  (f, plants), why, as_ = LAWS[name], "", "RED"
  with sync_playwright() as on, on.webkit.connect("ws://127.0.0.1:4791/") if SAFARI else on.chromium.launch(channel="chrome", args=["--no-sandbox", "--disable-gpu"]) as browser:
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

PARTS = {"enters": "closed comes waits loads ends", "together": "both stays app dies", "desk": "desk", "lasts": "gone off follows lacks", "calls": "calls", "speaks": "speaks", "fleet": "fleet"}  # each a story of its own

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
  print("\n".join(f"RED remote, {name}: {why}" for name, why in fell.items()) or "holds: remote" + ", each law with its fault" * FAULTS)  # last, since who reads a red sees its end alone
  sys.exit(bool(fell))
