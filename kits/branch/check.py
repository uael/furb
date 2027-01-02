"""What the kit branch holds, each with its planted fault. Two of its stories stand in check/stories.toml"""
import json, os, pathlib, shutil, subprocess, sys, tempfile
import kit, play

HERE = pathlib.Path(__file__).resolve().parent
BEGIN = "git init -q -b main . && git config user.email a@b.c && git config user.name Ada && printf 'one\\ntwo\\nthree\\n' > a.txt && git add a.txt && git commit -qm 'The first text'"

def back(w):
  """After an absence the agent reads where git stands before it answers"""
  w.now += 9
  w.go(f"await bash({BEGIN!r})")
  w.go("+2000")
  got = w.go("@What now?")
  assert "The first text" in got.partition("#turn")[0]

def apart(w):
  """Two repositories of a project with one name of a branch have each its own pull request"""
  with tempfile.TemporaryDirectory() as at:
    gh = pathlib.Path(at, "gh")
    gh.write_text('#!/bin/sh\ncat "$PWD.json"\n')
    gh.chmod(0o755)
    w.env = w.env | {"PATH": f"{at}:{os.environ['PATH']}"}
    for name in ("red", "blue"):
      pathlib.Path(at, name + ".json").write_text(json.dumps({"title": name, "url": name, "statusCheckRollup": []}))
      subprocess.run(f"mkdir {name} && cd {name} && {BEGIN} && git init -q --bare ../{name}.git && git remote add origin ../{name}.git && git push -qu origin main", shell=True, cwd=at, check=True)
      got, why = w.do_look("", next(iter(w.kits)), "stands", [f"{at}/{name}"])
      assert why is None and got["pull"]["title"] == name, (got, why)

def late(w):
  """While GitHub gives no answer the branch stands there in time with the request of before, and a hung git is named"""
  with tempfile.TemporaryDirectory() as at:
    gh = pathlib.Path(at, "gh")
    gh.write_text("#!/bin/sh\nexec sleep 30\n")
    gh.chmod(0o755)
    w.env = w.env | {"PATH": f"{at}:{os.environ['PATH']}"}
    subprocess.run(f"mkdir one && cd one && {BEGIN} && git init -q --bare ../o.git && git remote add origin ../o.git && git push -qu origin main", shell=True, cwd=at, check=True)
    asks = lambda: w.do_look("", next(iter(w.kits)), "stands", [f"{at}/one"])
    got, why = asks()
    assert why is None and got["branch"] == "main" and got["pull"] is None, (got, why)
    [kept] = pathlib.Path(w.env["FURB_PROJECT"]).glob("git-pull-*.json")
    kept.write_text(json.dumps({"branch": "main", "at": 0, "pull": {"title": "before", "url": "u"}}))
    got, why = asks()
    assert why is None and got["pull"]["title"] == "before", (got, why)
    git = pathlib.Path(at, "git")
    git.write_text(f'#!/bin/sh\n[ "$3" = status ] && exec sleep 30\nexec {shutil.which("git")} "$@"\n')
    git.chmod(0o755)
    got, why = asks()
    assert "status" in str(why) and "timed out" in str(why), (got, why)

URL = "https://github.com/o/r/pull/7"
GH = """#!/bin/sh
d=$(dirname "$0")
case "$1 $2" in
  "pr create") echo https://github.com/o/r/pull/7 ;;
  "pr view") cat $d/pull.json ;;
  "run view") echo assert total broke ;;
  "repo view") echo '{"viewerDefaultMergeMethod": "SQUASH"}' ;;
  "pr merge") echo "$@" > $d/merged ;;
esac
"""

def stands(at, head, how="FAILURE", state="OPEN", clash="MERGEABLE"):
  check = {"name": "tests", "status": "COMPLETED", "conclusion": how, "detailsUrl": "https://github.com/o/r/actions/runs/1/job/2"}
  pathlib.Path(at, "pull.json").write_text(json.dumps({"number": 7, "title": "t", "url": URL, "state": state, "isDraft": False, "mergeable": clash, "headRefOid": head, "baseRefName": "main", "statusCheckRollup": [check]}))

def standin(w, at):
  gh = pathlib.Path(at, "gh")
  gh.write_text(GH)
  gh.chmod(0o755)
  w.env = w.env | {"PATH": f"{at}:{os.environ['PATH']}"}

def opens(w, at, how="FAILURE", verb="create", **more):
  standin(w, at)
  stands(at, "a", how, **more)
  w.go(f"await bash('PATH={at}:$PATH; true {'behind ' * 12}&& gh pr {verb} {URL}')")

def repaired(w):
  """A failed check reaches its agent once a push, and after three repairs that change nothing it stops"""
  with tempfile.TemporaryDirectory() as at:
    opens(w, at)
    got = w.go("+61")
    assert "These checks failed: tests" in got and "assert total broke" in got, got
    w.go("+61")
    assert w.past().count("These checks failed") == 1, w.past()
    for head in "bcd":
      stands(at, head)
      w.go("+61")
    assert w.past().count("These checks failed") == 3 and "still fail after 3 repairs" in w.past(), w.past()
    stands(at, "d", "SUCCESS")
    w.go("+61")
    assert not w.heap.furb.me.pulls[URL]["tries"]
    stands(at, "e", state="MERGED")
    w.go("+601")
    assert not w.heap.furb.me.pulls

def conflicts(w):
  """A conflict reaches it too, until the person stops the repairs"""
  with tempfile.TemporaryDirectory() as at:
    opens(w, at, "SUCCESS", clash="CONFLICTING")
    assert "conflicts with main" in w.go("+61"), w.past()
    w.go('/repairs("off")')
    stands(at, "b")
    assert "These checks failed" not in w.go("+700"), w.past()

def theirs(w):
  """Another's pull request starts nothing"""
  with tempfile.TemporaryDirectory() as at:
    opens(w, at, verb="view")
    assert not w.heap.furb.me.pulls and "These checks failed" not in w.go("+700"), w.past()

def merges(w):
  """A press merges the commit that it showed, never a failing one"""
  with tempfile.TemporaryDirectory() as at:
    standin(w, at)
    asks = lambda: w.do_look("", next(iter(w.kits)), "merge", [at, URL, "a"])
    stands(at, "a")
    assert "a check fails" in str(asks()[1]) and not pathlib.Path(at, "merged").exists()
    stands(at, "b", "SUCCESS")
    assert asks()[1] is None and "--squash --match-head-commit a" in pathlib.Path(at, "merged").read_text()

def counts(w):
  """The first row counts the lines of a new file too, as the changes do, also from a folder below"""
  with tempfile.TemporaryDirectory() as at:
    subprocess.run(f"{BEGIN} && mkdir below && printf 'four\\n' >> a.txt && printf 'one\\ntwo' > new.txt", shell=True, cwd=at, check=True)
    for folder in (at, f"{at}/below"):
      got, why = w.do_look("", next(iter(w.kits)), "stands", [folder])
      assert why is None and (got["files"], got["more"], got["less"]) == (2, 3, 0), (got, why)

def searches(w):
  """git grep -E finds a word by its \\b on a Mac too, as it does on Linux, and a search with none of these signs stays as it was"""
  with tempfile.TemporaryDirectory() as at:
    subprocess.run("git init -q . && printf 'red door\\nredoor\\nsay -E now\\n' > a.txt && git add a.txt", shell=True, cwd=at, check=True)
    own = next(iter(w.kits.values())) / "bin"
    def finds(folder, *words): return subprocess.run(["sh", "-c", 'exec git grep -h "$@"', "sh", *words], cwd=at, env=os.environ | {"PATH": f"{folder}:{os.defpath}"}, stdout=subprocess.PIPE, text=True).stdout
    for words, want in ((("-E", r"\bdoor|\bnone"), "red door\n"), (("-A", "0", "-iE", r"RED\s", "--", "a.txt"), "red door\n"), (("--extended-regexp", r"red\w+$"), "redoor\n"), (("-e", r"-E\b"), "say -E now\n"), (("-F", r"\bdoor"), ""), (("-E", "^(red|say) "), "red door\nsay -E now\n")):
      assert finds(own, *words) == want, (words, finds(own, *words))
    off = pathlib.Path(at, "off")
    off.mkdir()
    (off / "git").write_text((own / "git").read_text().replace("P${one#*E}", "E${one#*E}"))  # the fault, since those of kit.py reach no file but .py
    (off / "git").chmod(0o755)
    assert sys.platform != "darwin" or finds(off, "-E", r"\bdoor") == "", "the git of this Mac finds it by itself, so bin/git can go"

PULL = '{"number": 12, "title": "Adds two numbers", "url": "https://github.com/o/r/pull/12", "state": "OPEN", "isDraft": false, "statusCheckRollup": [{"name": "tests", "status": "COMPLETED", "conclusion": "FAILURE", "detailsUrl": "https://github.com/o/r/runs/9"}]}'
PASSES = PULL.replace('"FAILURE"', '"SUCCESS"').replace('"isDraft": false', '"isDraft": false, "mergeable": "MERGEABLE", "headRefOid": "a", "baseRefName": "main"')
WINDOW = {
  "long": (f"""branch window 5 | The long name of a check that failed stands whole where the first row has room without the way to the folder, and else loses its end
file ../gh #!/bin/sh\\necho '{PULL.replace('"tests"', '"Builds for macOS on each push"')}'
$ git init -q --bare ../o && git remote add origin ../o && git checkout -qb a-branch-whose-name-goes-on-for-forty-five-letters && git push -qu origin HEAD && chmod +x ../gh && echo 'PATH="$HOME/..:$PATH"' | tee "$HOME/.profile" > "$HOME/.zprofile"
open 105x40
see/60 letters #12 ✗ Builds for macOS on each push
open 85x40
see/60 ✗ Builds for
gone each push""", ("left() < measured(marks[2:])", "left() < 0")),
  "thin": (f"""branch window 5 | A narrow window shows the branch too, cut at its end, with the request and the sign of the check that failed
file ../gh #!/bin/sh\\necho '{PULL.replace('"tests"', '"Builds for macOS on each push"')}'
$ git init -q --bare ../o && git remote add origin ../o && git checkout -qb a-branch-whose-name-goes-on-for-forty-five-letters && git push -qu origin HEAD && chmod +x ../gh && echo 'PATH="$HOME/..:$PATH"' | tee "$HOME/.profile" > "$HOME/.zprofile"
set kits.store.looks false
open 80x40
see/60 letters #12 ✗ Builds
open 44x40
see/60 a-branch-whose
see … #12 ✗
open 31x40
see/60 … #12 ✗""", ("max(8, measured(now_[\"branch\"]) + left())", "99")),
  "stops": (f"""branch window 5 | A pull request that its agent repairs says so, and a press stops the repairs
file ../gh #!/bin/sh\\necho '{PASSES.replace('"SUCCESS"', '"FAILURE"')}'
$ git init -q --bare ../o && git remote add origin ../o && git push -qu origin main && chmod +x ../gh && echo 'PATH="$HOME/..:$PATH"' | tee "$HOME/.profile" > "$HOME/.zprofile"
open 130x40
see/60 What should we work on
do {{"do": "run", "in": "main", "code": "me.pulls['https://github.com/o/r/pull/12'] = {{'folder': me.cwd, 'of': '', 'tries': 1, 'bad': [], 'seen': 'a', 'clash': ''}}\\nawait call('look', 'branch', 'counts', ['https://github.com/o/r/pull/12', 1])"}}
window 1
see/60 repairing ■ stop
press ■ stop
see/60 /repairs off
see/60 ✗ tests
gone repairing""", ('return [("  repairing "', 'return [] and [("  repairing "')),
  "apart": ("""branch window 5 | A session on another branch than the first says it in the list of sessions, and the others say none
$ git worktree add -q -b night-shift ../shed
do {"do": "begin", "folder": "$P/../shed", "name": "paint"}
open 150x40
see What should we work on
type /sessions
key enter
see/40 night-shift""", ('name not in (None, "main", "master")', 'False'))}

if __name__ == "__main__":
  only = sys.argv[1:]
  laws = {back: ('"first branch"', '"branch"'), apart: ("folder.encode()", "b'one'"), late: [("END - time.monotonic()", "40"), ("got = was", "got = None")], counts: [('row[:1] == "?" for', "None for"), (' + (text[-1:] not in (b"", b"\\n"))', "")], searches: [], repaired: ('one["seen"] == head', "False"), conflicts: ('me.repairing = on == "on"', "me.repairing = True"), theirs: (r'\bgh\s+pr\s+create\b', r'\bgh\s+pr\b'), merges: ('got["checks"]["bad"] or got["checks"]["run"]: sys', "False: sys")}
  if held := {law: fault for law, fault in laws.items() if not only or law.__name__ in only}: kit.prove(str(HERE), held)
  if held := {name: one for name, one in WINDOW.items() if not only or name in only}: play.prove(str(HERE), held)
