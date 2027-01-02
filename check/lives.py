"""The page of real sessions, by the widgets alone.

uv run -q --no-project -p 3.14 python -B check/lives.py [WORD ..]    the MANY that spoke last in $FURB_HOME, or those whose name holds a word
When all hold it plants faults. It asks for rows alone, so no session wakes or counts as read."""
import contextlib, json, os, pathlib, re, subprocess, sys, threading, time
import hands

MANY, ROWS, MOST = 40, 1000, 0.5  # sessions, rows of each, seconds of a step at most
KEYS = ["pageup"] * 6 + ["end", "ctrl+f", "e", "up", "esc", "ctrl+p", "esc", "ctrl+b", "ctrl+b", "f2", "esc", "f3", "esc", "f4", "pagedown", "pageup", "esc"]
PLANTS = {"in his context": ((f"{hands.Widgets}/context.py", "  if me.linked: known.at = now_", "  if got: raise ValueError('in his context')\n  if me.linked: known.at = now_"),), "planted": ((hands.Parts, "def unsent():", "def unsent():\n  raise ValueError('planted')"),), "of the processor": ((hands.Parts, "def unsent():", "def unsent():\n  import time\n  end = time.process_time() + 2 * ('slow_' not in globals())\n  globals()['slow_'] = 1\n  while time.process_time() < end: pass"),)}
VIEWS = "changes", "kits", "config", "usage", "tasks", "context", "doctor", "skills", "decisions"
LONG = []
HOME = pathlib.Path(os.environ.get("FURB_HOME") or "~/.furb/home").expanduser()
LOOK = json.loads(re.search(r'const LOOK: &str = (".*");', (hands.ROOT / "crates/furb-daemon/src/kits.rs").read_text())[1])

def nothing(why): sys.exit(print(f"No real session was judged: {why}"))

def asked(*lines):
  """What the daemon of this person answers to these lines. An older one that knows them not holds no new furb back."""
  got, end = {}, time.monotonic() + 60
  while len(got) < len(lines) and time.monotonic() < end:  # a daemon that goes over to a newer furb ends its links, and the next one answers within seconds
    with contextlib.suppress(OSError), subprocess.Popen(["furb", "link"], stdin=-1, stdout=-1, stderr=-3, text=True, env=os.environ | {"FURB_HOME": str(HOME)}) as link:  # its socket is shut for the commands of an agent
      late = threading.Timer(60, link.kill); late.start()
      print(*(json.dumps({**line, "key": f"lives.{n}"}) for n, line in enumerate(lines)), sep="\n", file=link.stdin, flush=True)
      for line in link.stdout:
        (kind, x), = json.loads(line).items()
        if kind in ("given", "refused"): got[x["key"]] = x
        if len(got) == len(lines): break
      late.cancel(); link.kill()
    if len(got) < len(lines): time.sleep(1)
  if len(got) < len(lines): nothing("no daemon answered in time")
  if lines[0]["do"] != "look" and (whys := [x["why"] for x in got.values() if "why" in x]): nothing(f"the daemon refused, {whys[0]}")
  return [got[f"lives.{n}"].get("value") for n in range(len(lines))]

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
        h.gives["context"], h.row = context, newest(page); h.state()  # by this row it knows which programs are over, else all run at once
      LONG.append(took := time.process_time() - begun)
      if took > MOST: return f"{act} {'its rows' if act == 'told' else what or 'a window'} took {took:.1f} s of the processor"
  except AssertionError as why: return str(why)

def look(kit, name, words, folder):
  """By the kit beside these widgets, as both come to him: the rows of the running daemon can differ."""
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
      h.types(f"/{name}"); h.rest(); h.key("enter"); h.rest(); assert not (said := h.of("say")), f"{said} went to the agent"
      h.key("pagedown", "down", "enter"); h.rest(); h.key("esc", "esc", "esc", "ctrl+u"); h.rest()
  except AssertionError as why: return f"/{name}: {why}"

def main():
  words = sys.argv[1:]
  those = [one for one in asked({"do": "sessions", "folder": None, "ended": True})[0] if not words or any(word in one["name"] for word in words)]
  those = sorted(those, key=lambda one: -one["last"])[:MANY]
  pages = [asked({"do": "past", "in": one["id"], "before": 1 << 53, "most": ROWS}, {"do": "context", "in": one["id"]}) for one in those]  # one by one, since the daemon lets go of who has 16 MB unread
  if not pages: nothing("none is there")
  kits = [str(one.parent) for one in sorted(hands.ROOT.glob("kits/*/window.py"))]
  longest = max(pages, key=lambda page: len(page[0]["rows"]))
  opens = lambda *change: views(those[pages.index(longest)], longest[0], change)  # on the first page of a new session enter sends what he picks there
  red = [f"RED {one['name']}: {why}" for one, page in zip(those, pages) if (why := lives(page, (), kits))] + [f"RED {why}" for why in [opens()] if why]
  print("\n".join([*red, f"{len(pages)} real sessions of up to {len(longest[0]['rows'])} rows, {len(red)} red, the longest step {max(LONG):.3f} s"]))
  if red: sys.exit(1)
  fullest = max(pages, key=lambda page: len(page[1] or ()))
  seen = {name: lives(fullest if name == "in his context" else longest, change) for name, change in PLANTS.items() if fullest[1] or name != "in his context"}  # a new session holds no context
  seen["/kits of furb failed"] = opens((f"{hands.Widgets}/settings.py", 'show_view("Kits"', 'show_view("Nowhere"'))
  if blind := [name for name, why in seen.items() if name not in (why or "")]: sys.exit(f"It is blind to a planted fault: {', '.join(blind)}")
  print(*(f"A planted fault is seen: {why}" for why in seen.values()), sep="\n")

if __name__ == "__main__": main()
