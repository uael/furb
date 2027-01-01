"""remote: turns the way in on and off, and says who comes by it. door.py is that way."""
import collections, concurrent.futures, contextlib, hashlib, http.client, itertools, json, os, pathlib, plistlib, re, secrets, shlex, shutil, subprocess, sys, tempfile, threading, time, types
from way import Door, Shut

KEPT = pathlib.Path(os.environ["FURB_HOME"], "remote")
LABEL, HIS = "furb" + re.sub(r"\W+", ".", str(KEPT)), f"gui/{os.getuid()}"
AGENT, UNIT = pathlib.Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist", KEPT / f"{LABEL}.service"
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
  takes(KEPT / name, lambda new: new.write_text(json.dumps(value)))
def takes(at, makes):
  """A file or a link comes whole in the place of the older one, also from two writers at once or when the power goes."""
  new = at.with_name(f".{at.name}.{os.getpid()}-{threading.get_ident()}")  # on the same disk, and no list here takes one with a dot
  new.unlink(missing_ok=True)  # one that a loss of power left
  makes(new)
  held = os.open(new, os.O_RDONLY); os.fsync(held); os.close(held)
  new.replace(at)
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
  return {} if (so := (now := status()).get("BackendState")) == "Running" else {"needs": "sign", "page": now.get("AuthURL")} if so else {"needs": "open"}
def signs(what):
  """Begins Tailscale, or its sign-in, and says why it refuses. Its page comes by needs(), however long that takes."""
  if what == "open" and sys.platform == "darwin": return subprocess.run(["open", "-a", "Tailscale"], check=True)
  said = tempfile.TemporaryFile("w+")
  child = subprocess.Popen([tailscale(), "up"], stdin=-3, stdout=said, stderr=said, start_new_session=True)
  try: child.wait(4)
  except subprocess.TimeoutExpired: return
  said.seek(0)
  if child.returncode: sys.exit("Tailscale says: " + (said.read().strip() or f"no word, and ended with {child.returncode}"))

def does(name, *words):
  """What a press does. Only once it is done the window gets a word, and nothing when furb ended it."""
  globals()[name](*words)
  return True

def turns(on, port=0):
  """Open the way, also after a restart of this machine, or end it for each device."""
  if on:
    for one in KEPT, KEPT / "devices": one.mkdir(0o700, True, True)  # here alone, so the door never brings a deleted home back
    puts("on", {"port": port, "furb": os.environ["FURB"]})
    if age("open") > 5: begins()
  else:
    (KEPT / "on").unlink(missing_ok=True)
    while age("open") < 5: time.sleep(0.1)  # door.py ends what Tailscale shows, and then itself
    if UNIT.exists(): boots(*USERS, "disable", "--now", UNIT.name); UNIT.unlink()

USERS = "systemctl", "--user"
def boots(*words):
  try: return subprocess.run(words, capture_output=True, text=True, timeout=8, env={"XDG_RUNTIME_DIR": f"/run/user/{os.getuid()}", **os.environ})
  except (OSError, subprocess.SubprocessError) as why: return types.SimpleNamespace(returncode=1, stderr=str(why))

def place():
  """Where this kit lies: a copy of his own goes before the one of the furb in use."""
  furb = pathlib.Path(kept("on")["furb"]).resolve(True)
  return next(at for at in (KEPT.parent / "kits/remote", *(up / "kits/remote" for up in furb.parents)) if (at / "door.py").exists())
def points():
  """One path leads to the door of now, so what begins it at each start stays true. It gives the words for that."""
  env = {name: os.environ[name] for name in os.environ if re.fullmatch("HOME|USER|PATH|SHELL|LANG|FURB_(HOME|ROOT|INTERPRETER)", name)}
  takes(KEPT / "kit", lambda new: new.symlink_to(place()))
  words = [sys.executable, "-B", str(KEPT / "kit/door.py")]
  said = "#!/bin/sh\n" + "".join(f"export {name}={shlex.quote(said)}\n" for name, said in env.items()) + f"exec {shlex.join(words)} 2>>{shlex.quote(str(KEPT / 'faults'))}\n"
  takes(KEPT / "begin", lambda new: (new.write_text(said), new.chmod(0o700)))
  if sys.platform == "darwin":  # with no ProcessType launchd throttles the door and each window behind all that runs here. It begins for ever what ended, so once `on` or the text of the door is gone, for longer than an update takes, the job takes itself away. A StandardErrorPath would bring that folder back
    AGENT.parent.mkdir(parents=True, exist_ok=True)
    takes(AGENT, lambda new: new.write_bytes(plistlib.dumps({"Label": LABEL, "ProgramArguments": ["/bin/sh", "-c", f'[ -e "$3" ] || sleep 3; [ -e "$0" ] && [ -e "$3" ] && exec "$@" 2>>"${{0%on}}faults"; rm "{AGENT}"; launchctl bootout {HIS}/{LABEL}', str(KEPT / "on"), *words], "EnvironmentVariables": env, "RunAtLoad": True, "KeepAlive": True, "ProcessType": "Interactive", "AbandonProcessGroup": True})))
  return words
def begins():
  points()
  if sys.platform != "darwin": takes(UNIT, lambda new: new.write_text(unit())); puts("unit", unit()); return puts("stays", stays())  # in this order: a loss of power between two begins it anew, and the door that this begins does not begin another
  boots("launchctl", "bootout", f"{HIS}/{LABEL}")
  for _ in range(20):  # the one before may still end
    if not (got := boots("launchctl", "bootstrap", HIS, str(AGENT))).returncode: return
    time.sleep(0.3)
  puts("open", {"why": f"macOS does not begin the way in yet: {got.stderr.strip()}"})
def unit():
  """What systemd holds the door by."""
  door, on, unit, begin = (shlex.quote(str(one)) for one in (KEPT / "kit/door.py", KEPT / "on", UNIT, KEPT / "begin"))
  way = f'''for n in 1 2 3; do [ -e {on} ] && [ -e {door} ] && exec {begin}; sleep 1; done; rm -f {unit} "\0/{UNIT.name}" "\0/default.target.wants/{UNIT.name}"'''
  for old, new in ("\\", "\\\\"), ('"', '\\"'), ("%", "%%"), ("$", "$$"), ("\0", "%E/systemd/user"): way = way.replace(old, new)
  # By its whole path systemd links it into the folder that it reads itself, %E. KillMode: the furb that a window began, and all its work, outlive the door. A SIGTERM counts as no failure by itself
  return f'[Unit]\nDescription=furb for your other devices\nStartLimitIntervalSec=0\n[Service]\nExecStart=/bin/sh -c "{way}"\nRestart=on-failure\nRestartForceExitStatus=SIGTERM SIGHUP SIGINT\nRestartSec=3\nKillMode=process\n[Install]\nWantedBy=default.target\n'
def handed():
  """Whether the door was begun by the unit of now."""
  return kept("unit") == unit()
def stays():
  """Begins the door on Linux by the systemd of the person, or by itself where none is, and says what a restart still needs."""
  if any(boots(*USERS, *does).returncode for does in (["daemon-reload"], ["enable", "--force", str(UNIT)], ["restart", UNIT.name])):
    UNIT.unlink()
    subprocess.Popen([KEPT / "begin"], stdin=-3, stdout=-3, stderr=-3, start_new_session=True)
    return f"until furb runs here again. In a container let its start run `{KEPT / 'begin'}`"
  boots("loginctl", "enable-linger")
  who = pathlib.Path.home().owner()
  return "" if pathlib.Path("/var/lib/systemd/linger", who).exists() else f"until you sign in on it. `sudo loginctl enable-linger {who}` changes that"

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
  for one in sorted((KEPT / "devices").glob("[!.]*")):
    if kept(f"devices/{one.name}").get("machine"): continue
    bell, now = kept(f"notices/{one.name}"), one.name in way.get("here", [])
    called, why = called or bool(bell), bell.get("why")
    devices.append({"id": one.name, **kept(f"devices/{one.name}"), "seen": one.stat().st_mtime, "says": f"cannot be called: {why}" if why else ("open now" if now else "last used {}") + ", notices on" * bool(bell), "look": "bad" if why else "good" if now else "dim"})
  lacks = ["", "**To be called when an agent asks you**, on your iPhone: press Share in Safari, then Add to Home Screen. Open furb from there and press 🔔"] if devices and not called else []
  if why := kept("stays"): lacks += ["", f"**After a restart** of this computer no device gets in {why}"]
  return {"on": True, **way, **({"code": code} if way.get("url") else {"code": {}, **needs()}), "devices": devices, "lacks": lacks}

# His machines: each has a file with its address and its secret, and beside it the program by which `furb --at NAME` goes there.

HIS_OWN, WAYS = KEPT / "machines", KEPT.parent / "ways"
def side(f, those):
  with concurrent.futures.ThreadPoolExecutor(16) as many: return [*many.map(f, those)]
def fleet():
  """Each of his machines, with its sessions and what it has free, or with why it says nothing. Once /remote is on here and there, both join."""
  if kept("open").get("url"):
    for one in nears(kept("on")["port"]):
      if one["url"] and not (HIS_OWN / one["name"]).exists():
        with contextlib.suppress(OSError, ValueError, http.client.HTTPException): joins(one["name"], one["url"])
  return side(tells, sorted(HIS_OWN.glob("[!.]*")))
def tells(at):
  if kept(f"machines/{at.name}").get("parted"): return {"machine": at.name, "parted": True}
  own, laid = pathlib.Path(__file__).with_name("way.py").read_text(), WAYS / at.name
  if not laid.exists() or laid.read_text() != own: lays(laid, own, 0o700)
  try: got = json.loads(Door(**json.loads(at.read_text()), patient=6).asks("/now").read())
  except Shut as x:
    if "not know" in str(x): at.unlink(missing_ok=True)  # it forgot us, so they join anew
    return {"machine": at.name, "why": str(x), "sessions": []}
  except (OSError, ValueError, http.client.HTTPException): return {"machine": at.name, "why": "away", "seen": at.stat().st_mtime, "sessions": []}
  os.utime(at)
  return {"machine": at.name, "why": "", **got}
def lays(at, said, may):
  at.parent.mkdir(0o700, True, True)
  takes(at, lambda new: (new.touch(may), new.write_text(said)))
def nears(port):
  """The computers of his network that he did not add: `url` where /remote is on."""
  had = {kept(f"machines/{at.name}").get("url", "").rpartition(":")[0] for at in HIS_OWN.glob("[!.]*")}
  return side(lambda one: near(one, port), [one for url, one in computers().items() if url not in had])
def computers():
  """His other computers that are awake, by their address."""
  got = status()
  return {"https://" + one["DNSName"].rstrip("."): one for one in got.get("Peer", {}).values() if one["UserID"] == got["Self"]["UserID"] and one["Online"] and one["OS"] in ("macOS", "linux", "windows")}
def near(one, *port):
  """Where its door is: at the port of here, or at a usual one."""
  for port in dict.fromkeys((*port, 7791, 7792)):
    url = f"https://{one['DNSName'].rstrip('.')}:{port}"
    try:
      if json.loads(Door(url, patient=3).asks("/manifest.json").read())["name"] == "furb": return {"name": one["DNSName"].partition(".")[0], "url": url}
    except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException): pass
  return {"name": one["DNSName"].partition(".")[0], "url": ""}
def joins(name, url, again=False):
  """Each gets a secret of the other. again: he takes back that he removed it."""
  puts("joining", n := secrets.token_urlsafe(32))
  said = {"url": kept("open")["url"], "n": n, "secret": (mine := secrets.token_urlsafe(32)), "again": again}
  if not (secret := json.loads(Door(url).asks("/join", json.dumps(said).encode()).read())): return forgets(name)
  lets(name, mine); holds(name, url, secret)
def lets(name, secret):
  """That computer comes in here by this secret."""
  puts(f"devices/{hashlib.sha256(secret.encode()).hexdigest()}", {"name": name, "machine": name})
def holds(name, url, secret):
  lays(HIS_OWN / name, json.dumps({"url": url, "secret": secret}), 0o600)
def forgets(name):
  """Removed: neither comes back by itself."""
  (WAYS / name).unlink(missing_ok=True)
  lays(HIS_OWN / name, '{"parted": true}', 0o600)
  for at in (KEPT / "devices").glob("[!.]*"):
    if kept(f"devices/{at.name}").get("machine") == name: at.unlink(missing_ok=True)
def parts(name):
  if not (HIS_OWN / name).exists(): return  # a way that he laid himself
  with contextlib.suppress(OSError, ValueError, TypeError, http.client.HTTPException): Door(**json.loads((HIS_OWN / name).read_text())).asks("/part", b"").read()
  forgets(name)
