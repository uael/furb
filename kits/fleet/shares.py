"""One set of settings for all his computers: what he changes on one counts on each, and of two changes of one key the newer. Kits in $FURB_HOME/kits come along with their files.

`shared` holds for each key when it changed, its value, and what furb here said at the last look: where that is another one now, he changed it here. A key `kits.NAME` is the digest of that kit."""
import base64, contextlib, hashlib, http.client, json, os, pathlib, re, shutil, subprocess, sys, threading, time
from look import KEPT, WAYS, kept, may, puts
from way import Door, label, status

KITS, lock, news = KEPT.parent / "kits", threading.RLock(), threading.Event()
NAME = re.compile(r"\w[\w-]*")  # of a kit: by `..` the whole home would go out, with its keys
OWN = re.compile(r"memory(_all)?|outside|machines|takes|spare|kits\.(.*\.(from|ports?|lends)|fleet\.alone)")  # what only one computer can mean
RUNS = re.compile(r'"(command|url|env|headers|token|key)":')  # a program or an address with its keys, as a free table can hold

def says(*lines):
  """What furb here answers to each line."""
  got = {}
  with subprocess.Popen([kept("on")["furb"], "link"], stdin=-1, stdout=-1, stderr=-3) as one:
    late = threading.Timer(60, one.kill); late.start()
    one.stdin.write(b"".join(json.dumps({"key": f"s{n}", **line}).encode() + b"\n" for n, line in enumerate(lines))); one.stdin.flush()
    while len(got) < len(lines) and (row := one.stdout.readline()):
      if row[:8] in (b'{"given"', b'{"refuse'): got.update({said["key"]: said for said in json.loads(row).values()})
    late.cancel(); one.terminate()
  if len(got) < len(lines): raise OSError("furb here does not answer")
  return [got[f"s{n}"] for n in range(len(lines))]
def files(name):
  """Each file of a kit here, but what begins with a dot."""
  if not NAME.fullmatch(name): return {}
  at = KITS / name
  return {str(rel): [(at / rel).stat().st_mode & 0o777, base64.b64encode((at / rel).read_bytes()).decode()] for rel in (one.relative_to(at) for one in at.rglob("*")) if (at / rel).is_file() and not any(part[0] == "." or part == "__pycache__" for part in rel.parts)}
def kit(key): return key[:5] == "kits." and NAME.fullmatch(key[5:])
def digest(its): return hashlib.sha256(json.dumps(its, sort_keys=True).encode()).hexdigest()

def stays(key, alone): return OWN.fullmatch(key) or any(f"{key}.".startswith(f"{one}.") for one in alone)
def looks():
  """What holds here, and in `shared` what he changed since the last look."""
  now, alone, rows = {}, [], says({"do": "settings"})[0]["value"]["keys"]
  for one in rows:
    if one["key"] == "kits.fleet.alone": alone = one["value"]
    if one["type"] != "secret" and not any(of.get("type") == "secret" for of in (one["fields"] or {}).values()): now[one["key"]] = one["value"] if one["file"] else None
  alone = [*alone, *(key for key, value in now.items() if RUNS.search(json.dumps(value)))]
  all_, when = kept("shared"), {}
  for at in KITS.iterdir() if KITS.exists() else ():
    if NAME.fullmatch(at.name) and (at / "kit.toml").exists():
      key, made = f"kits.{at.name}", max(one.stat().st_mtime for one in [at, *at.rglob("*")] if one.exists())
      when[key] = made
      now[key] = digest(files(at.name)) if time.time() > made + 10 else all_.get(key, [0, None, None])[2]  # who writes it is at work
  gone = [key for key, one in all_.items() if kit(key) and key not in now and one[1] == one[2] != None]
  now = {key: value for key, value in {**now, **dict.fromkeys(gone if KITS.exists() else ())}.items() if not stays(key, alone)}
  all_ = {key: one for key, one in all_.items() if not stays(key, alone)}
  first = os.path.getmtime(at) if (at := KEPT.parent / "furb.toml").exists() else 0
  for key, value in now.items():
    had = all_.get(key)
    if not had: value is None or all_.update({key: [when.get(key, first), value, value]})
    elif value == had[1]: had[2] = value
    elif value != had[2]: all_[key] = [max(time.time(), had[0] + 0.001), value, value]
  if all_ != kept("shared"): puts("shared", all_)
  return now, all_, alone
def shared(): return {key: one[:2] for key, one in kept("shared").items()}
def joins(theirs):
  """Takes what is newer there, and gives all. A tie goes by the text, so each computer comes to the same."""
  with lock:
    _, all_, alone = looks()
    for key, (at, value) in theirs.items():
      had = all_.get(key, [0, None, None])
      if (at, json.dumps(value)) > (had[0], json.dumps(had[1])) and not stays(key, alone): all_[key] = [at, value, had[2]]
    if all_ != kept("shared"): puts("shared", all_); news.set()
    return shared()
def brings(name, its):
  """Lays the files of a kit here, or takes them away with none. Those of before lie in remote/before."""
  new, at, old = KEPT / ".kit", KITS / name, KEPT / "before" / name
  shutil.rmtree(new, ignore_errors=True)
  for rel, (mode, text) in (its or {}).items():
    if (to := pathlib.PurePath(rel)).is_absolute() or ".." in to.parts: raise ValueError(rel)
    (new / to).parent.mkdir(parents=True, exist_ok=True)
    (new / to).write_bytes(base64.b64decode(text)); (new / to).chmod(mode)
  if at.exists(): shutil.rmtree(old, ignore_errors=True); old.parent.mkdir(exist_ok=True); at.rename(old)
  if its: KITS.mkdir(exist_ok=True); new.rename(at)
def takes(site, door=None):
  """Sets here what changed elsewhere, and says whether a kit still waits for its files."""
  with lock:
    now, all_, _ = looks()
    lacks = {key: one for key, one in all_.items() if one[1] != one[2]}
    waits = False
    for key, one in lacks.items():
      name = key[5:]
      if not kit(key) or (KITS / name).is_symlink() or one[1] and (KITS / name / ".git").exists(): continue  # he works on it there, and a clone has its own way to what is newer
      its = one[1] and door and json.loads(door.asks(f"/kit?name={name}").read())
      if one[1] and (not its or digest(its) != one[1]): waits = True; continue
      brings(name, its); one[2] = one[1]; puts("shared", all_); news.set()  # and its settings count from then on
    sets = [(key, one) for key, one in lacks.items() if key in now and one[1] != now[key] and not kit(key)]
    site.apart = {key: said["why"] for (key, _), said in zip(sets, says(*({"do": "set", "name": key, "value": one[1], "place": "person"} for key, one in sets)) if sets else ()) if "why" in said}
    for key, one in sets:
      if key not in site.apart: one[2] = one[1]
    if sets: puts("shared", all_)
    return waits

def follows(site):
  """Tells each other computer of a change, and one that was away once it is back."""
  met, stood, at = {}, None, 0
  while not site.over:
    hears = news.wait(2)
    is_ = []
    with contextlib.suppress(FileNotFoundError): is_ += (os.stat(one).st_mtime for one in (KEPT.parent / "furb.toml", KITS, *KITS.iterdir()))  # one that goes right now is seen at the next turn
    if not hears and is_ == stood and time.time() < at + 60 or not (KEPT.parent / "lock").exists(): continue
    news.clear()
    stood, at = is_, time.time()
    try:
      takes(site)
      peers = {label(one): one for one in (status().get("Peer") or {}).values() if one["Online"]}
      for one in WAYS.glob("[!.]*"):
        to = kept(f"machines/{one.name}")
        if one.name not in peers or not to.get("url") or not may(to["id"]) or met.get(one.name) == (own := shared()): continue
        with contextlib.suppress(OSError, ValueError, http.client.HTTPException):  # it is away, or its furb is older: the next turn tries again
          theirs = json.loads((door := Door(**to)).asks("/shares", json.dumps(own)).read())
          said, own = own, joins(theirs)
          if not takes(site, door):
            met[one.name] = {key: it for key, it in own.items() if it in (said.get(key), theirs.get(key))}
            if met[one.name] != own: news.set()  # he changed it here while it was asked
    except Exception as why:  # one that ends here would end it for good and in silence
      print(f"The settings of his computers wait: {type(why).__name__} {why}", file=sys.stderr, flush=True)
