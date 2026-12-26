"""The laws of the kit store on the real git, each with its planted fault. In the folder of furb: PYTHONPATH=check python kits/store/check.py"""
import http.server, json, os, pathlib, shutil, socketserver, subprocess, sys, tempfile, threading
if not (stands_in := sys.argv[1:2] == ["github"]): from kit import prove  # for the story makes-it-his.store of check/stories.toml it only stands in, in the folder that it names
here = pathlib.Path(__file__).parent
theirs = pathlib.Path(sys.argv[2] if stands_in else tempfile.mkdtemp()).resolve()  # where the repositories of others stand
theirs.mkdir(exist_ok=True)
owner = {"id": 7}

class GitHub(http.server.BaseHTTPRequestHandler):
  def log_message(self, *_): pass
  def do_GET(self):
    way = self.path.split("?")[0].split("/")[1:]
    if way[0] == "search": said = json.dumps({"items": [{"full_name": "them/furb-hail", "stargazers_count": 42, "pushed_at": "2026-12-01T10:00:00Z"}, {"full_name": "them/furb-old", "stargazers_count": 9, "pushed_at": "2026-01-01T10:00:00Z"}]})
    elif way[0] == "repos": said = json.dumps({"id": 1, "owner": owner})
    else: said = (theirs / "/".join([*way[:2], *way[3:]])).read_text() if (theirs / "/".join([*way[:2], *way[3:]])).exists() else None
    self.send_response(200 if said else 404)
    self.send_header("Content-Length", str(len((said or "").encode())))
    self.end_headers()
    self.wfile.write((said or "").encode())

def git(*words): subprocess.run(["git", "-C", str(theirs / "them/furb-hail"), "-c", "user.name=them", "-c", "user.email=them@example.com", *words], check=True, stdout=subprocess.DEVNULL)
def commits(what, **files):
  for name, text in files.items(): (theirs / "them/furb-hail" / name.replace("_", ".")).write_text(text)
  git("add", "-A")
  git("commit", "-qm", what)

def fresh():
  """The kit of a stranger, as he made it first."""
  subprocess.run(["rm", "-rf", str(theirs / "them")], check=True)
  (theirs / "them/furb-hail").mkdir(parents=True)
  owner["id"] = 7
  git("init", "-q")
  commits("Hail", kit_toml='title = "Hail"\nabout = "Says hello"\n', agent_py='def hail():\n  """Greets."""\n  say("hello")\n\ndef bye():\n  """Parts."""\n  say("bye")\n')

def installs(w):
  """A kit stands there once he read what it can do and said yes, and not before"""
  fresh()
  w.furb = lambda line: sets.append(line) or {"keys": []}
  sets = []
  w.go("/install('them/furb-hail')")
  assert "**Hail** of them/furb-hail" in w.asked[-1][2] and "Says hello" in w.asked[-1][2] and not (w.folder / "home/kits/hail").exists(), w.asked
  got = w.go('="Install it"')
  assert (w.folder / "home/kits/hail/agent.py").exists() and sets[-1]["name"] == "kits.hail.on" and "is on" in got, (sets, got)

def upgrades(w):
  """What is newer runs after his yes to what changes, with his own change on top"""
  installs(w)
  mine = w.folder / "home/kits/hail/agent.py"
  mine.write_text(mine.read_text().replace('say("bye")', 'say("see you")'))
  commits("Hail by a command", agent_py=mine.read_text().replace('say("hello")', 'bash("echo hello")').replace("see you", "bye"))
  w.go("/upgrade()")
  said = w.asked[-1][2]
  assert "- Hail by a command" in said and "+  bash(" in said and "What it did not before: it runs commands." in said and "bash" not in mine.read_text(), said
  w.go('="Take it"')
  assert "bash" in mine.read_text() and "see you" in mine.read_text(), mine.read_text()

def clashes(w):
  """Where both changed one line nothing moves, and he reads which file"""
  installs(w)
  mine = w.folder / "home/kits/hail/agent.py"
  mine.write_text(mine.read_text().replace("hello", "good day"))
  commits("Shorter", agent_py=mine.read_text().replace("good day", "hi"))
  w.go("/upgrade()")
  got = w.go('="Take it"')
  assert "changed the same lines of agent.py" in got and "good day" in mine.read_text() and "<<<" not in mine.read_text(), (got, mine.read_text())

def sold(w):
  """Nothing is taken from a repository that went to somebody else"""
  installs(w)
  commits("Mine now", agent_py="")
  owner["id"] = 8
  before = len(w.asked)
  got = w.go("/upgrade()")
  assert "another owner" in got and len(w.asked) == before, got

def leaves(w):
  """A kit that he takes away leaves what he changed in it"""
  installs(w)
  (w.folder / "home/kits/hail/agent.py").write_text("mine = 1\n")
  got = w.go("/uninstall('hail')")
  assert not (w.folder / "home/kits/hail").exists() and [*(w.folder / "home/store").glob("hail-*/agent.py")] and "stands in" in got, got

def gives(w):
  """A kit of his goes out as one commit with what he read, once nothing private stands in it"""
  subprocess.run(["rm", "-rf", str(theirs / "ada")], check=True)
  for name, text in {"kit.toml": 'title = "Own"\nabout = "Adds up"\n', "README.md": "# Own\n", "LICENSE": "MIT\n", "check.py": "", "agent.py": 'def own():\n  """Of Ada Lovelace."""\n', "notes.local.md": "mine"}.items(): w.put("home/kits/own/" + name, text)
  got = w.go("start(publish, 'own')")
  assert "`agent.py:2` holds `Ada Lovelace`" in str(w.asked) + got and not (theirs / "ada").exists(), (w.asked, got)
  w.put("home/kits/own/agent.py", "def own(): pass\n")
  w.go('="Mended"')
  w.go("/publish('own')")
  said = w.asked[-1][2]
  assert "ada/furb-own" in said and "`agent.py`" in said and "notes" not in said and not (theirs / "ada").exists(), said
  got = w.go('="Publish it"')
  out = subprocess.run(["git", "-C", str(theirs / "ada/furb-own"), "log", "--format=%an %ae %s", "--name-only", "main"], capture_output=True, text=True).stdout
  assert out.startswith("ada 77+ada@users.noreply.github.com Publish own\n") and "agent.py" in out and "notes" not in out and "is public" in got, (out, got)

def slow(w):
  """Where git is slow a look still ends and says which kits it has not seen yet. The next one goes on from there, and asks for none again that did not change"""
  installs(w)
  kits, looks = w.folder / "home/kits", lambda most: w.do_look("", "store", "here", [most])[0]["got"]
  for n in range(9): shutil.copytree(kits / "hail", kits / f"hail{n}")
  w.put("bin/git", f"#!/bin/sh\necho >> {w.folder}/gits\nsleep .3\nexec {shutil.which('git')} \"$@\"\n")
  (w.folder / "bin/git").chmod(0o755)
  w.env["PATH"] = f"{w.folder}/bin:{w.env['PATH']}"
  asked = lambda: len((w.folder / "gits").read_text())
  rows = looks(1)
  assert len(rows) == 10 and any(one.get("late") for one in rows), rows
  rows, first = looks(40), asked()
  assert not any(one.get("late") or one["changed"] or one["newer"] for one in rows), rows
  (kits / "hail3/agent.py").write_text("mine = 1\n")
  rows = looks(40)
  assert [one["name"] for one in rows if one["changed"]] == ["hail3"] and asked() - first == 2, (rows, asked() - first)

(theirs / "bin").mkdir()
(theirs / "bin/gh").write_text(f"""#!/bin/sh
case "$1 $2" in
  "api user") echo '{{"login": "ada", "id": 77, "name": "Ada Lovelace", "company": null}}';;
  "repo create") git init -q --bare -b main "{theirs}/$3";;
esac
""")
(theirs / "bin/gh").chmod(0o755)
os.environ["PATH"] = f"{theirs}/bin:{os.environ['PATH']}"
class Door(socketserver.ThreadingTCPServer):  # a server of http.server asks DNS for the name of the machine, 30 s on a Mac at GitHub
  allow_reuse_address = daemon_threads = True

served = Door(("127.0.0.1", 0), GitHub)
threading.Thread(target=served.serve_forever, daemon=True).start()
at = f"http://127.0.0.1:{served.server_address[1]}"
(theirs / "gitconfig").write_text(f'[url "{theirs}/"]\n  insteadOf = https://github.com/\n')
os.environ.update(FURB_GITHUB_API=at, FURB_GITHUB_RAW=at, GIT_CONFIG_GLOBAL=str(theirs / "gitconfig"))
if stands_in:
  fresh()
  (its := theirs.parent / "python3.new").write_text(f'#!/bin/sh\nexport FURB_GITHUB_API={at} FURB_GITHUB_RAW={at} GIT_CONFIG_GLOBAL={theirs}/gitconfig\nexec {sys.executable} "$@"\n')
  its.chmod(0o755)
  its.rename(theirs.parent / "python3")
  threading.Event().wait()
prove(str(here), {
  installs: ("COMING / name, KITS / name", "COMING / name, COMING / 'x'"),
  upgrades: ('git(at, "add", "-A"); git(at, "commit"', 'git(at, "checkout", "."); git(at, "status"'),
  clashes: ('git(at, "merge", "--abort", fails=True)', "pass"),
  sold: ("!= owned(at)", '== "no"'),
  leaves: ("if not changed(at)", "if True"),
  gives: ("if wrong: raise", "if False: raise"),
  slow: [("one.join(max(0, until - time.time()))", "one.join()"), ('one.get("touched") == now and ', ""), ("and not old", "and None"), ("if old:", "if True:")],
})
