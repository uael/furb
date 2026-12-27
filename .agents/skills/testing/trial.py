"""trial.py [HEAD | PATH ..] [--without FILE].. [--plant FILE OLD NEW].. [--build] -- COMMAND [--and COMMAND]..

Runs a command on a copy of furb, so that no open edit of another breaks it and the tree in which you all work stays as it is. The copy goes with its command.

  python3 -B .agents/skills/testing/trial.py check/play.py -- uv run -q --no-project -p 3.14 --with pyte python -B check/play.py work-day.beside
        the last commit with your open edits at these paths alone, as a commit of them would be
  .. HEAD -- COMMAND                         the last commit alone: is this red mine?
  .. -- COMMAND                              all that is open in the tree, the edits of others too, as it stands at this moment
  .. PATH --without FILE -- COMMAND          the same, but this file as the last commit has it: does the check fail without the repair?
  .. PATH --plant FILE OLD NEW -- COMMAND    does a check see this fault? OLD must stand once in the file
        A play runs text/engine.min.py, so a fault in engine.py is seen by check/engine.py alone
  .. PATH --build -- COMMAND                 builds the Rust of the copy first, once for each state of it. Else it plays target/debug/furb as the tree was built last,
        so HEAD is red for that alone while a text and the Rust that reads it are both open
"""
import contextlib, ctypes, hashlib, os, pathlib, shlex, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "check"))
import door
del sys.path[0]
KEPT = pathlib.Path.home() / ".cache/furb/interpreter"

def git(*words): return subprocess.run(["git", "-C", ROOT, *words], capture_output=True, check=True).stdout

@contextlib.contextmanager
def copy(words=(), without=()):
  """A copy in a short folder, since the path of a socket has 103 bytes: that of the last commit with the open files at these paths, or all that is open."""
  at = pathlib.Path(tempfile.mkdtemp(prefix="ft")).resolve()
  (to := at / "furb").mkdir()
  try:
    if words: subprocess.run(["tar", "x", "-C", to], input=git("archive", "HEAD"), check=True)
    paths = [one for one in words if one != "HEAD"]
    for name in git("ls-files", "-co", "--exclude-standard", "-z", "--", *paths).decode().split("\0") if paths or not words else ():
      if not name or name in without: continue
      (to / name).parent.mkdir(parents=True, exist_ok=True)
      if (ROOT / name).is_symlink() or (ROOT / name).exists(): shutil.copy2(ROOT / name, to / name, follow_symlinks=False)
      else: (to / name).unlink(missing_ok=True)
    for name in without if not words else (): (to / name).write_bytes(git("show", f"HEAD:{name}"))
    for one in to.rglob("AGENTS*.md") if words != ["HEAD"] else (): one.unlink()  # else they come into the past of who looks there. A commit stays whole, since docs/check.py and release/make.py read them
    (to / ".git").write_text(f"gitdir: {ROOT}/.git")
    (to / "interpreter").mkdir(exist_ok=True)
    for name in ("interpreter.wasm", "library.json"): shutil.copy2(KEPT / name, to / "interpreter" / name)
    yield at, to
  finally: shutil.rmtree(at, ignore_errors=True)

def readied(command, to, build=False):
  """Its program, and the environment in which a check takes that program and these texts."""
  (to / "target").mkdir()
  made = hashlib.sha1()  # of all that cargo compiles, so one state of the Rust is built once for all trials
  for one in sorted(at for of in ("crates/*/src/**/*", "crates/*/Cargo.toml", "Cargo.*", "rust-toolchain*", ".cargo/*") for at in to.glob(of) if at.is_file()): made.update(str(one.relative_to(to)).encode() + one.read_bytes())
  kept = ROOT / "target/trials" / made.hexdigest()
  if build and (not kept.exists() or command[0] == "cargo"):
    # what a build of another moves meanwhile is missing here, and cargo makes it again
    if sys.platform == "darwin":
      for one in (ROOT / "target/debug").glob("*/*"):  # by a call for each file, as cp -c does it, fseventsd fills for good, and by one for all each rename on the disk waits 0.4 s
        (there := to / one.relative_to(ROOT)).parent.mkdir(parents=True, exist_ok=True)
        ctypes.CDLL(None).clonefile(bytes(one), bytes(there), 0)
    else: subprocess.run(["cp", "-R", ROOT / "target/debug", to / "target/debug"], stderr=subprocess.DEVNULL)
    for one in to.glob("crates/**/*.rs"): one.touch()  # or cargo takes the older crates for fresh
    if subprocess.run(["cargo", "build", "-q", "-p", "furb"], cwd=to, env=os.environ | {"CARGO_BUILD_WARNINGS": "warn"}).returncode: sys.exit("It does not build, so nothing is played")
    kept.parent.mkdir(exist_ok=True)
    shutil.copy2(to / "target/debug/furb", half := kept.with_suffix(f".{os.getpid()}"))
    half.replace(kept)
    for old in sorted(kept.parent.iterdir(), key=lambda one: one.stat().st_mtime)[:-6]: old.unlink(missing_ok=True)
  else:
    (to / "target/debug").mkdir()
    shutil.copy2(kept if build else ROOT / "target/debug/furb", to / "target/debug/furb")
  return os.environ | {"FURB_PLAYED": str(to / "target/debug/furb"), "STILL": str(to), "PYTHONPATH": "check", "PYTHONDONTWRITEBYTECODE": "1"}

def runs(command, at, env, **more): return subprocess.run(["bash", "-o", "pipefail", "-c", shlex.join(command)], cwd=at, env=env, stdin=subprocess.DEVNULL, **more)

def main():
  if "--" not in sys.argv: sys.exit(__doc__)
  cut = sys.argv.index("--")
  asked, commands, words, without, plants, build = sys.argv[1:cut], [[]], [], [], [], False
  for one in sys.argv[cut + 1:]: commands.append([]) if one == "--and" else commands[-1].append(one)
  while asked:
    one = asked.pop(0)  # no match here: the python3 of a Mac is 3.9
    if one == "--without": without.append(asked.pop(0))
    elif one == "--plant": plants.append([asked.pop(0) for _ in range(3)])
    elif one == "--build": build = True
    else: words.append(one)
  for one in words + without:
    if one != "HEAD" and not git("ls-files", "-co", "--exclude-standard", "--", one): sys.exit(f"{one} names no file of this tree, so the last commit alone would be played. Of the commits only HEAD has a name here")
  with copy(words, without) as (_, to):
    for file, old, new in plants:
      if (times := (text := (to / file).read_text()).count(old)) != 1: sys.exit(f"No fault is planted: {old!r} stands {times} times in {file}")
      (to / file).write_text(text.replace(old, new))
    env, bad = readied(commands[0], to, build), 0
    for command in commands:
      code = runs(command, to, env).returncode
      print(f"== exit {code}: {shlex.join(command)[:160]}", flush=True)
      bad |= bool(code)
  return bad

if __name__ == "__main__": sys.exit(main())
