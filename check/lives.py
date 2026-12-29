"""The page of real sessions, by the widgets alone: their rows hold what no made-up session has.

uv run -q --no-project -p 3.14 python -B check/lives.py [WORD ..]    the MANY that spoke last in $FURB_HOME, or those whose name holds a word
When all hold it plants a widget that raises, there and in the context, and one that computes too long.

It asks for rows alone, so no session wakes and nothing counts as read."""
import contextlib, json, os, pathlib, re, socket, subprocess, sys, time
import hands

MANY, ROWS, MOST = 40, 1000, 0.5  # sessions, rows of each, and the seconds of a step at most
KEYS = ["pageup"] * 6 + ["end", "ctrl+f", "e", "up", "esc", "ctrl+p", "esc", "ctrl+b", "ctrl+b", "f2", "esc", "f3", "esc", "f4", "pagedown", "pageup", "esc"]
# By the words that name it.
PLANTS = {"in his context": ((f"{hands.Widgets}/context.py", "  if me.linked: known.at = now_", "  if got: raise ValueError('in his context')\n  if me.linked: known.at = now_"),), "planted": ((hands.Parts, "def unsent():", "def unsent():\n  raise ValueError('planted')"),), "of the processor": ((hands.Parts, "def unsent():", "def unsent():\n  import time\n  end = time.process_time() + 2 * ('slow_' not in globals())\n  globals()['slow_'] = 1\n  while time.process_time() < end: pass"),)}
VIEWS = "changes", "kits", "config", "usage", "tasks", "context", "doctor", "skills", "decisions"
LONG = []
HOME = pathlib.Path(os.environ.get("FURB_HOME") or "~/.furb/home").expanduser()
LOOK = json.loads(re.search(r'const LOOK: &str = (".*");', (hands.ROOT / "crates/furb-daemon/src/kits.rs").read_text())[1])

def nothing(why): sys.exit(print(f"No real session was judged: {why}"))

def asked(*lines):
  """What the daemon of this person answers to these lines. An older one that knows them not holds no new furb back."""
  link, got = socket.socket(socket.AF_UNIX), {}
  link.settimeout(60)
  try:
    link.connect(str(HOME / "socket"))
    link.sendall("".join(json.dumps({**line, "key": f"lives.{n}"}) + "\n" for n, line in enumerate(lines)).encode())
    for line in link.makefile():
      (kind, x), = json.loads(line).items()
      if kind == "refused" and lines[0]["do"] != "look": nothing(f"the daemon refused, {x['why']}")
      if kind in ("given", "refused"): got[x["key"]] = x.get("value")
      if len(got) == len(lines): return [got[f"lives.{n}"] for n in range(len(lines))]
  except OSError as why: nothing(f"no daemon answered, {why}")
  nothing("the daemon ended")

def newest(page): return max((row["row"] for row in page["rows"]), default=0)

def lives(page, change=(), kits=()):
  page, context = page
  h = None
  try:
    for act, what in [("open", ""), ("told", {"rows": {**page, "in": "main"}}), *(("key" if key[1:] else "type", key) for key in KEYS)]:
      begun = time.process_time()
      if h: h.step([act, what])
      else:
        h = hands.Hand(change, kits)
        h.gives["context"], h.row = context, newest(page); h.state()  # by this row it knows which programs are over: without it all of them run at the same time
      LONG.append(took := time.process_time() - begun)
      if took > MOST: return f"{act} {'its rows' if act == 'told' else what or 'a window'} took {took:.1f} s of the processor"
  except AssertionError as why: return str(why)

def look(kit, name, words, folder):
  """By the kit beside these widgets, as both come to him: the daemon that runs has that of the furb before, whose rows can have another form."""
  at = next((root for root in (hands.ROOT, HOME) if (root / "kits" / kit / "look.py").exists()), HOME) / "kits" / kit
  with contextlib.suppress(subprocess.TimeoutExpired, IndexError):  # late, or it raised
    got = subprocess.run(["python3", "-B", "-c", LOOK], input=json.dumps([str(at), name, words, folder]), stdout=-1, stderr=-3, text=True, timeout=10, env=os.environ | {"FURB_HOME": str(HOME), "FURB_ROOT": str(hands.ROOT)})
    return json.loads(got.stdout.splitlines()[-1])

class Real(hands.Hand):
  def hears(self, line):
    if line["do"] not in ("look", "settings"): return super().hears(line)
    return [{"given": {"key": line["key"], "value": look(line["kit"], line["name"], line["words"], self.at) if line["do"] == "look" else asked({**line, "in": self.real})[0]}}]

def views(one, page, change=()):
  """The view of a command that fails with all kits of this person, or does not open."""
  Real.real, Real.at, name = one["id"], one["folder"], "the first page"
  try:
    h = Real(change, [str(at.parent) for root in (hands.ROOT, HOME) for at in sorted(root.glob("kits/*/window.py"))])
    h.row = newest(page)  # what he sends here comes behind them
    h.state(cwd=one["folder"]); h.step(["told", {"rows": {**page, "in": "main"}}])
    for name in VIEWS:
      h.types(f"/{name}"); h.rest(); h.key("enter"); h.rest(); assert not h.of("say"), "it went to the agent"
      h.key("pagedown", "down", "enter"); h.rest(); h.key("esc", "esc", "esc", "ctrl+u"); h.rest()
  except AssertionError as why: return f"/{name}: {why}"

def main():
  words = sys.argv[1:]
  those = [one for one in asked({"do": "sessions", "folder": None, "ended": True})[0] if not words or any(word in one["name"] for word in words)]
  those = sorted(those, key=lambda one: -one["last"])[:MANY]
  pages = [asked({"do": "past", "in": one["id"], "before": 1 << 53, "most": ROWS}, {"do": "context", "in": one["id"]}) for one in those]  # one by one, since the daemon lets go of who has 16 MB unread
  if not pages: nothing("none is there")
  kits = [str(one.parent) for one in sorted(hands.ROOT.glob("kits/*/window.py"))]
  red = [f"RED {one['name']}: {why}" for one, page in zip(those, pages) if (why := lives(page, (), kits))] + [f"RED {why}" for why in [views(those[0], pages[0][0])] if why]
  print("\n".join([*red, f"{len(pages)} real sessions of up to {max(len(page['rows']) for page, _ in pages)} rows, {len(red)} red, the longest step {max(LONG):.3f} s"]))
  if red: sys.exit(1)
  longest, fullest = max(pages, key=lambda page: len(page[0]["rows"])), max(pages, key=lambda page: len(page[1] or ()))
  seen = {name: lives(fullest if name == "in his context" else longest, change) for name, change in PLANTS.items() if fullest[1] or name != "in his context"}  # a new session holds no context
  seen["/kits of furb failed"] = views(those[0], pages[0][0], ((f"{hands.Widgets}/settings.py", 'show_view("Kits"', 'show_view("Nowhere"'),))
  if blind := [name for name, why in seen.items() if name not in (why or "")]: sys.exit(f"It is blind to a planted fault: {', '.join(blind)}")
  print(*(f"A planted fault is seen: {why}" for why in seen.values()), sep="\n")

if __name__ == "__main__": main()
