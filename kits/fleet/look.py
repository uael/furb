"""fleet: turns the way in on and off, and says who comes by it. door.py is that way."""
import collections, concurrent.futures, http.client, itertools, json, os, pathlib, plistlib, re, shlex, ssl, subprocess, sys, tempfile, threading, time, types, way
from way import OFF, Door, Shut, label, status, tailscale

KEPT = pathlib.Path(os.environ["FURB_HOME"], "remote")  # by its older name, which each way to a machine, each job and each container knows
LABEL, HIS = "furb" + re.sub(r"\W+", ".", str(KEPT)), f"gui/{os.getuid()}"
AGENT, UNIT = pathlib.Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist", KEPT / f"{LABEL}.service"
def qr(said, signs):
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
  return "\n".join("".join(signs[at[y, x] + 2 * at[y + 1, x]] for x in range(-2, size + 2)) for y in range(-2, size + 2, 2))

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

WALL = "/usr/libexec/ApplicationFirewall/socketfilterfw"
def needs(now=None):
  """What Tailscale or this machine still needs before a device can come, and nothing once all is well."""
  if not os.path.exists(tailscale()): return {"needs": "get", "page": "https://pkgs.tailscale.com/stable/Tailscale-latest-macos.pkg" if sys.platform == "darwin" else "https://tailscale.com/download"}
  now = now or status()
  if (so := now.get("BackendState")) != "Running": return {"needs": "sign", "page": now.get("AuthURL")} if so else {"needs": "open"}
  if not now.get("CertDomains"): return {"needs": "https", "page": "https://login.tailscale.com/admin/dns"}
  if re.search('"ShieldsUp": *true', runs(tailscale(), "debug", "prefs").stdout): return {"needs": "shields"}
  if sys.platform == "darwin" and (re.search("(?i)enabled|block all non", runs(WALL, "--getblockall").stdout) or "is blocked" in runs(WALL, "--getappblocked", python()).stdout): return {"needs": "wall"}
  return {}
def signs(what):
  """Begins Tailscale, or its sign-in, and says why it refuses. Its page comes by needs(), however long that takes."""
  if what == "wall": return subprocess.run(["open", "x-apple.systempreferences:com.apple.Network-Settings.extension?Firewall"], check=True)
  if what == "open" and sys.platform == "darwin": return subprocess.run(["open", "-a", "Tailscale"], check=True)
  said = tempfile.TemporaryFile("w+")
  child = subprocess.Popen([tailscale(), *(["set", "--shields-up=false"] if what == "shields" else ["up"])], stdin=-3, stdout=said, stderr=said, start_new_session=True)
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
    for one in KEPT, KEPT / "devices", KEPT / "machines": one.mkdir(0o700, True, True)  # here alone, so the door never brings a deleted home back
    puts("on", {**(kept("on") or {"since": time.time()}), "port": port, "furb": os.environ["FURB"]})  # the same again while it is on, or the door begins anew
    if age("open") > 5: begins()
  else:
    (KEPT / "on").unlink(missing_ok=True)
    while age("open") < 5: time.sleep(0.1)  # door.py ends itself
    if UNIT.exists(): runs(*USERS, "disable", "--now", UNIT.name); UNIT.unlink()

USERS = "systemctl", "--user"
def runs(*words):
  try: return subprocess.run(words, capture_output=True, text=True, timeout=8, env={"XDG_RUNTIME_DIR": f"/run/user/{os.getuid()}", **os.environ})
  except (OSError, subprocess.SubprocessError) as why: return types.SimpleNamespace(returncode=1, stdout="", stderr=str(why))

def python():
  """That of Apple where it is, since the firewall of a Mac lets it in with no question."""
  return "/usr/bin/python3" if sys.platform == "darwin" and not runs("xcode-select", "-p").returncode else sys.executable
def place():
  """Where this kit lies: a copy of his own goes before the one of the furb in use."""
  furb = pathlib.Path(kept("on")["furb"]).resolve(True)
  return next(at for up in (KEPT.parent, *furb.parents) for name in ("fleet", "remote") if ((at := up / "kits" / name) / "door.py").exists())  # an older furb can come back
def points():
  """One path leads to the door of now, so what begins it at each start stays true. It gives the words for that."""
  env = {name: os.environ[name] for name in os.environ if re.fullmatch("HOME|USER|PATH|SHELL|LANG|FURB_(HOME|ROOT|INTERPRETER)", name)}
  takes(KEPT / "kit", lambda new: new.symlink_to(place()))
  words = [python(), "-B", str(KEPT / "kit/door.py")]
  said = "#!/bin/sh\n" + "".join(f"export {name}={shlex.quote(said)}\n" for name, said in env.items()) + f"exec {shlex.join(words)} 2>>{shlex.quote(str(KEPT / 'faults'))}\n"
  takes(KEPT / "begin", lambda new: (new.write_text(said), new.chmod(0o700)))
  if sys.platform == "darwin":  # with no ProcessType launchd throttles the door and each window behind all that runs here. It begins for ever what ended, so once `on` or the text of the door is gone, for longer than an update takes, the job takes itself away. A StandardErrorPath would bring that folder back
    AGENT.parent.mkdir(parents=True, exist_ok=True)
    takes(AGENT, lambda new: new.write_bytes(plistlib.dumps({"Label": LABEL, "ProgramArguments": ["/bin/sh", "-c", f'[ -e "$3" ] || sleep 3; [ -e "$0" ] && [ -e "$3" ] && exec "$@" 2>>"${{0%on}}faults"; rm "{AGENT}"; launchctl bootout {HIS}/{LABEL}', str(KEPT / "on"), *words], "EnvironmentVariables": env, "RunAtLoad": True, "KeepAlive": True, "ProcessType": "Interactive", "AbandonProcessGroup": True})))
  return words
def begins():
  points()
  if sys.platform != "darwin": takes(UNIT, lambda new: new.write_text(unit())); puts("unit", unit()); return puts("stays", stays())  # in this order: a loss of power between two begins it anew, and the door that this begins does not begin another
  runs("launchctl", "bootout", f"{HIS}/{LABEL}")
  for _ in range(20):  # the one before may still end
    if not (got := runs("launchctl", "bootstrap", HIS, str(AGENT))).returncode: return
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
  if any(runs(*USERS, *does).returncode for does in (["daemon-reload"], ["enable", "--force", str(UNIT)], ["restart", UNIT.name])):
    UNIT.unlink()
    subprocess.Popen([KEPT / "begin"], stdin=-3, stdout=-3, stderr=-3, start_new_session=True)
    return f"until furb runs here again. In a container let its start run `{KEPT / 'begin'}`"
  runs("loginctl", "enable-linger")
  who = pathlib.Path.home().owner()
  return "" if pathlib.Path("/var/lib/systemd/linger", who).exists() else f"until you sign in on it. `sudo loginctl enable-linger {who}` changes that"

def may(id):
  """Whether this device came and was not removed since."""
  return bool(had := kept(f"devices/{id}")) and not had.get("removed")
def lets(id, name, on):
  """Removes a device of his, or takes that back. The door ends what it has open."""
  puts(f"devices/{id}", {"computer": kept(f"machines/{name}").get("id") == id, **kept(f"devices/{id}"), "name": name, "removed": not on})
  if not on: opens(name)

def stands():
  if not (on := kept("on")): return {"on": False, **needs()}
  if min(age("open"), age("on")) > 20: puts("on", on); begins()
  way, devices, lacks = kept("open"), [], []
  for at in sorted((KEPT / "devices").glob("[!.]*")):
    one, bell, now = kept(f"devices/{at.name}"), kept(f"notices/{at.name}"), at.name in way.get("here", [])
    if one.get("computer"): continue
    why = bell.get("why")
    says, ink = ("removed", "dim") if one.get("removed") else (f"cannot be called: {why}", "bad") if why else (("open now" if now else "last used {}") + ", notices on" * bool(bell), "good" if now else "dim")
    devices.append({"removed": False, **one, "id": at.name, "seen": at.stat().st_mtime, "says": says, "look": ink, "rings": bool(bell)})
  for key, why in way.get("apart", {}).items(): lacks += [f"**{key}** of your other computers does not hold here: {why}"]
  if why := kept("stays"): lacks += [f"**After a restart** of this computer no device gets in {why}"]
  return {"on": True, "since": on.get("since"), **way, **({"qr": [qr(way["url"], one) for one in ("█▄▀ ", " ▀▄█")]} if way.get("url") else needs()), "devices": devices, "computers": [at.name for at in (KEPT / "machines").glob("[!.]*") if (WAYS / at.name).exists()], "lacks": lacks}

# His computers: Tailscale names them, so each finds the others by itself. `machines/NAME` holds where furb answered there, and `ways/NAME` is what `furb --at NAME` runs.

WAYS = KEPT.parent / "ways"
def fleet():
  """Each other computer of his, with its sessions and what it has free, or with why it says nothing."""
  now = status() if kept("on") else {}; way.status = lambda: now  # each computer would ask Tailscale again
  if now.get("BackendState") != "Running":
    why = "Tailscale is not connected on this computer" if kept("on") else "out of reach while Fleet is off on this computer"
    return [{"machine": at.name, "id": one["id"], "known": True, "removed": False, "sessions": [], "why": why} for at in sorted((KEPT / "machines").glob("[!.]*")) if (one := kept(f"machines/{at.name}")).get("id") and (WAYS / at.name).exists()]
  those = [one for one in (now.get("Peer") or {}).values() if one["UserID"] == now["Self"]["UserID"] and one["OS"] in ("macOS", "linux") and not one.get("Tags")]
  with concurrent.futures.ThreadPoolExecutor(16) as many: return sorted(many.map(tells, those), key=lambda one: one["machine"])
def tells(one):
  name, url, file = label(one), "https://" + one["DNSName"].rstrip("."), f"machines/{label(one)}"
  had = kept(file)
  said = {"machine": name, "id": one["ID"], "known": bool(had), "removed": bool(kept(f"devices/{one['ID']}").get("removed")), "sessions": [], "why": ""}
  if said["removed"]: return said
  if not one["Online"]: return {**said, "why": "asleep", **({"seen": (KEPT / file).stat().st_mtime} if had else {})}
  for port in dict.fromkeys((int(had.get("url", "").rpartition(":")[2] or kept("on")["port"]), kept("on")["port"], 7791)):
    to = {"url": f"{url}:{port}", "at": one["TailscaleIPs"][0], "id": one["ID"]}
    door = Door(**to, patient=4)
    try: got = json.loads(door.asks(f"/now?port={kept('on')['port']}").read())
    except Shut as x:
      said["why"] = str(x)
      if said["why"] != OFF: break
    except (ValueError, ssl.SSLError): said["why"] = f"something else than furb answers at its port {port}"
    except (OSError, http.client.HTTPException) as x: said["why"] = "has too much to do to answer" if door.line else f"does not answer, though it is awake. A firewall there may hold furb back: {x}"; break
    else:
      opens(name, to); os.utime(KEPT / file)  # asleep since then, once it is
      return {**said, "known": True, "why": "", **got}
  return said
def opens(name, to=None):
  """Keeps where furb answers there and lays the way to it, or takes that way. It leads to the text of now, so no older one reads what a newer one kept."""
  if to and kept(file := f"machines/{name}") != to: puts(file, to)
  laid = WAYS / name
  if laid.exists() and laid.read_text()[:60] != pathlib.Path(__file__).with_name("way.py").read_text()[:60]: return  # his own
  if not to: laid.unlink(missing_ok=True)
  elif not laid.is_symlink(): WAYS.mkdir(0o700, True, True); takes(laid, lambda new: new.symlink_to("../remote/kit/way.py"))
