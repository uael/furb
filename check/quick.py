"""quick: what an open change breaks, in half a minute: the bounds, the laws of its files and the stories that it touches. GitHub plays all else after the push.

python3 -B check/quick.py [PATH ..]     the open files or folders of one change. With none all that is open in the tree counts

They lie on the last commit in a copy, so no other open edit breaks it. What the change wrote itself comes first, each story and each law, then the laws that guard its files, without their planted faults, and the stories whose words are nearest to it.
What did not end in time is named at the end, with all that only GitHub plays."""
import collections, concurrent.futures, contextlib, importlib.util, inspect, math, os, pathlib, re, signal, subprocess, sys, tempfile, time

ROOT, SECONDS = pathlib.Path(__file__).resolve().parents[1], 28
if not importlib.util.find_spec("pyte"): os.execvp("uv", ["uv", "run", "-q", "--no-project", "-p", "3.14", "--with", "pyte", "--with", "python-minifier==3.4.0", "python", "-B", __file__, *sys.argv[1:]])  # the python3 of a Mac is 3.9
sys.path[:0] = [str(ROOT / "check"), str(ROOT / ".agents/skills/testing")]
import trial

OWNERS = [("crates/furb-agent", "engine"), ("crates/furb-client", "client"), ("crates/furb-tui", "client"), ("crates", "core"), ("kits/providers", "engine"), ("kits/starters", "engine"), ("kits/import", "engine"), ("kits/store", "kits"), ("kits/images", "kits"), ("kits/choose", "client"), ("kits/remote", "kits"), ("kits", "engine client"), ("apps", "kits"), ("release", "dx")]
LONG = re.compile(r"check/|wait \d\d|/\d{3} ")  # a play that begins a whole check, or waits for minutes

def words(text): return re.findall(r"[a-z]{3,}", re.sub(r"([a-z])([A-Z])", r"\1 \2", text).lower())

def nearest(stories, diff, files):
  """The stories whose words are most like those of the change, a rare word more than a common one, and those of its owner before all others."""
  bags = {one.name: collections.Counter(words(" ".join([one.name, one.says, *one.steps]))) for one in stories}
  known, changed = collections.Counter(word for bag in bags.values() for word in bag), collections.Counter(words(diff))
  own = {who for file in files for who in next((who for at, who in OWNERS if file.startswith(at)), "").split()}
  def like(one):
    bag = bags[one.name]
    size = sum(bag.values())
    return sum(math.log(len(bags) / known[word]) ** 2 * min(1 + math.log(n), 3) * bag[word] / (bag[word] + 0.5 + size / 120) for word, n in changed.items() if word in bag) * (3 if one.who in own else 1) + 1000 * any(file in step for file in files for step in one.steps)  # what plays the changed file itself comes first
  return sorted(stories, key=like, reverse=True)

def planned(files, to):
  """What to play, the most telling first, as (name, command), and what is left to GitHub."""
  sys.path.insert(0, str(to / "check"))  # its stories are those of the copy
  import hands, play
  python, bounds, left = [sys.executable, "-B"], ["uv", "run", "-q", "check/bounds.py"], []
  engine = any(one.startswith("crates/furb-agent/") and one.endswith(".py") or one == "check/engine.py" for one in files)
  those = [("the laws of the engine, and then the bounds", ["sh", "-c", 'said=$("$0" -B check/engine.py --once 2>&1); bad=$?; echo "$said"; case $bad$said in 0*|*"is new"*) "$@" || bad=1; esac; exit $bad', sys.executable, *bounds])] if engine else [("the bounds", bounds)]  # they count engine.min.py, which the laws make anew
  if engine or any(one.startswith(("check/scripted/", "check/year.py")) for one in files): those.append(("three days of the year", python + ["check/year.py", "3"]))  # GitHub plays the whole of it
  old = lambda path: subprocess.run(["git", "-C", str(ROOT), "show", f"HEAD:{path}"], capture_output=True, text=True).stdout
  diff = trial.git("diff", "-U3", "HEAD", "--", *files).decode(errors="replace") + "".join((to / one).read_text(errors="replace") for one in files if (to / one).is_file() and not old(one))
  begun = {f"{part}.{key}": text for part, rows in play.tomllib.loads(old("check/stories.toml")).items() for key, text in rows.items()}
  now = {f"{part}.{key}": text for part, rows in play.tomllib.loads((to / "check/stories.toml").read_text()).items() for key, text in rows.items()}
  stories = [one for one in play.stories() if one.steps and one.way != "model"]
  ours = [one for one in stories if now[one.name] != begun.get(one.name)]
  rust = [one for one in files if re.search(r"\.rs$|Cargo", one)]
  those.append(("who holds each law", python + ["-c", "import sys; sys.path.insert(0, 'check'); import wall; sys.exit('RED' in (said := wall.laws()) and said)"]))  # a play that went or got another name held one
  if any(re.match(r"check/(hooks/|\w*bounds|public|kept)", one) for one in files): those.append(("the test of the bounds, which goes through the hooks", ["uv", "run", "-q", "check/test_bounds.py"]))
  if any(one.endswith(".md") for one in files): those.append(("the pages", python + [str(ROOT / "docs/check.py")]))
  before = old("check/hands.py")
  wrote = [f.__name__ for f, *_ in hands.LAWS if inspect.getsource(f) not in before] if "check/hands.py" in files else []
  if wrote: those.append(("the laws that it wrote: " + " ".join(wrote), python + ["check/hands.py", *wrote]))
  guard = [*{f.__name__: 0 for f, faults, _ in hands.LAWS if {one[0] for one in faults} & {*files} and f.__name__ not in wrote}]  # a name can stand for two
  for n in range(3):
    if guard[n::3]: those.append((f"{len(guard[n::3])} laws of the hand", python + ["check/hands.py", "--once", *guard[n::3]]))
  if drawn := [one for one in files if re.search(r"^crates/furb-client/widgets/.*\.py$|/window\.py$", one) and (to / one).is_file()]:
    if lost := hands.unknown(): those.insert(0, ("the names of the window", f"RED nobody gives these names to the file that reads them: {', '.join(lost)}"))  # here and in no program, which on a slow machine never comes to it
    those += [(f"check/{name}.py", python + [f"check/{name}.py", *with_]) for name, with_ in (("faces", []), ("inks", []), ("patterns", drawn))]
  if rust: those.append(("whether the Rust compiles", ["cargo", "check", "-q", "--message-format", "short", *(word for one in sorted({one.split("/")[1] for one in rust if one.startswith("crates/")}) for word in ("-p", one))]))
  if any(one.startswith("crates/furb-machine/") for one in rust): those.append(("what Linux alone compiles of furb-machine", ["cargo", "clippy", "-q", "--message-format", "short", "--target", "x86_64-unknown-linux-gnu", "-p", "furb-machine", "--all-targets", "--", "-D", "warnings"]))
  for kit in sorted({one.split("/")[1] for one in files if one.startswith("kits/") and one.count("/") > 1}):
    if (to / f"kits/{kit}/check.py").exists(): those.append((f"the laws of the kit {kit} that it touches", python + [f"kits/{kit}/check.py"])); left.append(f"the other laws of {kit}")
  built = (ROOT / "target/debug/furb").stat().st_mtime
  newer = [one for one in trial.git("ls-files", "-z", "--", "*.rs").decode().split("\0") if one and (ROOT / one).exists() and (ROOT / one).stat().st_mtime > built]
  if {*newer} & {*rust}: left.append("each story, since target/debug/furb is older than this Rust: play again after `cargo build`")
  else:
    near = [one for one in nearest(stories, diff, files) if one not in ours and not any(map(LONG.search, one.steps))]
    start = ["worth-it.start"] * (engine or any(re.fullmatch(r"kits/[^/]+/(agent\.py|kit\.toml)", one) for one in files))  # each change of a start can break it, and as a long one it never comes among the nearest
    those += [(name, python + ["check/play.py", name]) for name in dict.fromkeys([one.name for one in ours] + start + [one.name for one in near[:8]])]
    left.append(f"{len(stories) - len(ours) - 8} other stories")
    if newer: left.append(f"what a red story means while target/debug/furb is older than {newer[0]}: `cargo build`, then once more")
  return those, left + ["the planted faults of the laws"] * bool(guard or engine) + ["`python3 -B check/door.py cargo test`"] * bool(rust)

def fault(name, said, to):
  rows = [row.rstrip() for row in said.replace(f"{to}/", "").split("\n") if row.strip()]
  if above := [" ".join(row.split()) for row in rows if row.endswith("ABOVE")]: return "\n".join(above)
  at = next((n for n, row in enumerate(rows) if re.match(r"RED|BLIND|(?:\S+: )?error|\S+ is new", row)), None)
  if at is None and (places := re.findall(r'File "([^"/][^"]*)", line (\d+)', "\n".join(rows))): return f"{':'.join(places[-1])}: {rows[-1][:400]}"
  shown = rows[at or 0:][:14] if at is not None else rows[-8:]
  if step := re.match(r"RED at `(.*?)`: ", shown[0]):
    text = (to / "check/stories.toml").read_text()
    part, _, key = name.partition(".")
    begins = text.index(f"\n{key} = '", text.index(f"\n[{part}]"))
    shown[0] = f"check/stories.toml:{text.count(chr(10), 0, max(text.find(chr(10) + step[1], begins), begins)) + 2}: {shown[0][4:]}"
  return "\n".join(row[:240] for row in shown)

def main():
  begun = time.monotonic()
  asked = [one for one in sys.argv[1:] if one[0] != "-"]
  files = sorted({one for ways in (["diff", "--name-only", "-z", "HEAD"], ["ls-files", "-o", "--exclude-standard", "-z"]) for one in trial.git(*ways, "--", *asked).decode().split("\0") if one})
  if not files: sys.exit(f"Nothing is open at {' '.join(asked) or 'any path'}, so there is nothing to judge")
  held, red, late, told = [], 0, [], set()
  with trial.copy(files) as (at, to):
    env = trial.readied([], to) | {"TMPDIR": str(at), "CARGO_TARGET_DIR": str(ROOT / "target/quick"), "CARGO_INCREMENTAL": "0"}  # each copy has a new path, so none could take up what another one left
    os.environ.update(env)
    those, left = planned(files, to)
    def plays(one, times="once, and no time was left to see it twice"):
      name, command = one
      if isinstance(command, str): return name, 1, command, 0, ""
      since = time.monotonic()
      out = tempfile.TemporaryFile("w+", errors="replace")  # what a play leaves behind would hold a pipe open
      child = subprocess.Popen(command, cwd=to, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
      try: child.wait(begun + SECONDS - since)
      except subprocess.TimeoutExpired:
        with contextlib.suppress(OSError): os.killpg(child.pid, signal.SIGKILL)  # what a play began goes with its heir. macOS refuses it for one that ended just now
        child.wait()
        return name, None, "", 0, ""
      out.seek(0); said = out.read()
      if child.returncode and times and "check/play.py" in command and (now := plays(one, ""))[1] is not None: return now  # beside all that others do a play is red for its seconds now and then
      return name, child.returncode, said, time.monotonic() - since, times * ("check/play.py" in command)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
      for one in concurrent.futures.as_completed([pool.submit(plays, one) for one in those]):
        name, code, said, took, times = one.result()
        if code is None: late.append(name)
        elif not code: held.append(f"{name} {took:.0f} s")
        elif (why := fault(name, said, to)) not in told: told.add(why); red += 1; print(f"RED {name} {times or f'{took:.0f} s'}\n{why}\n", flush=True)  # each part of the laws looks at the names of all widgets
  print(f"{len(files)} files, {time.monotonic() - begun:.0f} s: {red} red. What holds: {', '.join(held) or 'nothing yet'}")
  print("Left to GitHub: " + "; ".join([f"no time here for {', '.join(late)}"] * bool(late) + left))
  sys.exit(bool(red))

if __name__ == "__main__": main()
