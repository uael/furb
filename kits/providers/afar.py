"""The accounts of one machine answer for the sessions of another one of his: `serve` there, `relay` here. No key or sign-in leaves the machine that has it."""
import base64, contextlib, json, os, shlex, shutil, subprocess, sys, tempfile, threading, time
from common import HOME, load, publishes, save, say, stands

WAY = os.path.join(os.path.dirname(HOME), "ports", "providers")  # what `furb carries MACHINE "port providers"` runs there
KEPT = os.path.join(HOME, "afar.json")
FULL = [0]  # until when the machines that this reply asks are at their limit


def offers(settings, told, machines):
  """Keeps what a request of another machine is answered with, and the way by which it comes, while this one lends."""
  if not settings.get("lends", True):
    for one in WAY, KEPT:
      with contextlib.suppress(FileNotFoundError): os.remove(one)
    return
  mine = {name: one for name, one in told["models"].items() if name.partition("/")[0] not in machines and name not in load(stands("near"))}
  first = next((one for one in [told["first"]] if one and {one, one.rpartition("/")[0]} & mine.keys()), None)
  save(KEPT, {"settings": dict(settings, machines=[]), "told": dict(told, models=mine, first=first, names={"cheap": first} if first else {})})  # no request and no default goes on to a third one
  publishes(WAY, "afar", "PATH=%s " % shlex.quote(os.environ["PATH"]))


def serve(main):
  """One request of another machine. Once it is gone stdin ends, and the model stops."""
  asked, kept = json.loads(sys.stdin.readline()), load(KEPT)
  with tempfile.TemporaryDirectory() as folder:
    for name, data in asked["images"].items():
      with open(os.path.join(folder, os.path.basename(name)), "wb") as file: file.write(base64.b64decode(data))
    os.chdir(folder)
    save(os.path.join(folder, "ask.json"), dict(asked["ask"], settings=kept["settings"], images=folder))
    def gone():
      while os.read(0, 65536): pass
      shutil.rmtree(folder, True)
      os._exit(0)
    threading.Thread(target=gone, daemon=True).start()
    main()


def offered(): return load(KEPT).get("told", {})


def learns(at, told):
  """What the accounts of that machine answer, kept for while it sleeps."""
  save(stands("far", at), told)


def adds(machines, told):
  """Puts into `told` what no account here answers and one of another machine does. Gives the model that such a machine takes first."""
  near, first = {}, None
  for at in machines:
    theirs = load(stands("far", at))
    for name, one in theirs.get("models", {}).items():
      if one.get("by") and (name in near or not told.get(name, {}).get("by")):
        near.setdefault(name, []).append(at)
        told[name] = dict(one, by="%s on %s" % (one["by"], near[name][0]), why=None)
    first = first or theirs.get("first")
  save(stands("near"), near)
  return first


def near(model, machines):
  """Those of these machines that answer it now, whatever its effort."""
  return [one for name, at in load(stands("near")).items() if (model + "/").startswith(name + "/") for one in at if one in machines and FULL[0] < time.time()]


def relay(ask, machines, named, spare, tells):
  """One reply by another machine, or nothing at its limit, where a `spare` here goes on. While none answers it waits, and once words came it never asks twice."""
  images = {}
  for name in named:
    with contextlib.suppress(OSError), open(os.path.join(ask["images"], name), "rb") as file: images[name] = base64.b64encode(file.read()).decode()
  line = json.dumps({"ask": ask, "images": images}) + "\n"
  for tries in range(1, 1 << 30):
    for at in machines:
      spoke = done = False
      with subprocess.Popen([os.environ["FURB"], "carries", at, "port providers"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding="utf-8") as link:
        with contextlib.suppress(BrokenPipeError):
          link.stdin.write(line)
          link.stdin.flush()
        for got in link.stdout:
          try: one = json.loads(got)
          except ValueError: continue
          if "used" in one: one["used"]["by"] += " on " + at
          if one.get("waits"): one["waits"] = "%s: %s" % (at, one["waits"])
          host = one.pop("gone", False)  # one that is down there is waited for, as from here
          if one.get("waits") and not (host or spoke or "turn" in one) and spare():
            link.kill()
            FULL[0] = one.get("until") or 9e9
            return tells("your fallback goes on. " + one["waits"], turn=True)
          spoke, done = spoke or "text" in one, done or "done" in one
          say(**one)  # behind `done` that one keeps the cache warm, until furb stops this
        link.kill()
      if done: return True
      if spoke: return say(done="cut: the link to %s broke off" % at) or True
    say(waits="%s doesn't answer, and its account has %s" % (" and ".join(machines), ask["model"]), until=None)
    if not os.path.exists("ask.json"): return True
    time.sleep(min(60, 2 ** tries))
