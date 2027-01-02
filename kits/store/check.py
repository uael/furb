"""The laws of the kit store on the real git, each with its planted fault."""
import http.server, json, os, pathlib, shutil, socketserver, subprocess, sys, tempfile, threading
if not (stands_in := sys.argv[1:2] == ["github"]): from kit import prove  # else a stand-in for the story makes-it-his.store, in its folder
here = pathlib.Path(__file__).parent
theirs = pathlib.Path(sys.argv[2] if stands_in else tempfile.mkdtemp()).resolve()  # where the repositories of others stand
theirs.mkdir(exist_ok=True)
OURS = 22837557
owner = {"uael": OURS, "uae1": 9}

class GitHub(http.server.BaseHTTPRequestHandler):
  def log_message(self, *_): pass
  def do_GET(self):
    way = self.path.split("?")[0].split("/")[1:]
    its = lambda name: {"id": 1 + (name == "uael/furb-mist"), "owner": {"id": owner[name.split("/")[0]]}, "full_name": name, "archived": name == "uael/furb-relic"}
    if way[0] == "search": said = json.dumps({"items": [dict(its(name), stargazers_count=stars, pushed_at="2026-12-01T10:00:00Z") for name, stars in ([("uael/" + one.name, 1) for one in sorted((theirs / "uael").iterdir())] if "user:uael" in self.path else [("them/furb-hail", 42), ("them/furb-old", 0), *[("them/Furb-Rain", 0)] * (theirs / "them/Furb-Rain").exists()])]})
    elif way[0] == "repos": said = json.dumps(its(name)) if (theirs / (name := "them/furb-hail" if way[2] == "furb-gale" else "/".join(way[1:3]))).exists() else ""
    else: said = file.read_text() if (file := theirs / "/".join([*way[:2], *way[3:]])).exists() else ""
    self.send_response(200 if said else 404)
    self.end_headers()
    self.wfile.write(said.encode())

def git(*words, at="them/furb-hail"): subprocess.run(["git", "-C", str(theirs / at), "-c", "user.name=them", "-c", "user.email=them@example.com", *words], check=True)
def commits(what, at="them/furb-hail", **files):
  for name, text in files.items(): (theirs / at / name.replace("_", ".")).write_text(text)
  git("add", "-A", at=at)
  git("commit", "-qm", what, at=at)

def fresh():
  """The kit of a stranger, as he made it first, and an official one."""
  for one in "them", "uael", "uae1": shutil.rmtree(theirs / one, ignore_errors=True)
  owner["them"] = 7
  for one in "them/furb-hail", "uael/furb-dew":
    (theirs / one).mkdir(parents=True)
    git("init", "-q", at=one)
  commits("Dew", "uael/furb-dew", kit_toml='title = "Dew"\nabout = "Falls softly"\n', agent_py="")
  commits("Hail", kit_toml='title = "Hail"\nabout = "Says hello"\n', agent_py='def hail():\n  """Greets."""\n  say("hello")\n\ndef bye():\n  """Parts."""\n  say("bye")\n', hail_py="print('hello')\n")
  for path in "bin/hail", "tool":
    (at := theirs / "them/furb-hail" / path).parent.mkdir(exist_ok=True)
    at.write_text("#!/bin/sh\n")
  commits("Programs")

def installs(w, again=False):
  """A kit stands there once he read what it can do and said yes to its card, as that one said, whatever became of another. No clone stays behind a no, a stop or what is no kit. The list says the same of it as the question"""
  mine = w.folder / "home/kits/hail/agent.py"
  w.sets, stands = [], ["/a/.furb/furb.toml", "/h/projects/2d4010cf0a42/furb.toml", "/projects/h/furb.toml"]  # which hold a line of it
  def furb(line):
    if line["do"] == "set": w.sets.append(line); stands.pop(0)
    return {"keys": [{"key": f"kits.{name}.on", "file": [*stands[:1], 1]} for name in ("hail", "own") if stands]}
  w.furb, w.stands = furb, stands
  fresh()
  if again:
    git("clone", "-q", "https://github.com/them/furb-hail", mine.parent)
    git("config", "furb.owner", "1 7", at=mine.parent)
    return mine
  git("init", "-q", "furb-bare", at="them")
  shutil.copytree(theirs / "them/furb-hail", theirs / "uae1/furb-hail")
  commits("Other", "uae1/furb-hail", agent_py="")
  asks = lambda *those: [w.go(f"/# @ada\ninstall('{one}')") for one in those]
  assert "is not a kit" in (got := asks("them/furb-bare", "them/furb-hail")[0]), got
  w.go("/# @ada\nstop()")
  w.go("await install('them/furb-gale')")  # its older name
  asks("them/furb-hail", "uae1/furb-hail")
  row, card = w.do_look("", "store", "about", ["them/furb-hail"])[0]["got"], w.asked[-2][2]
  assert "can run its own files: bin/hail, hail.py, tool" in row in card and "**Hail** from them/furb-hail" in card and "Says hello" in card and not mine.parent.exists(), (row, card)
  no, yes, late = [w.go(f'="{said}"') for said in ("Not now", "Install it", "Install it")]
  assert "Refused" in no and "is on" in yes and "others in this project" in yes and "hail is already installed" in late and not (left := os.listdir(w.folder / "home/store")), (no, yes, late, left)
  subprocess.run([sys.executable, "-B", w.kits["store"] / "store.py", "drop ../kits"], env=w.env)
  assert "Greets" in mine.read_text() and [one["place"] for one in w.sets] == ["project", "private", "person"], w.sets
  return mine

def updates(w):
  """What is newer runs after his yes to what changes, with his own change on top. Where both changed one line nothing moves, and he reads which file"""
  mine = installs(w)
  mine.write_text(mine.read_text().replace('say("bye")', 'say("see you")'))
  git("branch", "fix")
  commits("Hail by a command", agent_py=mine.read_text().replace('say("hello")', 'bash("echo hello")').replace("see you", "bye"), check_py="import os\n")
  n, root, w.env["FURB_ROOT"] = len(w.asked), w.env["FURB_ROOT"], "/x/furb/0.5.0-1a2b3c"
  assert "hail" not in (got := w.go("/# @ada\nupdate('furb')")) and len(w.asked) == n, got
  w.env["FURB_ROOT"] = root
  w.go("/update()")
  assert "Nothing changed in hail" in w.go('="Not now"')
  git("branch", "-D", "fix")
  git("branch", "fix/crash")  # which git cannot keep beside the first
  w.go("/update()")
  said = w.asked[-1][2]
  assert "- Hail by a command" in said and "+  bash(" in said and "+import os" in said and "New in what it can do: it runs commands." in said and "bash" not in mine.read_text(), said
  got = w.go('="Update it"')
  assert "is updated to" in got and "bash" in mine.read_text() and "see you" in mine.read_text(), (got, mine.read_text())
  commits("Shorter", agent_py=mine.read_text().replace("see you", "ciao"))
  w.go("/update()")
  got = w.go('="Update it"')
  assert "changed the same lines of agent.py" in got and "see you" in mine.read_text() and "<<<" not in mine.read_text(), (got, mine.read_text())

def renamed(w):
  """A kit goes on under the name that its maker gives it now, by no address is it installed twice, and one that is off stays off. An update is no change of his"""
  mine = installs(w, True)
  w.do_kit = lambda *_: (None, "it is off")
  (theirs / "them/furb-gale").symlink_to("furb-hail")  # GitHub still leads there by its older name
  git("remote", "set-url", "origin", "https://github.com/them/furb-gale", at=mine.parent)
  commits("Sleet", kit_toml='name = "sleet"\ntitle = "Hail"\n')
  w.go("/update()")
  got = w.go('="Update it"') + w.go("/install('them/furb-hail')")
  assert "sleet is updated to" in got and "kit sleet is already installed" in got, got
  assert "furb-gale" not in (got := (mine.parent.parent / "sleet/.git/config").read_text()), got
  assert "Your changes" not in (got := w.go("/uninstall('sleet')")), got

def yields(w):
  """An official kit that comes with furb by now takes the place of the copy that he installed, unless he changed that. One of somebody else stays"""
  fresh()
  (theirs / "uael/furb-mist").mkdir()
  git("init", "-q", at="uael/furb-mist")
  commits("Mist", "uael/furb-mist", kit_toml='title = "Mist"\n')
  has, root = w.folder / "home/kits", w.folder / "newer"
  for name, whose, owner_ in ("dew", "uael", OURS), ("mist", "uael", OURS), ("hail", "them", 7):
    (root / "kits" / name).mkdir(parents=True)
    git("clone", "-q", f"https://github.com/{whose}/furb-{name}", has / name)
    git("config", "furb.owner", f"1 {owner_}", at=has / name)
  (has / "mist/kit.toml").write_text('title = "My mist"\n')
  w.env["FURB_ROOT"] = str(root)
  got = w.do_look("", "store", "yields", [str(root)])
  assert got[1] is None and not (has / "dew").exists() and "My mist" in (has / "mist/kit.toml").read_text() and (has / "hail").exists(), (got, os.listdir(has))

def official(w):
  """A kit of the account that furb comes from comes, and gets newer with furb, by his word alone. An agent asks for it in one line, unless he picked it by its name on a card, and what only looks like it is asked about as any other"""
  fresh()
  shutil.copytree(theirs / "uael", theirs / "uae1")
  w.furb, dew = lambda line: {"keys": []}, "uael/furb-dew"
  commits("Fog", dew, kit_toml='name = "fog"\n' + (toml := theirs / dew / "kit.toml").read_text())
  for n, other in enumerate(("uael/furb-gale", "uae1/furb-dew", "https://evil.example/github.com/" + dew), 1):
    w.go(f"/# @ada\ninstall('{other}')")
    assert len(w.asked) == n and "with your rights" in w.asked[-1][2] and "Refused" not in w.go('="Not now"'), (other, w.asked)
  commits("Asks", dew, kit_toml=toml.read_text() + "asks = true\n")
  for who in "/# @ada\n", "await ":
    w.go(f"{who}install('{dew}')")
    assert w.asked[-1][2].startswith("**Dew**, an official kit from uael/furb-dew: Falls softly\n\nIf you install it, it works in all"), w.asked
    w.go('="Not now"')
  git("reset", "-q", "--hard", "HEAD~", at=dew)
  for other, pick, more in (dew, "None", 1), ("dew", "Drops of dew", 1), ("dew", "The kit dew", 0), (dew, "The kit " + dew, 0), ("uael/furb-gale", "The kit uael/furb-gale", 1):
    n = len(w.asked)
    w.go(f"await choose('Do you want {other}?', {{'The kit {other}': [80, 'It falls'], 'Drops of dew': [79, 'By hand'], 'None': [79, 'It is dry']}}, many=True)\nprint(await install('{other}'))")
    w.go(f'=["{pick}"]')
    assert len(w.asked) == n + 1 + more, w.asked[n:]
    w.go('="Not now"' if more else "await uninstall('fog')")
  assert "kit fog is on" in (got := w.go(f"/# @ada\ninstall('{dew}')")), got
  commits("Dew at noon", dew, agent_py="1\n")
  (theirs / "install.sh").write_text("")
  w.env["FURB_ROOT"] = "/x/furb/0.0.0-1a2b3c"
  shutil.copytree((dew := w.folder / "home/kits/dew"), dew.parent / "lost")
  (at := dew.parent / "lost/.git/config").write_text(at.read_text().replace("furb-dew", "furb-lost"))
  n, got = len(w.asked), w.go("/# @ada\nupdate('furb')")
  assert "furb is updated" in got and "fog is updated" in got and "lost could not be" in got and len(w.asked) == n and w.do_look("", "store", "here", [40])[0]["got"][0]["by"] == "official", (got, w.asked)

def by_name(w):
  """The name of an official kit is enough, also its title or a name that its repository lacks yet, and leads to nobody else. One that is no kit, comes with furb, stands here or was for an older furb is refused with what to do"""
  fresh()
  w.furb, ada = lambda line: {"keys": []}, lambda one: w.go(f"/# @ada\ninstall('{one}')")
  for one in "mist", "relic": shutil.copytree(theirs / "uael/furb-dew", theirs / f"uael/furb-{one}")
  commits("Haze", "uael/furb-mist", kit_toml='name = "haze"\ntitle = "Morning fog"\nabout = "Hides"\n')
  owner["uael"] = 9
  got = ada("dew")
  owner["uael"] = 22837557
  assert "no official kit is called dew" in got, got
  no = {"hail": "no official kit is called hail. All stand in /kits,", "dwe": "The nearest: dew. ", "images": "comes with furb", "relic": "of an older furb", "uael/furb-relic": "of an older furb"}
  for one, why in no.items(): assert why in (got := ada(one)) and "fatal" not in got, (one, got)
  assert "kit dew is on" in (got := ada("Dew")) and "kit haze is on" in (got := ada("haze")), got
  for one in "dew", "haze", "morning-fog": assert "already installed" in (got := ada(one)), got
  assert not w.asked and len(rows := w.do_look("", "store", "others", [])[0]["got"]) == 4 and {"haze"} < {one["as"] for one in rows}, (w.asked, rows)
  shutil.copytree(theirs / "them/furb-hail", theirs / "them/Furb-Rain")
  ada("them/Furb-Rain")
  assert "kit rain is on" in (got := w.go('="Install it"')) and "rain" in {one["name"] for one in w.do_look("", "store", "others", [])[0]["got"]}, got

def gone(w):
  """One whose repository is gone is named and holds up no other, and two that are newer take one yes. Nothing is taken from a repository that went to somebody else"""
  kits = installs(w, True).parent.parent
  for one in "drop", "rain": shutil.copytree(kits / "hail", kits / one)
  (at := kits / "drop/.git/config").write_text(at.read_text().replace("furb-hail", "furb-lost"))
  (at := kits / "rain/.git/config").write_text(at.read_text().replace("furb-hail", "furb-hail/"))
  assert {one["by"] for one in w.do_look("", "store", "here", [40])[0]["got"] if one["name"] in ("hail", "rain")} == {"by them"}
  commits("Louder", agent_py="def hail(): say('HELLO')\n")
  w.go("/update()")
  said = w.asked[-1][2]
  assert "**hail** has an update" in said and "**rain** has an update" in said and "```diff" not in said and "/update rain" in said, said
  got = w.go('="Update all"')
  assert "drop could not be checked" in got and "hail is updated to" in got and "rain is updated to" in got, got
  commits("Mine now", agent_py="")
  owner["them"], before = 8, len(w.asked)
  assert "another repository or owner" in (got := w.go("/update()")) and len(w.asked) == before, got

def leaves(w):
  """A kit that he takes away goes with its settings and leaves what he changed. One of no repository keeps all"""
  (mine := installs(w, True)).write_text("1")
  for words in ("switch", "-qc", "mine"), ("commit", "-qam", "Mine"), ("switch", "-q", "-"): git(*words, at=mine.parent)  # on a branch that he left
  w.sets.clear()
  w.stands.append("/a/.furb/furb.toml")
  assert "own was not installed" in w.go("/uninstall('own')") and not w.sets, w.sets
  got = w.go("/uninstall('hail')")
  assert not mine.parent.exists() and [*(w.folder / "home/store").glob("hail-*/agent.py")] and "Your changes" in got and w.sets[-1]["place"] == "project" and "others in this project" in got, (got, w.sets)
  installs(w, True)
  w.furb = lambda line: w.sets.append(line) if line["do"] == "set" else {"keys": [{"key": f"kits.hail.{one}", "file": ["/a/.furb/furb.toml", 1]} for one in ("from", "on")]}
  assert "is uninstalled" in (got := w.go("/uninstall('hail')")) and not w.sets and not mine.exists(), (got, w.sets)
  w.go("/# @ada\ninstall('them/furb-hail')")
  assert "is on" in (got := w.go('="Install it"')) and not w.sets, (got, w.sets)

def gives(w):
  """A kit of his goes out as one commit with what he read, once nothing private stands in it"""
  shutil.rmtree(theirs / "ada", ignore_errors=True)
  for name, text in {"kit.toml": 'title = "Own"\nabout = "Adds up"\n', "README.md": "# Own\n", "LICENSE": "MIT\n", "check.py": "", "agent.py": 'def own():\n  """Of Ada Lovelace."""\n', "notes.local.md": "mine"}.items(): w.put("home/kits/own/" + name, text)
  got = w.go("start(publish, 'own')")
  assert "`agent.py:2` holds `Ada Lovelace`" in str(w.asked) + got and not (theirs / "ada").exists(), (w.asked, got)
  assert {"name": "own", "own": True} in (rows := w.do_look("", "store", "here", [40])[0]["got"]), rows
  w.put("home/kits/own/agent.py", "def own(): pass\n")
  w.go('="Mended"')
  w.go("/publish('own')")
  said = w.asked[-1][2]
  assert "ada/furb-own" in said and "`agent.py`" in said and "notes" not in said and not (theirs / "ada").exists(), said
  got = w.go('="Publish it"')
  out = subprocess.run(["git", "-C", str(theirs / "ada/furb-own"), "log", "--format=%an %ae %s", "--name-only", "main"], capture_output=True, text=True).stdout
  assert out.startswith("ada 77+ada@users.noreply.github.com Publish own\n") and "agent.py" in out and "notes" not in out and "is public" in got, (out, got)
  w.put("home/kits/own/kit.toml", 'title = "Own"\nabout = "Sums up"\n')
  w.go("/publish('own')")
  w.go('="Publish it"')
  assert "Sums up" in (theirs / "edited").read_text(), "GitHub says what was true at first"

def slow(w):
  """Where git is slow a look still ends and says which kits it has not seen yet. The next one goes on from there, and asks for none again that did not change"""
  kits, looks = installs(w, True).parent.parent, lambda most: [one for one in w.do_look("", "store", "here", [most])[0]["got"] if "own" not in one]
  for n in range(4): shutil.copytree(kits / "hail", kits / f"hail{n}")
  w.put("bin/git", f"#!/bin/sh\necho >> {w.folder}/gits\nsleep .3\nexec {shutil.which('git')} \"$@\"\n")
  (w.folder / "bin/git").chmod(0o755)
  w.env["PATH"] = f"{w.folder}/bin:{w.env['PATH']}"
  asked = lambda: len((w.folder / "gits").read_text())
  rows = looks(.3)
  assert len(rows) == 5 and any(one.get("late") for one in rows), rows
  rows, first = looks(40), asked()
  assert not any(one.get("late") or one["changed"] or one["newer"] for one in rows), rows
  (kits / "hail3/agent.py").write_text("1")
  rows = looks(40)
  assert [one["name"] for one in rows if one["changed"]] == ["hail3"] and asked() - first == 2, (rows, asked() - first)

def furbs(w):
  """A newer furb is looked for once a day by all windows together, and its installer runs by his word alone"""
  tag, kept, asked = "https://github.com/uael/furb/releases/tag/v", w.folder / "home/store/furb.json", lambda: len((theirs / "asked").read_text())
  look = lambda root="/x/furb/0.5.0-1a2b3c": w.do_look("", "store", "newest", [root])[0]["got"]
  (theirs / "asked").write_text("")
  (theirs / "latest").write_text("https://hotel.example/furb/0.9.0")
  assert not look() and not kept.exists(), "a hotel gives no release"
  (theirs / "latest").write_text(tag + "0.10.0")
  assert look() == look() == tag + "0.10.0" and asked() == 2 and not look("/x/furb/0.10.0-1a2b3c") and not look("/src/furb"), (look(), asked())
  kept.write_text("[")
  assert look() and asked() == 3, "a file that was cut is asked anew"
  (theirs / "install.sh").write_text(f'echo "$XDG_DATA_HOME" > {theirs}/came\n')
  w.env |= {"FURB_ROOT": "/private/x/furb/0.5.0-1a2b3c", "HOME": str(w.folder)}
  w.put(".local/bin/not", "")
  (w.folder / ".local/bin/furb").symlink_to("/x/furb/0.5.0-1a2b3c/furb")
  w.go("await update('furb')")
  assert "**furb 0.10.0** is out" in w.asked[-1][2] and "Nothing changed in furb" in w.go('="Not now"') and not (theirs / "came").exists(), w.asked
  got = w.go("/# @ada\nupdate('furb')")
  assert "furb is updated to 0.10.0" in got and (theirs / "came").read_text() == "/x\n", got
  (theirs / "install.sh").write_text("echo full >&2; exit 1")
  assert "full" in (got := w.go("/# @ada\nupdate('furb')")), got
  w.env["FURB_ROOT"] = "/src/furb"
  assert "did not come by" in (got := w.go("/update('furb')")), got

(theirs / "bin").mkdir()
(theirs / "bin/curl").write_text(f"""#!/bin/sh
printf 1 >> {theirs}/asked
case "$*" in *install.sh) cat {theirs}/install.sh;; *) cat {theirs}/latest;; esac
""")
(theirs / "latest").write_text("https://github.com/uael/furb/releases/tag/v0.0.1")
(theirs / "bin/gh").write_text(f"""#!/bin/sh
case "$1 $2" in
  "api user") echo '{{"login": "ada", "id": 77, "name": "Ada Lovelace", "company": null}}';;
  "repo create") git init -q --bare -b main "{theirs}/$3";;
  "repo edit") echo "$*" > "{theirs}/edited";;
esac
""")
for one in "curl", "gh": (theirs / "bin" / one).chmod(0o755)
os.environ["PATH"] = f"{theirs}/bin:{os.environ['PATH']}"
served = socketserver.ThreadingTCPServer(("127.0.0.1", 0), GitHub)  # HTTPServer asks DNS for 30 s on a Mac at GitHub
threading.Thread(target=served.serve_forever, daemon=True).start()
at = f"http://127.0.0.1:{served.server_address[1]}"
(theirs / "gitconfig").write_text(f'[url "{theirs}/"]\n  insteadOf = https://github.com/\n  insteadOf = https://evil.example/github.com/\n')
os.environ.update(FURB_GITHUB=at, GIT_CONFIG_GLOBAL=str(theirs / "gitconfig"))
if stands_in:
  fresh()
  (its := theirs.parent / "python3.new").write_text(f'#!/bin/sh\nexport FURB_GITHUB={at} GIT_CONFIG_GLOBAL={theirs}/gitconfig\nexec {sys.executable} "$@"\n')
  its.chmod(0o755)
  its.rename(theirs.parent / "python3")
  threading.Event().wait()
prove(f"{here} {here.parent / 'questions'}", {
  installs: [('return can(files_of(pathlib.Path(at) / "kit"))', 'return can(dict(files_of(pathlib.Path(at) / "kit"), more=[]))'), ("COMING / coming, at)", "COMING / coming, COMING / 'x')"), ('f"{name}.{time.time_ns()}"', "name"), ('finally: _store("drop", one["at"])', "finally: pass"), ('partition(".")[0]).exists()', 'partition(".")[0]) == 0'), ("drop(at.name); raise", "raise"), ("raise Refused(said)", "return said"), ('(r"/\\.furb", "project"), ', ""), ('url.replace(found[1], got["full_name"])', "url"), ('not name.lower().endswith((".md", *IMAGES))', 'name.endswith(".py")'), ("if coming in os.listdir(COMING): ", ""), ("uninstalls it.{shared}", "uninstalls it.")],
  updates: [("filter(official, clones())", "clones()"), ('git(at, "add", "-A"); git(at, "commit"', 'git(at, "checkout", "."); git(at, "status"'), ("_runs(one):", "_runs(one, kit=0):"), ("elif asked: told", "elif told: told"), ('git(at, "merge", "--abort", fails=True)', "pass"), (', ("check.py", "README.md"))', ",)"), ('"--prune", "origin", "HEAD"', '"origin", "HEAD"')],
  renamed: [("at.rename(KITS / now)", "pass"), ("if url != origin(at)", "if 0"), ("if on: await", "await"), ('says(files.get("kit.toml", ""), "name") or at.name', "at.name"), ('if whose and kept(one, "furb", "owner") == whose', "if 0"), (', "+refs/heads/*:refs/remotes/origin/*"', "")],
  yields: [('ROOT + "/kits") and not changed(at)', 'ROOT + "/kits")'), ("if official(at) and at.name in", "if at.name in"), ("shutil.rmtree(at.rename(", "str((")],
  official: [('"name") or name', '"name") and name'), ('if hand.get()[:1] == "@": return said', ""), ("(?:https://(?:[^/@]+@)?|(?:ssh://)?git@)github", ".*github"), ("free=not re", "free=True or re"), ("filter(official, clones())", "()"), ("if name == at.name: raise", "if name: raise"), ('"22837557"', '"7"'), ('"official" if official(at)', '"official" if 0'), ('said.rpartition("”: ")[2]) for', 'said) for'), ('(/install |\\bkit |uael/furb-)', ''), ('one.get("free") and _picked(', '_picked(')],
  by_name: [("if alone and not ours(whose)", "if alone and not whose"), ("there(alone[1]); ", ""), ("if closed and ours(whose)", "if None"), ('if one["official"]: one', "if 0: one"), ('.lower().replace(" ", "-"): one', ": one"), ('one["name"]: one for one in those}', "}"), ('says(toml, "name") or one["full_name"]', 'one["full_name"]'), ("url.lower()", "url"), ('one["full_name"].lower()', 'one["full_name"]'), ('f"The nearest: {\', \'.join(near)}. " * bool(near)', '""')],
  gone: [("!= whose:", '== "no":'), ("if name == at.name: raise", "raise"), ('.rstrip("/"))[-2]', ")[-2]"), ("diff if alone else", "diff if True else"), ("for one in asked: await takes(one)", "await takes(asked[0])")],
  leaves: [("if not changed(at)", "if True"), ('await _store("has", kit)', "pass"), ('f"kits.{name}.from"', '"from"'), ('f"kits.{name}.from"', 'f"kits.{name}.{what}from"'), ('"--all", "--not"', '"HEAD", "--not"')],
  gives: [("if wrong: raise", "if False: raise"), (' and (at.is_symlink() or not origin(at))]', ' and origin(at)]'), ('"--description", says(toml, "about")[:350], ', "")],
  furbs: [("- at < most", "- at < 0"), ("if not number(one := out.stdout)", "if not (one := out.stdout)"), ("[*map(int, found.groups()[:3])]", "[*found.groups()[:3]]"), ('one.get("free") and hand.get()[:1] == "@"', 'one.get("free")'), ("ValueError): at, one", "KeyError): at, one"), ("if out.returncode: raise Fault(out.stderr.strip()[-600:])", ""), ("not number(ROOT)", "0"), ("os.readlink(link) if os.path.islink(link) else ", "")],
  slow: [("one.join(max(0, until - time.time()))", "one.join()"), ('one.get("touched") == now and ', ""), ("and not old", "and None"), ("if old:", "if True:")],
})
