"""The accounts of one machine answer for the sessions of another one of his: `serve` there, `relay` here. No key or sign-in leaves the machine that has it."""
import base64, contextlib, json, os, shutil, subprocess, sys, tempfile, threading, time
from common import HOME, load, save, say, stands

WAY = os.path.join(os.path.dirname(HOME), "ports", "providers")  # what `furb carries MACHINE "port providers"` runs there
KEPT = os.path.join(HOME, "afar.json")


def offers(settings, told):
  """Keeps what a request of another machine is answered with, and the way by which it comes, while this one lends."""
  if not settings.get("lends", True):
    for one in WAY, KEPT:
      with contextlib.suppress(FileNotFoundError): os.remove(one)
    return
  save(KEPT, {"settings": dict(settings, machines=[]), "told": told})  # no request goes on to a third one
  os.makedirs(os.path.dirname(WAY), 0o700, True)
  link, here = os.path.join(HOME, "kit"), os.path.dirname(os.path.abspath(__file__))
  if not os.path.islink(link) or os.readlink(link) != here:  # it follows each update
    os.symlink(here, part := "%s.%d" % (link, os.getpid()))
    os.replace(part, link)
  import shlex
  save(WAY, "#!/bin/sh\nPATH=%s FURB_HOME=%s exec python3 -BS %s afar\n" % (shlex.quote(os.environ["PATH"]), shlex.quote(os.path.dirname(HOME)), shlex.quote(os.path.join(link, "start.py"))))
  os.chmod(WAY, 0o700)


def serve(main):
  """One request of another machine. Once it is gone stdin ends, and the model stops."""
  asked, kept = json.loads(sys.stdin.readline()), load(KEPT)
  if "ask" not in asked: return say(**kept["told"])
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


def theirs(at): return load(stands("far", at))


def learns(at, lends):
  """What the accounts of that machine answer, kept for while it sleeps."""
  if not lends: return save(stands("far", at), {})
  got = subprocess.run([os.environ["FURB"], "carries", at, "port providers"], input='{"do": "models"}\n', capture_output=True, encoding="utf-8", timeout=30)
  with contextlib.suppress(ValueError, IndexError): save(stands("far", at), json.loads(got.stdout.splitlines()[-1]))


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


def near(model):
  """The machines that answer it, whatever its effort."""
  return next((at for name, at in load(stands("near")).items() if model == name or model.startswith(name + "/")), [])


def relay(ask, machines, named):
  """One reply by another machine. While none answers it waits, and once words came it never asks twice."""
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
          spoke, done = spoke or "text" in one, done or "done" in one
          say(**one)  # behind `done` that one keeps the cache warm, until furb stops this
        link.kill()
      if done: return
      if spoke: return say(done="cut: the link to %s broke off" % at)
    say(waits="%s doesn't answer, and its account has %s" % (" and ".join(machines), ask["model"]), until=None)
    if not os.path.exists("ask.json"): return
    time.sleep(min(60, 2 ** tries))
