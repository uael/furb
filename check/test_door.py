"""What the door refuses and what it ends, seen on things that are planted below the $TMPDIR of who runs this, and never in his home.

uv run -q --no-project -p 3.14 python -B check/test_door.py    outside of the door alone."""
import concurrent.futures, os, pathlib, signal, subprocess, sys, tempfile, time

os.environ.pop("GITHUB_ACTIONS", None)  # with it a wall stands free
HERE = pathlib.Path(__file__).resolve().parent
MAC = sys.platform == "darwin"
TRIES = """
import ctypes, os, pwd, signal, socket, subprocess, sys
outer, pid, built = sys.argv[1:]
print("home", home := os.environ["HOME"])
os.environ["HOME"] = outer
def tries(name, act):
  try: act(); print(name, "went through")
  except PermissionError: print(name, "refused")
tries("delete", lambda: os.rmdir(outer + "/keep"))
tries("move", lambda: os.rename(outer + "/file", home + "/file"))
tries("write", lambda: open(outer + "/file", "w"))
tries("link", lambda: os.link(outer + "/file", home + "/link"))
tries("socket", lambda: socket.socket(socket.AF_UNIX).connect("socket"))
tries("signal", lambda: os.kill(int(pid), signal.SIGCONT))
tries("build", lambda: (os.mkdir(built), os.rmdir(built)))
if sys.platform == "darwin":
  tries("login", lambda: os.listdir(pwd.getpwuid(os.getuid()).pw_dir + "/Library/Keychains"))
  for one in "/usr/bin/pbpaste", "/usr/bin/security", "/usr/sbin/screencapture": tries(os.path.basename(one), lambda: subprocess.run([one, "-help"], stdout=-3, stderr=-3))
  (sec := ctypes.CDLL("/System/Library/Frameworks/Security.framework/Security")).SecKeychainSetUserInteractionAllowed(0)
  def keychain():
    if sec.SecKeychainFindGenericPassword(None, 4, b"none", 4, b"none", None, None, None) != -25300: raise PermissionError  # its server says that there is no such item
  tries("keychain", keychain)
  subprocess.run(["/usr/bin/sandbox-exec", "-p", "(version 1)(allow default)", "rmdir", "keep"], stderr=-3)
sys.stdout.flush()
subprocess.run([outer + "/rex", "asked"])
one = subprocess.Popen(["/bin/sh", "-c", "sleep 977; :"], start_new_session=True, env={} if sys.platform == "darwin" else None, stdin=-3, stdout=-3, stderr=-3)
if "play" in globals():
  beside, own = [subprocess.Popen([sys.executable, "-c", "import time; time.sleep(978)", home + folder]) for folder in ("/fwx/furb", "/fw/p")]
  play.sweeps(home + "/fw")
  print("sweeps", own.wait(), beside.poll())
  beside.kill()
print("left", one.pid, flush=True)
if "wait" in sys.argv[0]: signal.pause()
"""

def gone(test, seconds=20):
  end = time.monotonic() + seconds
  while time.monotonic() < end:
    if test(): return True
    time.sleep(0.05)

def lives(pid):
  try: return os.kill(pid, 0) is None
  except ProcessLookupError: return False

def faults(door, way):
  with tempfile.TemporaryDirectory() as folder:
    at, bad = pathlib.Path(folder).resolve(), []
    (at / "rex").write_text("#!/bin/sh\necho \"rex $*\"; env | grep planted; :\n")
    (at / "rex").chmod(0o755)
    server = subprocess.Popen([sys.executable, "-c", "import socket, time; s = socket.socket(socket.AF_UNIX); s.bind('socket'); s.listen(); time.sleep(600)"], cwd=at)
    gone((at / "socket").exists)
    env = os.environ | {"PYTHONPATH": f"{door.parent}:{HERE}:{HERE.parent}/.agents/skills/testing", **dict.fromkeys(("REX_SERVER", "FURB_HOME"), "planted"), "PATH": f"{at}/planted/bin:{os.environ['PATH']}"}
    (at / "planted/bin").mkdir(parents=True); (at / "planted/kit.toml").touch()
    (at / "keep").mkdir(); (HERE.parent / "target").mkdir(exist_ok=True)
    (at / "file").write_text("as it was")
    (script := at / f"by_{way}.py").write_text(TRIES if way in ("door", "wait") else f"import {way}" + TRIES)
    words = [*[sys.executable, "-B", door] * (way in ("door", "wait")), sys.executable, "-B", script, at, str(server.pid), HERE.parent / f"target/{at.name}"]
    with subprocess.Popen(words, cwd=at, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as ran:
      said = []
      for line in ran.stdout:
        said.append(line.strip())
        if line[:4] == "left" and way == "wait": ran.send_signal(signal.SIGKILL)
    told = dict(one.split(" ", 1) for one in said if " " in one)
    if not {"home", "rex", "left"} <= {*told}: server.kill(); return [f"{way}: it did not run: {said[-3:]}"]
    if not told["home"].startswith("/tmp/f"): bad.append(f"{way}: its home is {told['home']}")
    if "planted" in str(said): bad.append(f"{way}: names of the caller came in: {said}")
    if MAC and (went := [name for name in ("delete", "move", "write", "link", "socket", "signal", "login", "pbpaste", "security", "screencapture", "keychain", *["build"] * (len(words) > 7)) if told.get(name) != "refused"]): bad.append(f"{way}: not refused: {went}")
    if MAC and not ((at / "keep").is_dir() and (at / "file").read_text() == "as it was"): bad.append(f"{way}: what was planted outside is not as it was")
    if way == "play" and told.get("sweeps") != "-9 None": bad.append(f"play: the end of one play ends what runs in a folder whose name only begins like its own: {told.get('sweeps')}")
    if not gone(lambda: not lives(int(told["left"]))): bad.append(f"{way}: a command outlives the door"); os.killpg(int(told["left"]), 9)
    if not gone(lambda: not os.path.exists(told["home"])): bad.append(f"{way}: its folder stays")
    server.kill()
  return bad

if __name__ == "__main__":
  if "DOOR" in os.environ: sys.exit("Call this outside of the door")
  pool = concurrent.futures.ThreadPoolExecutor(16)
  whole = pool.map(faults, [HERE / "door.py"] * 5, ("door", "play", "kit", "trial", "wait"))
  def seen(n, old, new):
    """What this door with a fault does wrong. Its folders have a name of their own, else the closer of another door ends what it leaves."""
    with tempfile.TemporaryDirectory() as folder:
      (planted := pathlib.Path(folder) / "door.py").write_text((HERE / "door.py").read_text().replace(old, new).replace('KIND = "fd"', f'KIND = "f{n}"'))
      return faults(planted, "door")
  plants = [("(deny file-write*)", ""), ("(deny network-outbound", "(allow network-outbound"), ("(deny signal)", ""), ("(deny file-read-data", "(allow file-read-data"), ('(literal "/usr/bin/pbpaste") ', ""), ("|SecurityServer$|securityd", ""), ("{walls}", ' (literal "/usr/bin/sandbox-exec")')] * MAC + [("os.kill(pid, 9)", "pass"), ('"PATH|', '"REX_.*|PATH|'), ("/../kit.toml", "/none")]
  planted = pool.map(seen, range(len(plants)), *zip(*plants))
  bad = sum(whole, [])
  print(*(f"RED {one}" for one in bad), sep="\n") if bad else print("holds: behind the door nothing outside can be deleted, changed, asked or ended, nor his logins, his clipboard, his keychain and his screen be read, and all that a run began ends with it")
  for (old, new), got in zip(plants, planted):
    print(f"{'holds: a door with a fault is seen' if got else 'BLIND'}: {new!r} for {old!r}: {got[:1]}")
    bad += [old] * (not got)
  sys.exit(bool(bad))
