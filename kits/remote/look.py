"""remote: turns the way in on and off, and says who comes by it. door.py is that way."""
import collections, itertools, json, os, pathlib, plistlib, re, secrets, shutil, subprocess, sys, tempfile, time

KEPT = pathlib.Path(os.environ["FURB_HOME"], "remote")
LABEL, HIS = "furb" + re.sub(r"\W+", ".", str(KEPT)), f"gui/{os.getuid()}"
AGENT = pathlib.Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist"
def qr(said):
  """The code for a camera, two rows of it in one, or nothing for more than 106 bytes: version 3, 4 or 5, level L, mask 0."""
  raw, at = said.encode(), collections.defaultdict(int)
  if len(raw) > 106: return ""
  size, held, more = next(one for one in ((29, 55, 15), (33, 80, 20), (37, 108, 26)) if len(raw) < one[1] - 1)
  def times(a, b):
    out = 0
    while b: out, a, b = out ^ a * (b & 1), a << 1 ^ 0x11D * (a >> 7), b >> 1
    return out
  data = [*bytes.fromhex(f"4{len(raw):02x}{raw.hex()}0"), *b"\xec\x11" * 54][:held]
  by, root, rest = [1], 1, data + [0] * more
  for _ in range(more): by, root = [a ^ times(b, root) for a, b in zip(by + [0], [0] + by)], times(root, 2)
  for n in range(held):
    for k, one in reversed([*enumerate(by)]): rest[n + k] ^= times(one, rest[n])
  for r, c in itertools.product(range(-1, 8), repeat=2):
    for y, x in (r, c), (r, size - 7 + c), (size - 7 + r, c): at[y, x] = max(abs(r - 3), abs(c - 3)) not in (2, 4)
  for r, c in itertools.product(range(-2, 3), repeat=2): at[size - 7 + r, size - 7 + c] = max(abs(r), abs(c)) != 1
  for n in range(8, size - 8): at[6, n] = at[n, 6] = n % 2 == 0
  for n in range(15): at[(n + (n > 5), 8) if n < 8 else (8, 15 - n - (n > 8))] = at[(8, size - 1 - n) if n < 8 else (size - 15 + n, 8)] = 0b111011111000100 >> n & 1
  at[size - 8, 8] = 1
  left = iter("".join(f"{one:08b}" for one in data + rest[held:]))
  for n, right in enumerate(one - (one < 7) for one in range(size - 1, 0, -2)):
    for y in range(size)[::1 if n % 2 else -1]:
      for x in right, right - 1:
        if (y, x) not in at: at[y, x] = int(next(left, 0)) ^ (y + x + 1) % 2
  return "\n".join("".join("█▄▀ "[at[y, x] + 2 * at[y + 1, x]] for x in range(-2, size + 2)) for y in range(-2, size + 2, 2))

def kept(name):
  try: return json.loads((KEPT / name).read_text())
  except (OSError, ValueError): return {}
def puts(name, value):
  new = (KEPT / name).with_suffix(".new")
  new.write_text(json.dumps(value))
  new.replace(KEPT / name)
def age(name):
  try: return time.time() - (KEPT / name).stat().st_mtime
  except OSError: return 1e9

def tailscale(): return shutil.which("tailscale") or "/Applications/Tailscale.app/Contents/MacOS/Tailscale"
def asks(it, *of): return json.loads(subprocess.run([tailscale(), it, "--json", *of], capture_output=True, text=True, timeout=5).stdout)
def status():
  try: return asks("status")
  except (OSError, ValueError, subprocess.SubprocessError): return {}
def needs():
  """What Tailscale still needs here, and nothing once it runs."""
  if not os.path.exists(tailscale()): return {"needs": "get", "get": "https://pkgs.tailscale.com/stable/Tailscale-latest-macos.pkg" if sys.platform == "darwin" else "https://tailscale.com/download"}
  return {} if (so := status().get("BackendState")) == "Running" else {"needs": "sign" if so else "open"}
def signs():
  """Begins Tailscale, or its sign-in, and gives the page for that. Tailscale itself goes on with it."""
  if needs().get("needs") == "open" and sys.platform == "darwin": return subprocess.run(["open", "-a", "Tailscale"], check=True) and ""
  said, until = tempfile.TemporaryFile("w+"), time.time() + 8
  child = subprocess.Popen([tailscale(), "up"], stdin=-3, stdout=said, stderr=said, start_new_session=True)
  while child.poll() is None and time.time() < until:
    if page := status().get("AuthURL"): return page
    time.sleep(0.2)
  said.seek(0)
  if child.poll() != 0: raise OSError("Tailscale says: " + (said.read().strip() or "nothing yet. Open it on this machine and sign in there"))

def turns(on, port=0):
  """Open the way, also after a restart of this machine, or end it for each device."""
  if on:
    for one in KEPT, KEPT / "devices": one.mkdir(0o700, True, True)  # here alone, so the door never brings a deleted home back
    puts("on", {"port": port, "furb": os.environ["FURB"]})
    if age("open") > 5: begins()
  else:
    (KEPT / "on").unlink(missing_ok=True)
    while age("open") < 5: time.sleep(0.1)  # door.py ends what Tailscale shows, and then itself

def boots(*words): return subprocess.run(["launchctl", *words], capture_output=True, text=True)

def place():
  """Where this kit lies: a copy of his own goes before the one of the furb in use."""
  furb = pathlib.Path(kept("on")["furb"]).resolve(True)
  return next(at for at in (KEPT.parent / "kits/remote", *(up / "kits/remote" for up in furb.parents)) if (at / "door.py").exists())
def points():
  """One path leads to the door of now, so what begins it at each login stays true. It gives the words and the variables for that."""
  env = {name: os.environ[name] for name in os.environ if re.fullmatch("HOME|USER|PATH|SHELL|LANG|FURB_(HOME|ROOT|INTERPRETER)", name)}
  new = KEPT / "kit.new"; new.unlink(missing_ok=True); new.symlink_to(place()); new.replace(KEPT / "kit")
  words = [sys.executable, "-B", str(KEPT / "kit/door.py")]
  if sys.platform == "darwin":  # with no ProcessType launchd throttles the door and each window behind all that runs here. It begins for ever what ended, so once `on` or the text of the door is gone, for longer than an update takes, the job takes itself away. A StandardErrorPath would bring that folder back
    AGENT.parent.mkdir(parents=True, exist_ok=True)
    AGENT.write_bytes(plistlib.dumps({"Label": LABEL, "ProgramArguments": ["/bin/sh", "-c", f'[ -e "$3" ] || sleep 3; [ -e "$0" ] && [ -e "$3" ] && exec "$@" 2>>"${{0%on}}faults"; rm "{AGENT}"; launchctl bootout {HIS}/{LABEL}', str(KEPT / "on"), *words], "EnvironmentVariables": env, "RunAtLoad": True, "KeepAlive": True, "ProcessType": "Interactive", "AbandonProcessGroup": True}))
  return words, env
def begins():
  words, env = points()
  if sys.platform != "darwin": return subprocess.Popen(words, env=env, stdin=-3, stdout=-3, stderr=(KEPT / "faults").open("w"), start_new_session=True) and None
  boots("bootout", f"{HIS}/{LABEL}")
  for _ in range(20):  # the one before may still end
    if not (got := boots("bootstrap", HIS, str(AGENT))).returncode: return
    time.sleep(0.3)
  raise OSError(got.stderr)

def ends(id): (KEPT / "devices" / pathlib.Path(id).name).unlink(missing_ok=True)

def stands():
  if not (on := kept("on")): return {"on": False, **needs()}
  if min(age("open"), age("on")) > 20: puts("on", on); begins()
  way, code = kept("open"), kept("code")
  if way.get("url") and code.get("until", 0) < time.time():
    code = {"code": "".join(secrets.choice("BCDFGHJKLMNPQRSTVWXZ") for _ in range(8)), "until": time.time() + 600}
    code["qr"] = qr(f"{way['url']}/#{code['code']}")
    puts("code", code)
  devices, called = [], False
  for one in sorted((KEPT / "devices").glob("*")):
    if one.suffix: continue
    bell, now = kept(f"notices/{one.name}"), one.name in way.get("here", [])
    called, why = called or bool(bell), bell.get("why")
    devices.append({"id": one.name, **kept(f"devices/{one.name}"), "seen": one.stat().st_mtime, "says": f"cannot be called: {why}" if why else ("open now" if now else "last used {}") + ", notices on" * bool(bell), "look": "bad" if why else "good" if now else "dim"})
  lacks = ["", "**To be called when an agent asks you**, on your iPhone: press Share in Safari, then Add to Home Screen. Open furb from there and press 🔔"] if devices and not called else []
  return {"on": True, **way, **({"code": code} if way.get("url") else {"code": {}, **needs()}), "devices": devices, "lacks": lacks}
