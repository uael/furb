"""One play of a story on the real furb, in a home of its own: what a person types or presses, what the model writes, and what he then sees.

uv run -q --no-project -p 3.14 --with pyte python -B check/play.py work-day.beside [--kills] [--held]    each step, and at a fault all that stood there
With --held one side alone stands still at moments of chance. A red one names what plays it again, as --held=12:window:1.38:0.3: the step, the side, its seconds, and how long after the step began.

A play is the lines below the head of a story in check/stories.toml. Each line is a step, /9 behind its verb gives it 9 seconds in place of 20, and `model*5` does it five times:
  model CODE            the next reply of the model, with \n between its lines. A line `pause 2`, `thinks why`, `waits why` as one that is held up, or `done cut: why` is no code. With none left it says "heard: " and the words
  open [120x40]         a window of furb in the folder of the project, beside those that are open, and a second to look at it, in which no step sees what moves: with open/0 he looks and types at once, and `go 70x28` sends Go in it. `window 1` takes the first one again. `open 120x40 kitty(0.41.1)` is a terminal that draws images, as raw \\x1b_G sees, `open 120x40 light` one with light paper, and `open 120x40 @bob` that of a guest
  type, key, press, wheel   TEXT, NAMES as `ctrl+c up`, and `back` for the side button of a mouse, the TEXT under the pointer, `up 3`. `press/0 TEXT` meets it in the moment when it comes. `send TEXT` types it and presses enter. `menu` is the right button, `point` none, `drag` takes TEXT by the mouse, `drag +6 TEXT` from there to six rows below and `drag -6 TEXT` back up, and `paste TEXT` and `size 70x28` are there too
  quick/0.1 TEXT        types it letter by letter, and the quickest of them shows in so long
  say, run, do          words, a program or {"do": ..} by a face with no window. `begin NAME` begins another session in the folder, `begin NAME in $P/../far` in that one, `from main` behind it as a copy, `in NAME: say Hi` or `run` speaks in it, `set NAME VALUE` is a setting of the person, and `allow @bob "read"` a right
  said, sent TEXT       say or send, and then `see heard: TEXT`, the answer of a model with no step left
  $ COMMAND             in a shell of that folder. One that fails is red unless the next step reads it by see, once, state or gone, or it ends with `|| true`. `try WORDS` runs kits/providers/check.py there, the stand-in of a provider
  see, once, state, gone  TEXT stands there, stands there one time, stands in how it is now, or no more: on the screen, or in the rows but the code of a reply and the state, or in what the command wrote, whichever acted last
  still/3 TEXT, reads   in each frame of three seconds the text stands there and goes one way alone, or each letter has a contrast of 3 to its paper, and by `reads 4.5 TEXT` of 4.5 in the rows with TEXT
  moves/3, calm/3 TEXT  its letters change their colors within three seconds, or never do
  unlike TEXT | TEXT    both stand there, and begin in two colors
  raw REGEX, clip TEXT  the window wrote it, as \\x1b\\[\\?1049l, or it lies in the clipboard, by OSC 52 or pbcopy
  holds COMMAND         a command of a shell ends well, tried until it does. `log main TEXT` is a grep in what `furb log` says of a session
  name REGEX            the same, and $1 is its group in all later steps. It takes the first place, and a kit runs a command of its own at the start: `name (bash\\d+) bash reply` is one of a reply
  read, unread          what the model was given with its last request has TEXT, or has it not
  file PATH TEXT, `kit low It waits` for the kit.toml of a kit `low`, `kit low/agent.py TEXT` for another file of it, wait for a second, `wait 3`, kill daemon, kill window, kill all as a machine that goes down, kills 9 of the daemon by chance while the play goes on
  walk 150 7            so many keys, presses, words and sizes of chance, by a seed: the window lives, and at the end it takes a word
After `kill daemon` the link of the play starts the next one at once. `kill link` cuts that first, for what needs none, as a damaged file, until a step speaks again.
A play of the part `days` is a day of a person, from outside alone: it names no file of furb, so it holds whatever changes inside.
The steps of the way `wire` stand in the head of check/service.py.
Wait for what shows that it is so, never for a time: after `wait` on a full machine the second message joins the first.
$P is the folder of the project, $R that of furb, and $T the tree of these stories, which holds what no install brings. $TWO is the folder of the session `two`, $DAEMON the process of furb, $GO waits until `$ touch go`, $ASLEEP 4125, or $ASLEEP ".4125" with a pattern, finds the `sleep 4125` of this play and of none beside it, where each of 4,000 and more bears a fraction of its own, $ALONE gives a step a home of its own in ../h2, $COPY texts of furb in ../new that it may change, $NEWER behind it lets these begin while the window stands still until `kill -CONT $(cat ../w)`, $TONE a skill, $HUB a GitHub with the kits of others, $KEEPS finds what keeps a command, $COLOR asks people, $DOES calls furb, $HALVES are two ways of one weight, $WORDS come for a while, $TOML is his settings, $MUTE lets nothing be seen, $TAKEN lets another program hold the lock of furb until a file `go`, $TORN makes a past fail on its way into the next memory, $FAR begins a session on the machine `box`, $MARKED waits for the first saved memory, $DOORS calls the verb of a kit, $WITHIN 9 ends a command after 9 s, and $UV begins a Python with what check/ needs. The play of the way `count` runs there, with the home of who runs it. In one of the way `all` each kit is on, also those beside the tree.
"""
import base64, concurrent.futures, contextlib, difflib, fcntl, functools, json, os, pathlib, random, re, shutil, signal, socket, sqlite3, struct, subprocess, sys, tempfile, termios, threading, time, tomllib
import door, service, touched
from steps import steps_of

root = pathlib.Path(__file__).resolve().parents[1]
FURB = pathlib.Path(os.environ.get("FURB_PLAYED") or root / ("furb" if (root / "furb").exists() else "target/debug/furb")).absolute()  # beside its texts, where it was installed. Not FURB, which each command of an agent has: that is the furb in which he works
if FURB.name != "furb": sys.exit(f"{FURB} needs the name furb, by which each play calls it: else that of the PATH answers")
SHORT = {"NEWER": 'd=$DAEMON && lsof -t -a -c furb -d cwd "$PWD" | grep -v -x "$d" > ../w && kill -STOP $(cat ../w) && kill $d; sleep 0.5; furb sessions', "WITHIN": "perl -e 'alarm shift; exec @ARGV'", "TWO": """../h/sessions/$(sqlite3 ../h/index "select id from session where name = 'two'")""", "DAEMON": '$(od -An -tu4 -N4 "$FURB_HOME/lock" | tr -d " ")', "BOX": "mkdir -p ../h2 ../u/bin; cp $T/check/ssh ../u/bin; cp ../h/furb.toml ../h2", "TONE": "---\\nname: tone\\ndescription: How to sound\\n---\\nSay it", "WAYS": '{"red": [60, "It is bold"], "blue": [55, "It is calm"]}', "ALONE": "mkdir -p ../h2; cp ../h/furb.toml ../h2; export FURB_HOME=$(cd ../h2; pwd)", "COPY": "mkdir ../new; cp -R $R/crates $R/kits ../new; ln -s $R/interpreter ../new/interpreter; export FURB_ROOT=$(cd ../new; pwd)", "PNG": "echo iVBORw0KGgoAAAANSUhEUgAAAAoAAAAKCAIAAAACUFjqAAAAEklEQVR4nGP8z4APMOGVHbHSAEEsAROxCnMTAAAAAElFTkSuQmCC | base64 -d", "UV": "uv run -q --no-project -p 3.14 --with pyte --with python-minifier --with tiktoken python -B"}
DASH = shutil.which("dash")  # the sh of Ubuntu, which knows no {a,b}, so a step is red on a Mac too
LEFT = shutil.ignore_patterns(".git", "node_modules", "target", ".build", ".venv")
MODEL = r"""
import json, pathlib, re, time, zlib
here = pathlib.Path(__file__).parent
def reply(ask):
  (whole := here / f"{time.time_ns()}").write_text(said := json.dumps(ask))
  took = here / f"took{zlib.crc32(said.encode())}"  # the same after a kill
  whole.rename(here / f"ask{whole.name}.json")  # who looks finds it whole
  if not took.exists():
    for one in sorted(here.glob("next*")):
      try: one.rename(took)
      except FileNotFoundError: continue
      break
  if took.exists():
    for row in took.read_text().splitlines(True):
      word, _, rest = row.strip().partition(" ")
      yield float(rest) if word == "pause" else {word: rest} if word in ("done", "thinks", "waits") and rest else row  # a bare `done` ends a loop of the shell
    return
  asked = {text.split(",")[0]: n for n, (name, text) in enumerate(ask["history"]) if name == "turn"}
  since = max((asked.get(name[8:], 0) for name, _ in ask["history"] if name[:8] == "program "), default=0)  # what the last reply that ran was asked with is answered, and one that was let go has answered nothing
  new = [(name.split()[0], text) for name, text in ask["history"][since:] if re.search(r"^@|ask\d+$", name)]
  yield "".join(f"answer({'What was so far' if 'is cut now.' in text else 'heard: ' + text!r}, {name!r})\n" if re.search(r"ask\d+$", name) else f"say({'heard: ' + text!r})\n" for name, text in new) or "pass\n"
"""
KEYS = {"enter": "\r", "esc": "\x1b[27u", "lone": "\x1b", "tab": "\t", "shift+tab": "\x1b[Z", "space": " ", "backspace": "\x7f", "up": "\x1b[A", "down": "\x1b[B", "right": "\x1b[C", "left": "\x1b[D", "home": "\x1b[H", "end": "\x1b[F",
  "pageup": "\x1b[5~", "pagedown": "\x1b[6~", "delete": "\x1b[3~", "shift+enter": "\x1b[13;2u", "alt+enter": "\x1b\r", "alt+left": "\x1b[1;3D", "alt+right": "\x1b[1;3C", "alt+up": "\x1b[1;3A", "alt+down": "\x1b[1;3B", "alt+pageup": "\x1b[5;3~", "alt+pagedown": "\x1b[6;3~", "back": "\x1b[<128;9;9M", "forward": "\x1b[<129;9;9M", "f1": "\x1bOP", "f2": "\x1bOQ", "f3": "\x1bOR", "f4": "\x1bOS", **{f"f{n}": f"\x1b[{n + 10 + (n > 5) + (n > 10)}~" for n in range(5, 13)}, "blur": "\x1b[O", "focus": "\x1b[I"}

def folded(words, page):
  """How words stand over two rows of a page, where no step finds them."""
  return next((f", but over two rows: {words[:n]} | {words[n + 1:]}" for n, sign in enumerate(words) if sign == " " and re.search(rf"{re.escape(words[:n])}.*\n[ ▕▐]*{re.escape(words[n + 1:])}", page)), "")

class Red(Exception): pass

HELD = next((one[7:] for one in sys.argv if one[:6] == "--held"), None)
HALTS = r"STOP|CONT|\^T|pause|cputime|claim|NEWER|\bcargo|\$UV|/tests/|check/(?!scripted|ssh|maker)\w+\.py"  # what a play stops itself nothing else may stop

def named(kit): return pathlib.Path(kit).expanduser().resolve().name.removeprefix("furb-")

CACHE = pathlib.Path.home() / ".cache/furb"
def beside():
  """The kits outside: furb-* in the nearest folder above the tree, or above that of which it is a clone. No agent may list the home."""
  own = subprocess.run(["git", "-C", root, "config", "remote.origin.url"], capture_output=True, text=True).stdout.strip()
  return next((those for at in (root, pathlib.Path(own)) if at.is_absolute() for up in at.parents if (up == at.parent or up != pathlib.Path.home()) and (those := [one.parent for one in sorted(up.glob("furb-*/kit.toml"))])), [])

def shares(here, there):
  """What is compiled takes a minute and bears the name of its bytes, so each home has what another one made. By links: `furb repair` in a play took it from all."""
  for at, _, names in os.walk(here):  # and not by copytree, which took the rights along: one play shut its cache, and so that of all
    (to := there / os.path.relpath(at, here)).mkdir(parents=True, exist_ok=True)
    for name in names:
      with contextlib.suppress(OSError): name[0] == "." or os.link(f"{at}/{name}", to / name)  # half of one, which a killed daemon leaves

def flat(value):
  if isinstance(value, dict): value = [*value.values()]
  return " ".join(map(flat, value)) if isinstance(value, list) else str(value)

class Link:
  """A face with no window. After a cut it links again, goes on after its last row, and says again what has no answer, as the contract asks."""
  def __init__(self, world):
    self.world, self.session, self.rows, self.state, self.open, self.got, self.link, self.over = world, "", {}, {}, {}, {}, None, False
    threading.Thread(target=self.hear, daemon=True).start()
    those = lambda: self.ask("sessions", folder=str(world.folder))
    if world.windows: world.until(those, 20, "the open window begins no session")  # with one begun here it would stand in the second
    self.session = (those() or [self.ask("begin", folder=str(world.folder))])[0]["id"]
    self.ask("open", most=1000)
  def hear(self):
    while not self.over:
      try:
        self.link = self.world.join()
        if self.session: self.put({"key": "again", "in": self.session, "do": "open", "after": max(self.rows, default=0), "most": 1000})
        for line in [*self.open.values()]: self.put(line)
        for line in self.link.makefile(): self.take(*json.loads(line).items())
      except (OSError, ValueError): pass
      time.sleep(0.02)
  def put(self, line): self.link.sendall((json.dumps(line) + "\n").encode())
  def take(self, told):
    kind, what = told
    if kind == "rows": self.rows |= {row["row"]: row for row in what["rows"]}
    if kind == "state": self.state = what
    if kind in ("kept", "given", "refused") and self.open.pop(what["key"], None): self.got[what["key"]] = kind, what.get("value", what.get("why", what.get("row")))
  def ask(self, do, **words):
    key = f"{random.getrandbits(64):x}"
    line = self.open[key] = {"key": key, "in": self.session, "do": do, **words}
    try: self.put(line)
    except (OSError, AttributeError): pass  # it goes again with the next link
    try: self.world.until(lambda: key in self.got, 20 if self.session else 120, f"no answer to {do}")  # the first daemon of a machine compiles its Python, on a slow Mac for a minute
    except Red as why: raise Red(f"{why}. The daemon wrote: {(self.world.home / 'faults').read_text()[-900:] or 'nothing'}")
    kind, value = self.got[key]
    if kind == "refused": raise Red(f"{do} is refused: {value}")
    self.last = value
    return value
  def text(self): return flat([[row for row in [*self.rows.values()] if (row.get("name") or "").split("-")[0] != "first" and row["did"] != "wrote"], self.state, getattr(self, "last", "")])  # a start holds nearly each word, and the code of a reply what it will say
  def now(self): return flat(self.state)
  def brief(self): return "\n".join([*(flat([row["row"], row["did"], row.get("name", ""), row.get("text") or row.get("words") or row.get("error") or ""])[:240].replace("\n", " ") for row in [*self.rows.values()][-16:]), f"so it stands: {self.now()[:300]}", f"the last answer: {flat(getattr(self, 'last', ''))[-600:]}"])
  def once(self, text): return sum(text in flat([row.get("text"), row.get("words")]) for row in [*self.rows.values()] if row["did"] == "said" or row["did"] == "call" and row["kind"] != "say")

class Window:
  def __init__(self, world, size="120x40", *how):
    import pyte
    pyte.graphics.TEXT[2] = "+blink"  # half as bright, for which it has no word
    pyte.Screen.display = property(lambda one: ["".join(one.buffer[y][x].data for x in range(one.columns)) for y in range(one.lines)])  # its own falls over a sign of two cells of which one is drawn anew
    self.world, (self.wide, self.high), self.rest, self.wrote, self.watch, self.went, self.draws = world, map(int, size.split("x")), b"", b"", "", [], threading.Lock()
    self.paper, self.ink = ("f8f8f8", "181818") if "light" in how else ("101010", "d4d4d4")
    self.brand, who = ("".join(one for one in how if one != "light" and (one[0] == "@") == guest) for guest in (False, True))
    self.screen = pyte.Screen(self.wide, self.high)
    self.stream = pyte.ByteStream(self.screen)
    self.fd, inner = os.openpty()
    self.sized()
    self.process = subprocess.Popen([world.furb], cwd=world.folder, env=world.env | {"FURB_AS": who}, stdin=inner, stdout=inner, stderr=inner, start_new_session=True, preexec_fn=lambda: fcntl.ioctl(0, termios.TIOCSCTTY, 0))
    os.close(inner)
    self.ear = threading.Thread(target=self.hear, daemon=True)
    self.ear.start()
  def end(self):
    """Its terminal goes with it, since a Mac has 511 for all that runs."""
    self.process.kill()
    self.ear.join(5)
    if not self.ear.is_alive(): self.fd = os.close(self.fd) or -1
  def sized(self): fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", self.high, self.wide, *((self.wide * 10, self.high * 20) if self.brand else (0, 0))))
  def size(self, size):
    self.wide, self.high = map(int, size.split("x"))
    with self.draws: self.screen.resize(self.high, self.wide)
    self.sized()
  def hear(self):
    while True:
      try: got = os.read(self.fd, 65536)
      except OSError: return
      if not got: return  # so a Mac says that the window has ended
      data = self.rest + got
      cut = re.search(rb"\x1b(\[[0-?]*[ -/]*|[\]P_][^\x07\x1b]*\x1b?)?$", data)
      data, self.rest = (data[:cut.start()], data[cut.start():]) if cut else (data, b"")
      for asks, says in ((rb"\x1b\[0?c", "\x1b[?62;22c"), (rb"\x1b\[6n", f"\x1b[{self.screen.cursor.y + 1};{self.screen.cursor.x + 1}R"), (rb"\x1b\[\?u", "\x1b[?0u"), (rb"\x1b\]11;\?", f"\x1b]11;rgb:{'/'.join([self.paper[:2] * 2] * 3)}\x1b\\")):
        if re.search(asks, data): self.put(says)
      if self.brand and re.search(rb"\x1b\[>0?q", data): self.put(f"\x1bP>|{self.brand}\x1b\\")
      try:
        for frame in re.split(rb"(?<=\x1b\[\?2026l)", re.sub(rb"\x1b[\]P_][^\x07\x1b]*(\x07|\x1b\\)|\x1b\[[<>=?][\d;]*[um]", b"", data)):
          with self.draws: self.stream.feed(frame)
          if self.watch and frame[-8:] == b"\x1b[?2026l": self.went.append(next((y for y, row in enumerate(self.screen.display) if self.watch in row), None))
      except Exception as fault: self.world.told.append(f"the screen could not read {data[:80]}: {fault}")
      self.wrote += got
  def put(self, text): os.write(self.fd, text.encode())
  def key(self, name):
    if name in KEYS: return self.put(KEYS[name])
    kind, _, letter = name.rpartition("+")
    if kind == "shift" and len(arrow := KEYS.get(letter, "")) == 3: return self.put(f"\x1b[1;2{arrow[-1]}")
    if len(letter) != 1: raise Red(f"no key is named {name}: its letters would be typed")
    self.put(chr(ord(letter) & 31) if kind == "ctrl" else "\x1b" * (kind == "alt") + letter)
  def at(self, text):
    for y, row in enumerate(self.screen.display, 1):
      if text in (row := row.replace("\u00a0", " ")): return row.index(text) + 1 + len(text) // 2, y
  def signs(self, text, x, y): return [self.screen.buffer[y - 1][x - 1 - len(text) // 2 + n] for n in range(len(text))]
  def faint(self, least, of):
    """The first letters whose contrast to their paper is less, as WCAG counts it."""
    def light(color): return sum(share * (one / 12.92 if one <= 0.04045 else ((one + 0.055) / 1.055) ** 2.4) for share, one in zip((0.2126, 0.7152, 0.0722), (int(color[n:n + 2], 16) / 255 for n in (0, 2, 4))))
    for y, row in enumerate(self.screen.display):
      for x, cell in ((x, self.screen.buffer[y][x]) for x in range(self.wide * (of in row))):
        pair = self.ink if cell.fg == "default" else cell.fg, self.paper if cell.bg == "default" else cell.bg
        if cell.data.isalnum() and (one := [light(color) + 0.05 for color in pair]) and max(one) / min(one) < least: return f"{pair[0]} on {pair[1]} has {max(one) / min(one):.2f}: {row[x:x + 40]}"
  def text(self): return "\n".join(row.rstrip() for row in self.screen.display)
  now = text
  def brief(self): return "\n".join(re.sub(r" {4,}", "   ", row) for row in self.text().split("\n") if row.strip())
  def once(self, text): return " ".join(self.text().split()).count(text)

def theirs(*those):
  """Each process that names one of these folders in its command or its environment, which alone names the home of a daemon, with these words, and what they began, since a Mac shows no environment of a script of /bin/sh."""
  rows = [row.split(None, 2) for row in subprocess.run(["ps", *(["-axEww"] if sys.platform == "darwin" else ["axeww"]), "-o", "pid=,ppid=,command="], capture_output=True, text=True, errors="replace").stdout.splitlines()]
  me = str(os.getpid())
  names = re.compile("|".join(rf"{re.escape(str(at))}(?!\w)" for at in those))  # one play in 361 has the folder `fw`, with which that of all others begins, and it ended them
  ours = {pid for pid, _, *said in rows if said and names.search(said[0])} - {me}
  while more := {pid for pid, by, *_ in rows if by in ours} - ours - {me}: ours |= more  # who sweeps would stop itself for good before it ends them
  return {int(pid): " ".join(said) for pid, _, *said in rows if pid in ours}

def signs(sign, those):
  for pid in those:
    with contextlib.suppress(OSError): os.kill(pid, sign)

def sweeps(*those):
  """Ends them, and says whether one was there."""
  ours = theirs(*those)
  signs(signal.SIGSTOP, ours)  # all stand still first, else a shell goes on behind the `sleep` that ended before it
  signs(signal.SIGKILL, ours)
  return bool(ours)

def clears(at):
  shutil.rmtree(at, ignore_errors=True)
  if os.path.exists(at): subprocess.run(f"hdiutil detach -force {at}/h2 || sudo -n umount {at}/h2; chmod -R u+w {at}; rm -rf {at}", shell=True, capture_output=True)  # a play had shut a folder or made a disk

class World:
  wary, failed, was = True, "", ""  # a command and what it wrote, and the page before he typed
  def __init__(self, way="", kits=()):
    self.at = pathlib.Path(door.folder(tempfile.gettempdir() + "/"))
    self.home, self.folder, self.model = self.at / "h", self.at / "p", self.at / "m"
    for one in (self.home, self.folder, self.model, self.at / "u"): one.mkdir()
    self.cache = self.at / "u/.cache/furb"
    self.cache.mkdir(parents=True)
    for one in "interpreter", "kits-1": (self.cache / one).symlink_to(CACHE / one)
    shares(CACHE / "made", self.cache / "made")
    for name, code in {"pbcopy": f"cat > {self.at}/clip", "editor": """printf ' and more' >> "$1" """, **dict.fromkeys(("open", "xdg-open"), f'echo "$1" >> {self.at}/opened')}.items():
      (self.at / name).write_text(f"#!/bin/sh\n{code}\n")
      (self.at / name).chmod(0o755)
    self.env = {"PATH": f"{self.at}:{FURB.parent}:{os.environ['PATH']}", "EDITOR": str(self.at / "editor"), "SSH_TTY": "/dev/null", "DOOR": os.environ["DOOR"], "TMPDIR": tempfile.gettempdir(), "XDG_RUNTIME_DIR": str(self.at / "u"), "HOME": str(self.at / "u"), "FURB_HOME": str(self.home), "FURB_ROOT": os.environ.get("STILL", str(root)), "TERM": "xterm-256color", "COLORTERM": "truecolor", "LANG": "en_US.UTF-8", "SHELL": "/bin/sh"}
    (self.model / "model.py").write_text(MODEL)
    outside = {named(kit): pathlib.Path(kit).expanduser().resolve() for kit in [*filter(None, os.environ.get("FURB_KITS", "").split(":")), *kits, *(beside() if way == "all" else ())]}
    (self.home / "kits").mkdir()
    for name, kit in outside.items(): shutil.copytree(kit, self.home / "kits" / name, symlinks=True, ignore=LEFT)  # a play that changes one changes its own
    (self.home / "furb.toml").write_text(f'model = "scripted/{self.model}/model.py"\n' + "[kits.store]\nlooks = false\n" * ("store" not in outside) + f'[kits.scripted]\nfrom = "{self.env["FURB_ROOT"]}/check/scripted"\n' + "".join(f"[kits.{name}]\n" for name in outside))  # the kit on trial stands last, so its check.py appends its settings
    (self.folder / "a.py").write_text("x = 1\ny = 2\n")
    subprocess.run("git init -qb main && git add a.py && git -c user.name=a -c user.email=a@b commit -qm one", shell=True, cwd=self.folder, check=True)
    self.told, self.names, self.windows, self.face, self.link_, self.programs, self.daemon, self.held, self.hand = [], [], [], None, None, 0, None, [], None
    self.lock = threading.Lock()
    self.service = way == "wire" and service.Service(self)
    if way == "count": self.folder, self.env = root, {**os.environ, "FURB_HOME": str(self.home)}  # else a kill in it begins a daemon in the home of who runs this
  @property
  def link(self):
    if not self.link_: self.link_ = Link(self)
    return self.link_
  @property
  def furb(self):
    """That of its person, once the play installs one: a daemon of the other one shows him a newer furb that stays."""
    return own if (own := self.at / "furb").is_file() else FURB
  def join(self):
    """A link to the daemon, which begins when none serves."""
    link = socket.socket(socket.AF_UNIX)
    try: link.connect(str(self.home / "socket"))
    except OSError:
      with self.lock:
        if not self.daemon or self.daemon.poll() is not None:
          if not FURB.exists(): raise SystemExit(f"{FURB} is not built")
          self.daemon = subprocess.Popen([self.furb, "serve"], cwd=self.home, env=self.env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=open(self.home / "faults", "a"), start_new_session=True)
      raise
    return link
  def serves(self):
    """The process of the daemon, by who holds the other end of its socket."""
    with socket.socket(socket.AF_UNIX) as link:
      try:  # it can die between these two
        link.connect(str(self.home / "socket"))
        return struct.unpack("i", link.getsockopt(0, 2, 4))[0] if sys.platform == "darwin" else struct.unpack("3i", link.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))[0]
      except OSError: return 0
  def kill(self, what="daemon"):
    if what == "window": return self.windows.pop().end()
    if what == "all": return self.sweep()
    if what == "link" and self.link_: self.link_.over, self.link_ = True, None  # so nobody begins the daemon again
    with contextlib.suppress(ProcessLookupError): (pid := self.serves()) and os.kill(pid, signal.SIGKILL)
    # It lives for some 40 ms more. A `sqlite3` that closes the index before its end leaves its log there, which the next furb folds in: the file has other bytes then
    while pid and re.match("[^Z]|Z.*l", subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()): pass  # on Linux it is a zombie whose threads, by the `l`, still hold its files
  def kills(self, times):
    def go():
      while not self.serves() and self.at.exists(): time.sleep(0.05)
      for _ in range(times):
        time.sleep(random.random() * 0.6)
        self.kill()
    self.killer = threading.Thread(target=go, daemon=True)
    self.killer.start()
  def holds_back(self, n, line):
    """One side alone stands still for a moment of chance, so what it gives comes behind what the others give, an order that twelve on one slow core never show. A step that promises a time waits until nobody does."""
    (verb, _, within), busy = line.split(" ")[0].partition("/"), self.hand and self.hand.is_alive()
    if verb in ("quick", "still", "calm", "moves", "reads", "kill", "wait", "passes") or verb != "holds" and within and float(within) < 10:
      if busy: self.hand.join(); time.sleep(0.5)
    elif not busy and verb not in ("model", "file", "set") and (how := next((one for one in HELD.split(",") if one.split(":")[0] == str(n)), "") if HELD else f"{n}:{random.choice(('daemon', 'window', 'model', 'command'))}:{random.uniform(0.3, 2):.2f}:{random.choice((0, 0, 0.05, 0.3))}" * (random.random() < 0.6)):
      self.hand = threading.Thread(target=self.halts, args=(how, *how.split(":")[1:]), daemon=True)
      self.hand.start()
  def halts(self, how, side, seconds, later):
    time.sleep(float(later))
    end, stood = time.monotonic() + float(seconds), set()
    try:
      while (left := end - time.monotonic()) > 0:
        those = {self.serves()} - {0} if side == "daemon" else {one.process.pid for one in self.windows[-1:]} if side == "window" else {pid for pid, said in theirs(self.at).items() if "FURB_JOB=" in said and ("/scripted/" in said) == (side == "model")}
        stood |= (new := those - stood)
        signs(signal.SIGSTOP, new)
        time.sleep(left if stood and side in ("daemon", "window") else min(left, 0.03))  # a command is met as it begins
    finally: signs(signal.SIGCONT, stood)
    if stood: self.held.append(how)
  def logs(self):
    """The newest rows of each log behind a window, since no page says what came between two of its rows."""
    for log in self.home.glob("sessions/*/log") if self.windows else ():
      try:
        with contextlib.closing(sqlite3.connect(log, timeout=2)) as db: rows = [(row, at, re.sub(r'{"the text":"(\w{64})"}', lambda one: json.dumps((db.execute("select substr(text, 1, 120) from text where sha = ?", one.groups()).fetchone() or one)[0]), said)[:120]) for row, at, said in db.execute("""select row, at - (select max(at) from log), said from log where kind not in ('set', 'clock', 'commands') and said not like '["told","first%' order by row desc limit 24""")]
      except sqlite3.Error as why: rows = [(0, 0, why)]
      yield "\n".join([f"the log of {log.parent.name}, in seconds before its last row:", *(f"{row} {at:.1f} {said}" for row, at, said in rows[::-1])])
    if self.windows and (asked := self.home / "plays/asked").exists():
      rows = [(json.loads(one), re.findall(r"(reply\d+), ", one)) for one in asked.read_text().splitlines()]
      yield "\n".join(["who was asked, in seconds before the last ask, and for which reply:", *(f"{one['who']} {one['at'] - rows[-1][0]['at']:.1f} {(of or ['-'])[-1]}" for one, of in rows)])
  @functools.cached_property
  def pace(self):
    """How much longer all takes now than on a machine at rest, by the start of a Python, up to 8. Who has one core alone shares it with eleven, as `--times` lays them, and in a moment where they rest that start is as quick as ever."""
    if hasattr(os, "sched_getaffinity") and len(os.sched_getaffinity(0)) == 1: return 8
    begun = time.monotonic()
    subprocess.run([sys.executable, "-Sc", ""])
    return min(8, max(1, (time.monotonic() - begun) / 0.02))
  def until(self, holds, seconds, why):
    begun, seconds = time.monotonic(), min(seconds, 5) if FURB.parent.name == "deaf" else seconds  # a furb with nobody in it answers at once or never
    while not (got := holds()):
      self.raises()
      if time.monotonic() - begun > seconds * self.pace:
        del self.pace  # others may have begun since it was taken
        if time.monotonic() - begun > seconds * self.pace: raise Red(why() if callable(why) else why)
      time.sleep(0.05)  # at 0.02 five plays took three cores to look
    return got
  def raises(self):
    """A part of the window that failed is red also where it stood for a moment alone, inside of a long wait."""
    if self.wary and isinstance(self.face, Window) and (fell := re.search(r"✗ [A-Za-z]\S* of [a-z]\S* failed.*", self.face.text())): raise Red(f"a part of the window raised: {fell[0]}")
  def asks(self): return [json.loads(one.read_text()) for one in sorted(self.model.glob("ask*.json"))[-1:]]
  def given(self): return " ".join(" ".join(text for _, text in ask["history"]).split()) if (ask := next(iter(self.asks()), None)) else ""
  def clip(self):
    got = [base64.b64decode(one).decode(errors="replace") for one in re.findall(rb"\x1b\]52;c?;([A-Za-z0-9+/=]+)", self.face.wrote)]
    return " ".join([*got, (self.at / "clip").read_text() if (self.at / "clip").exists() else ""])
  def step(self, line):
    if re.search(r"leep.4\d*\[", line): raise Red("write each number of a sleep whole, as `leep 4776|leep 4777`: only a whole one gets the number of this play, and `477[67]` finds the sleep of a play beside it")
    line = re.sub(r"(leep.4\d{3})(?![\d.])", rf"\1.{self.at.stat().st_ino % 9999}", line)  # so none finds that of a play beside it
    line = re.sub(r"(?<=HIN )\d+", lambda n: f"{min(390, int(n[0]) * World.pace.func(self)):.0f}", line)
    for n, name in [*enumerate(self.names, 1), *SHORT.items(), ("P", str(self.folder)), ("R", os.environ.get("STILL", str(root))), ("T", str(root))]: line = re.sub(rf"\${n}(?!\w)", lambda _: name, line)
    verb, _, rest = line.partition(" ")
    verb, _, seconds = verb.partition("/")
    was, self.was = self.was, ""
    if self.failed and verb not in ("see", "once", "gone", "state"): raise Red(f"this failed, and no step reads it: {self.failed}")
    self.failed = ""
    if verb in ("see", "gone", "state"): rest = " ".join(rest.split())  # as the text in which it is sought
    if self.windows and not isinstance(self.face, Window) and verb in ("type", "send", "paste", "key", "press", "menu", "drag", "point", "wheel", "size"): self.face = self.windows[-1]  # what he does he does in a window, also behind a step by another face
    seconds, shows = float(seconds or (5 if verb in ("still", "calm", "moves") else 20)), lambda: " ".join(self.face.text().replace("▐", " ").split())  # the bar of a long page stands between its rows
    if hasattr(self, "killer") and verb in ("see", "holds", "raw", "read"): seconds = max(seconds, 20)  # no bound of a promise holds where furb dies by chance
    if "--slow" in sys.argv and verb in ("key", "press", "menu", "drag", "wheel") and isinstance(self.face, Window): time.sleep(0.6); self.before = " ".join(self.face.text().replace("▐", " ").split())
    elif verb == "see" and rest in getattr(self, "before", ""): raise Red(f"STALE before its act: {rest}")
    elif verb not in ("model", "file"): self.before = ""
    match verb:
      case "model":
        self.programs += 1
        (self.model / f"next{self.programs:03}").write_text(rest.replace("\\n", "\n") + "\n")
      case "open":
        self.face = Window(self, *rest.split())
        self.windows.append(self.face)
        time.sleep(min(seconds, 1))  # as a person looks first
      case "window": self.face = self.windows[int(rest) - 1]
      case "type":
        if self.windows: self.was = self.face.text(); self.face.put(rest)
      case "quick":  # one letter alone also waits for the machine, and all of them only for furb
        took = []
        for n, letter in enumerate(rest, 1): self.step(f"gone/0 {rest[:n]}"); took.append(-time.monotonic()); self.step(f"type {letter}"); self.step(f"see {rest[:n]}"); took[-1] += time.monotonic()
        if min(took) > seconds * self.pace: raise Red(f"no letter of {rest} shows within {seconds} s, but after {' '.join(f'{one:.2f}' for one in took)}")
      case "send":
        self.step(f"type {rest}"); self.step(f"key/{seconds} enter")
      case "begin": self.step(f"do {json.dumps({'do': 'begin', 'folder': str(self.folder), 'name': rest})}")
      case "in" | "set":
        name, _, rest = rest.partition(": " if verb == "in" else " ")
        what, _, text = rest.partition(" ")
        self.step("do " + json.dumps({"do": what, "in": name, {"say": "text", "run": "code"}[what]: text.replace("\\n", "\n")} if verb == "in" else {"do": verb, "name": name, "value": json.loads(rest), "place": "person"}))
      case "paste": self.face.put("\x1b[200~" + rest.replace("\\n", "\n") + "\x1b[201~")
      case "key":
        if was and rest[:5] == "enter": self.until(lambda: self.face.text() != was, seconds, "nothing shows what he types"); time.sleep(0.06)  # in one read with the words it is no key
        for name in rest.split(): self.face.key(name)
      case "press" | "menu" | "drag" | "point":
        far, rest = re.match(r"(?:([+-]\d+) )?(.*)", rest).groups()
        find = lambda: self.until(lambda: self.face.at(rest), seconds or 20, f"nothing to press, or no longer: {rest}")
        where, since = find(), time.monotonic()
        vars(self).pop("pace", None)
        slow = max(1, self.pace / 2) if seconds else 0  # so much later a busy machine draws what moves, and press/0 has no time to ask
        for _ in range(int(60 * slow) * (verb != "drag")):  # a person meets what stands still, and what came under his hand takes no press
          if time.monotonic() - since > 0.45 * slow: break
          time.sleep(0.05)
          if (at := find()) != where: where, since = at, time.monotonic()
        x, y = where
        by, half = 2 * (verb == "menu"), len(rest) // 2
        if verb == "drag":
          (x, y), (to, end) = ends = [(x - half, y), (x - half + len(rest) - 1, y)] if not far else sorted([(x - half, y), (x - half, y + abs(int(far)))], reverse=far[0] == "-")
          self.face.put(f"\x1b[<0;{x};{y}M" + "".join(f"\x1b[<32;{at};{row}M" for at, row in [((x + to) // 2, (y + end) // 2), ends[1]]) + f"\x1b[<0;{to};{end}m")
        else: self.face.put(f"\x1b[<35;{x};{y}M" if verb == "point" else f"\x1b[<{by};{x};{y}M\x1b[<{by};{x};{y}m")
      case "wheel":
        way, times, *over = rest.split(" ", 2)
        x, y = self.until(lambda: self.face.at(over[0]), seconds, f"nothing to turn: {over[0]}") if over else (self.face.wide // 3, self.face.high // 2)
        self.face.put(f"\x1b[<{64 + (way == 'down')};{x};{y}M" * int(times))
      case "size":
        if rest == f"{self.face.wide}x{self.face.high}": return
        since = len(self.face.wrote)
        self.face.size(rest)
        self.until(lambda: re.search(rb"(?s)(2J|\x1b\[1;1H.*\x1b\[%d;1H).*2026l" % self.face.high, self.face.wrote[since:]), 5, "it draws nothing in its new size")  # a key before that meets the old one
      case "say" | "run" | "do":
        self.face = self.link
        words = json.loads(rest) if verb == "do" else {"do": verb, {"say": "text", "run": "code"}[verb]: rest.replace("\\n", "\n")}
        self.link.ask(**words)
      case "$":
        try: got = subprocess.run([DASH, "-uc", rest], cwd=self.folder, env=self.env, capture_output=True, text=True, errors="replace", timeout=400)
        except subprocess.TimeoutExpired as slow:
          self.told.append("it had written: " + b"".join(filter(None, (slow.stdout, slow.stderr)))[-900:].decode(errors="replace"))
          raise
        if "parameter not set" in got.stderr: raise Red(f"a name that nothing sets: {got.stderr.strip()}")
        wrote = f"{got.stdout}{got.stderr}\nexit {got.returncode}"
        self.failed = f"$ {rest}\n{wrote[-900:]}" if got.returncode else ""
        self.face = type("Shell", (), {"text": lambda _: wrote, "now": lambda _: wrote, "once": lambda _, text: wrote.count(text)})()
      case "try": self.step(f"$ python3 -B $R/kits/providers/check.py {rest}")
      case "holds":
        ran = []
        def holds():
          ran[:] = [subprocess.run([DASH, "-uc", rest], cwd=self.folder, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=60 * self.pace)]
          return not ran[0].returncode
        try: self.until(holds, seconds, f"it never holds: {rest}")
        except Red:
          self.told.append(f"its last output, with exit {ran[0].returncode}: {ran[0].stdout[-900:]}")
          raise
      case "clip": self.until(lambda: rest.replace("\\n", "\n") in self.clip(), seconds, lambda: f"it lies in no clipboard: {rest}, but {self.clip()[-200:]!r}")
      case "raw": self.until(lambda: re.search(rest.encode(), self.face.wrote), seconds, f"the window never writes {rest}")
      case "state": self.until(lambda: rest in " ".join(self.face.now().split()), seconds, f"it is not so now: {rest}")
      case "see": self.until(lambda: rest in shows(), seconds, lambda: f"it never shows: {rest}{folded(rest, self.face.text())}")
      case "gone": self.until(lambda: rest not in " ".join(self.face.now().split()), seconds, f"it still shows: {rest}")
      case "once":
        for seconds in seconds, 0: self.until(lambda: self.face.once(rest) == 1, seconds, lambda: f"it shows {self.face.once(rest)} times: {rest}"); time.sleep(0.5)  # an act can take the other away late
      case "still":
        self.face.went, self.face.watch = [], rest
        time.sleep(seconds)
        went, self.face.watch = self.face.went, ""
        while went and went[-1] is None: went.pop()  # it went out at the top
        if not went or None in went: raise Red(f"for a moment it stood nowhere, or nothing was drawn: {rest}")
        if len({b > a for a, b in zip(went, went[1:]) if a != b}) > 1: raise Red(f"it went up and down: {rest}")
      case "moves" | "calm":
        looks, end = set(), time.monotonic() + seconds
        while time.monotonic() < end:
          if at := self.face.at(rest): looks.add((at, *(sign.fg for sign in self.face.signs(rest, *at))))
          time.sleep(0.02)
        if (len(looks) > len({at for at, *_ in looks})) != (verb == "moves") or not looks: raise Red(f"its letters had {len(looks)} looks: {rest}")
      case "unlike":
        ink = lambda text: (at := self.face.at(text)) and (sign := self.face.signs(text, *at)[0]) and (sign.fg, sign.bg, sign.reverse, sign.blink)
        one, two = rest.split(" | ")
        self.until(lambda: ink(one) and ink(two) and ink(one) != ink(two), seconds, f"one of them is not there, or both look alike: {rest}")
      case "reads":
        least, _, of = rest.partition(" ")
        if bad := self.face.faint(float(least or 3), of): raise Red(f"too faint to read: {bad}")
      case "name": self.names.append(self.until(lambda: re.search(rest, shows()), seconds, f"nothing is named {rest}")[1])
      case "read": self.until(lambda: rest in self.given(), seconds, f"the model never reads: {rest}")
      case "unread":
        if rest in self.given(): raise Red(f"the model reads: {rest}")
      case "file":
        (at := self.folder / rest.split()[0]).parent.mkdir(parents=True, exist_ok=True)
        at.write_text(rest.partition(" ")[2].replace("\\n", "\n"))
      case "walk": self.walk(*map(int, rest.split()))
      case "kill": self.kill(rest or "daemon")
      case "kills": self.kills(int(rest))
      case "service" | "answers" | "passes" | "grows" | "anew" | "spends":
        if why := getattr(self.service, verb)(rest): raise Red(why)
      case "fills":
        for one in "answers run seq -f %020g 2000", "answers says It counts 2000 rows.", "say How many rows are there?", "see/20 It counts 2000 rows": self.step(one)
      case "wait": time.sleep(float(rest))
      case _: raise Red(f"no such step: {line}")
  def walk(self, steps, seed):
    dice, went = random.Random(seed), []
    for n in range(steps):
      cells = [(x, y) for y, row in enumerate(self.face.screen.display, 1) for x, one in enumerate(row, 1) if one not in " │─"]
      (x, y), names = dice.choice(cells or [(1, 1)]), [*KEYS, *(f"ctrl+{one}" for one in "abefghjklnoprstuvwxy"), "?", "/"]
      match what := dice.choices(("key", "press", "menu", "type", "wheel", "size"), (9, 9, 2, 3, 2, 1))[0]:
        case "key": self.face.key(which := dice.choice(names))
        case "press" | "menu": self.face.put(f"\x1b[<{2 * (what == 'menu')};{x};{y}M\x1b[<{2 * (what == 'menu')};{x};{y}m"); which = self.face.screen.display[y - 1][max(0, x - 9):x + 9].strip()
        case "type": self.face.put(which := dice.choice(("Hello", "/", "@", "a.py", "yes", "2", "\u00e4\u6f22\U0001f642", "x" * 200)))
        case "wheel": self.face.put(f"\x1b[<{(which := dice.choice((64, 65)))};{x};{y}M" * 5)
        case "size": self.face.size(which := dice.choice(("120x40", "70x28", "40x12", "200x60")))
      went.append(f"{what} {which}")
      time.sleep(dice.choice((0.02, 0.02, 0.2)))
      if self.face.process.poll(): raise Red(f"the window broke at step {n}: {went[-6:]}")
      if self.face.process.returncode == 0: self.step(f"open {self.face.wide}x{self.face.high}")
    self.face.size("120x40")
    self.step("key " + "esc " * 8 + "ctrl+u")
    self.face.put("zebra")
    self.until(lambda: "zebra" in re.sub(r"[\s▕]", "", self.face.text()), 9, f"it takes no words any more: {went[-12:]}")
  def end(self):
    if self.hand: self.hand.join()
    if self.link_: self.link_.over = True
    for one in self.windows: one.end()
    self.kill()
    self.sweep()
    shares(self.cache / "made", CACHE / "made")
    clears(self.at)
  def sweep(self):
    self.kill()
    sweeps(self.at)

class Story:
  """One line of check/stories.toml: `owner way hour | what he has`, where `real` and `9` go without saying, and its play below it."""
  def __init__(self, name, text):
    head, self.steps = steps_of(text)
    (self.who, self.way, hour), self.says = head.split(" | ")[0].split(), head.split(" | ", 1)[1]
    self.name, self.hour = name, int(hour)
    verbs = [re.split(r"[ /]", one)[0] for one in self.steps]
    if "gone" in verbs and not {"see", "state", "read"} & {*verbs[:verbs.index("gone")]}: self.steps = ["blind, since a fault shows nothing either: let it `see` something before it says `gone`"]
    code = "\n".join(one for one in self.steps if one[:6] == "model ")
    early = [words for one in self.steps if one[:5] == "holds" for _, words in re.findall(r"""furb log .*?grep (?:-F )?(['"])(.+?)\1""", one) if words in code]
    if early: self.steps = [f"early, since the log holds the code of a reply before that code runs: seek `began say.*{early[0]}`"]
    bare = [one for one in self.steps if re.fullmatch(r"gone(/\S+)? [\d ]+", one)]
    if bare: self.steps = [f"chance, since the folder of a play can hold the number of `{bare[0]}`: seek it with a word beside it"]
    inner = [one for one in self.steps if name[:5] == "days." and re.search(r"sqlite3|\$TWO|/index|/heap|(sessions|projects|jobs|check|crates)/|transcript", one)]
    if inner: self.steps = [f"inside, since a day gives keys, words, files and a kill alone and judges what comes out, so it holds whatever changes in there: {inner[0]}"]

def stories():
  those = tomllib.loads((root / "check/stories.toml").read_text())
  return sorted((Story(f"{part}.{key}", text) for part, rows in those.items() for key, text in rows.items()), key=lambda one: one.hour)

def play(story, kills=0, tell=lambda line: None, kits=()):
  """Why it is red, or nothing. FURB_KITS names folders of kits that are on in each play, with a colon between them, and kits those of this one."""
  if story.way == "model": return "only a real model shows it, and no test asks one, since that costs", ""
  world, line = World(story.way, kits), ""
  world.wary = not any(one[:3] == "see" and "failed" in one for one in story.steps)
  try:
    if kills: world.kills(kills)
    for n, line in enumerate(story.steps, 1):
      tell(line)
      if HELD is not None: world.holds_back(n, line)
      world.step(line)
      world.raises()
    world.step("wait 0")  # the last may fail
  except (Red, SystemExit, OSError, subprocess.TimeoutExpired, AttributeError, IndexError) as fault:
    shown = getattr(world.face, "brief", getattr(world.face, "text", str))()  # few tokens
    shown = re.sub(r"(?m)^(.+)(\n\1$)+", r"\1 (again and again)", shown)
    faults = (world.home / "faults").read_text()[-600:] if (world.home / "faults").exists() else ""
    return f"at `{line}`: {fault}", "\n".join([shown[-4000:], faults, *world.told, *world.logs(), "What stood still plays again by --held=" + ",".join(world.held) if world.held else ""])
  finally: world.end()

def tells(name, says, why="", as_="RED"):
  """Says how a story of a kit stands, in the one form that the wall counts: `holds: NAME | WORDS`, or RED, BLIND or `not played:` with why below it."""
  print(f"{as_ if why else 'holds:'} {name} | {says}" + f"\n{why}" * bool(why), flush=True)

def which_furb():
  """The program that plays and from when it is, with what was committed since in what it is built of: of that it shows nothing."""
  built = FURB.stat().st_mtime
  since = subprocess.run(["git", "log", "--min-parents=1", f"--since=@{built:.0f}", "--format=", "--name-only", "--", "crates", ":!*.md", ":!crates/*/tests", ":!crates/furb-client/widgets", ":!crates/furb-agent/text", ":!crates/furb-agent/interpreter/*.py"], cwd=root, capture_output=True, text=True).stdout.split()
  later = [one for one in dict.fromkeys(since) if (root / one).exists() and (root / one).stat().st_mtime > built]  # one that was built before its commit is in it
  return f"played on {FURB}, of {time.strftime('%d %B, %H:%M', time.localtime(built))}" + (f"\nIt is OLDER than {later[0]}{f' and {len(later) - 1} more' * (len(later) > 1)}, of which it shows nothing: `cargo build` first" if later else "")

def stills():
  """Plays what stands now, whatever others write or build meanwhile."""
  global FURB
  if "STILL" in os.environ: return
  shutil.copytree(root, still := pathlib.Path(tempfile.mkdtemp(prefix="fw"), "furb"), symlinks=True, ignore=shutil.ignore_patterns("target", ".git"))
  (still / ".git").write_text(f"gitdir: {root}/.git")
  (still / "interpreter").unlink(missing_ok=True)
  shutil.copytree(CACHE / "interpreter", still / "interpreter", ignore=lambda _, names: {*names} - {"interpreter.wasm", "library.json"})  # where a release has it
  for one in (CACHE / "made").glob("*.cwasm"): shutil.copy2(one, still / "interpreter")  # and what is compiled beside it
  (still / "target/debug").mkdir(parents=True)
  FURB = pathlib.Path(shutil.copy2(FURB, still / "target/debug/furb"))
  os.environ |= {"FURB_PLAYED": str(FURB), "STILL": str(still)}

def prove(kit, laws):
  """The stories of a kit that only the real furb shows: {name: (`KIT way hour | words` and its steps, (old, new))}. Each is green as the kit stands, and red once old is new in a copy of it."""
  def law(name):
    (text, (old, new)), as_ = laws[name], "RED"
    story = Story(name, text)
    with tempfile.TemporaryDirectory() as at:
      copy = shutil.copytree(pathlib.Path(kit).expanduser(), pathlib.Path(at, named(kit)), ignore=LEFT)
      if why := play(story, kits=[copy]): why, as_ = "\n".join(why), as_ if story.way != "model" else "not played:"
      elif touched.ONCE: pass
      elif not (there := [one for one in copy.rglob("*.py") if one.name != "check.py" and old in one.read_text()]): why = f"no file of the kit has {old!r}"
      else:
        for one in there: one.write_text(one.read_text().replace(old, new))
        if not play(story, kits=[copy]): why, as_ = f"it is green with {new!r} for {old!r} too", "BLIND"
    return name, story.says, why, as_
  stills()
  those = touched.chosen(kit, {name: (text, faults) for name, (text, *faults) in laws.items()})
  with concurrent.futures.ThreadPoolExecutor(3) as pool: bad = [one[0] for one in pool.map(law, those) if tells(*one) or one[2] and one[3] != "not played:"]
  if bad: sys.exit(1)

if __name__ == "__main__":
  asked, all_, bad = [one for one in sys.argv[1:] if one[0] != "-"], stories(), 0
  print(said := which_furb())
  old = ", by a furb that is OLDER, as the first line says" * ("OLDER" in said)  # who reads the end alone took this for a proof
  stills()
  for word in asked or [""]:
    if not (those := [one for one in all_ if one.name.startswith(word)] if word else []): sys.exit(f"no story is named {word!r}. Near it: {', '.join(difflib.get_close_matches(word, [one.name for one in all_], 5, 0.3))}")
    for story in those:
      print(f"{story.name}: {story.says}")
      if "--slow" in sys.argv and not any(re.match("key|send|press|menu|drag|wheel", step) for step in story.steps): print("green: no hand of his is in it, before which --slow rests"); continue
      if HELD is not None and (story.way == "count" or re.search(HALTS, "\n".join(story.steps))): print("green: it stops something itself, so --held lets it be"); continue
      why = play(story, 5 if "--kills" in sys.argv else 0, lambda line: print("  " + line, flush=True)) if story.steps or story.way == "model" else ("it has no play yet: write its steps below it in check/stories.toml", "")
      print(f"RED {why[0]}{old}\n{why[1]}" if why else f"green{old}")
      bad += bool(why)
  sys.exit(bool(bad))
