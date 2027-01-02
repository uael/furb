"""The bounds see each way around them that was gone before.
python3 -B check/test_bounds.py"""
import contextlib, os, packages, pathlib, re, shutil, subprocess, sys, tempfile
packages.needs("tiktoken", "python_minifier")
import door, kept, public

here = pathlib.Path(__file__).resolve().parent
words, rows = lambda n: "#" + " word" * (n - 1), lambda n: "let a = 1;\n" * n
doc = lambda n: "'word" + " word" * (n - 3) + "'"  # Python that no minifier makes smaller
ENGINE, MIN, KERNEL, RUST, TESTS = "crates/furb-agent/text/engine.py", "crates/furb-agent/text/engine.min.py", "crates/furb-agent/interpreter/kernel.py", "crates/furb-daemon/src/a.rs", "#[cfg(test)]\nmod tests {\n  fn a() {}\n}\n"
loose = (here / "bounds.py").read_text().replace("4_000, 2_300", "6_000, 9_000")
def gives(area, why="why = 'a'", **sizes): return {"check/given.toml": f"[{area}]\n" + "".join(f"{name} = {n}\n" for name, n in sizes.items()) + why + "\n"}
MAIN = {"main": ""}  # product reads the refusal, sets its word and commits again
HOOK = {"hook": ""}  # git asks its hooks. Else the bounds of the last commit are asked in here, for the time
BOUNDS = (here / "bounds.py").read_text()
MOST = re.search(r"TOKENS, LINES = ([\d_]+), ([\d_]+)", BOUNDS)  # as product sets them
NAMED = re.findall(r"\]\((?!http)([^)#]+\.md)", (here.parent / "README.md").read_text())
REST = int(MOST[2]) - 2_400  # lines of all but the apps
WIDER = BOUNDS.replace(MOST[0], "TOKENS, LINES = 3_000_000, 90_000")
def kit(says, body="pass"): return {"kits/web/agent.py": f"'web'\ndef page():\n  '{says}'\n  {body}\n"}
CASES = [  # what it is, the commits as files, and a word of the refusal of the last one: "" is for one that passes
  ("an engine at its bound, with comments, notes and what is made of it", [{ENGINE: doc(4000) + "\n" + words(900), MIN: doc(4000), "crates/furb-agent/text/AGENTS.md": words(900)}], ""),
  ("an engine above it", [{ENGINE: doc(4001)} | HOOK], "engine whole, tokens: 4,001 of 4,000"),
  ("an engine in two files", [{ENGINE: doc(3000), "crates/furb-agent/text/more.md": words(1100)}], "engine whole"),
  ("a kernel that moves beside its folder", [{"crates/furb-agent/src/more.py": doc(2400)}], "kernel whole"),
  ("another number beside other files", [{"check/bounds.py": loose, ENGINE: doc(5000)}], "only by itself"),
  ("another number by the word of product", [{"check/bounds.py": loose} | MAIN | HOOK], ""),
  ("larger wholes", [{"check/bounds.py": WIDER}], f"all, tokens: {int(MOST[1]):,} to 3,000,000; all, lines: {int(MOST[2]):,} to 90,000"),
  ("an owner who gives himself a size", [gives("sizes", kernel=2500)], "kernel whole, tokens: 2,300 to 2,500"),
  ("an area that counts less", [{".agents/a.md": words(5000)}, {"check/bounds.py": BOUNDS.replace("\\.agents/|", "")}], "texts, tokens: 5,000 less are counted"),
  ("an area that gets another name", [{"check/bounds.py": BOUNDS.replace('"daemon"', '"crates"')} | MAIN], ""),
  ("a word of product for another change", [gives("sizes", kernel=2400) | MAIN, gives("sizes", kernel=2500)], "only product changes"),
  ("an open edit of the bounds", [{ENGINE: doc(5000), "open:check/bounds.py": loose} | HOOK], "engine whole"),
  ("what is made of an older engine", [{ENGINE: doc(3900), MIN: doc(3800)}], "engine whole"),
  ("a size that product weighed again", [gives("sizes", kernel=2500) | MAIN, {KERNEL: doc(2450)}], ""),
  ("a size with no reason", [{"check/given.toml": "[sizes]\nkernel = 2500\n"}], "says why"),
  ("an engine above the word of the owner", [{"check/given.toml": "[sizes]\nengine = 6001\nwhy = 'a'\n"}], "at most 6,000"),
  ("Rust at its bound, with tests", [{RUST: rows(9000) + TESTS, "crates/furb-daemon/tests/b.rs": rows(500)}], ""),
  ("Rust behind its tests", [{RUST: TESTS + rows(REST + 1)}], f"lines: {REST + 1:,} of"),
  ("Rust in long lines", [{RUST: ("/" * 141 + "\n") * (REST // 2 + 1)}], f"lines: {REST // 2 * 2 + 2:,} of"),
  ("a kit that says too much", [kit(words(1100))], "kit web"),
  ("a kit whose bodies are long", [kit("Read.", words(1100))], ""),
  ("two kits that keep a thing under one name", [{"kits/web/agent.py": "'web'\nvars(me).update({'until': 0} | vars(me))\n", "kits/cup/agent.py": "'cup'\nvars(me).update({'until': {}} | vars(me))\n"} | HOOK], "both keep me.until"),
  ("a name that a kit still reads", [{"crates/furb-agent/interpreter/crosses.py": "held = part = 1\n", "kits/cup/agent.py": "'cup'\ndef a(): return held, sys.modules['crosses'].part\n"} | {"force": ""}, {"crates/furb-agent/interpreter/crosses.py": "kept = 1\n"} | HOOK], "kits/cup/agent.py reads held and part"),
  ("a name that another file gives now", [{"crates/furb-agent/interpreter/crosses.py": "held = 1\n", "kits/cup/agent.py": "'cup'\ndef a(): return held\n"} | {"force": ""}, {"crates/furb-agent/interpreter/crosses.py": "kept = 1\n", "crates/furb-agent/interpreter/b.py": "held = 1\n"} | HOOK], ""),
  ("what no agent reads: lists, the license, the pages for people and the website", [{"README.md": words(200000), "CONTRIBUTING.md": words(200000), "docs/a.md": words(200000), "Cargo.lock": words(200000), "LICENSE": words(200000), "crates/a/b.lock": words(200000), "docs/site/a.html": words(500000), "docs/site/a.py": words(500000)}], ""),
  ("the page on the design, the one on kits and each other page that the README names", [{"docs/AGENTS.md": words(int(MOST[1]) - 200_000)} | dict.fromkeys(["docs/design.md", "kits/README.md", *NAMED], words(200_000))], ""),
  ("what agents read or run beside the pages", [{"docs/a.py": words(100000), ".agents/a.md": words(100000), "docs/AGENTS.md": words(int(MOST[1]) - 200_000)}], "all, tokens"),
  ("lines of kits", [{"kits/web/agent.py": "a = 1\n" * (int(MOST[2]) + 1)}], f"all, lines: {int(MOST[2]) + 1:,} of"),
  ("lines of the apps, which have their own bound", [{"apps/a.swift": rows(2401)}], "apps, lines: 2,401 of"),
  ("less, though still above", [{"force": "", ENGINE: doc(6000)}, {ENGINE: doc(5000)}], ""),
  ("elsewhere, though above here", [{"force": "", ENGINE: doc(6000)}, {"docs/a.md": "a"}], ""),
  ("a key that strangers would read", [{"docs/a.md": "ghp_" + "a1B2" * 9} | HOOK], "holds a key of GitHub"),
  ("more, and above before", [{"force": "", ENGINE: doc(6000)}, {ENGINE: doc(6001)}], "engine whole"),
]

WHERE = [  # what `git config furb.branch` names, the folder of the commit, and a word of the refusal
  ("a commit on the branch that is set", "main", ".", ""),
  ("a commit on another branch", "one", ".", "is on main"),
  ("a commit in a linked worktree", "far", "far", "is on far in a linked worktree"),
  ("a commit there where nothing is set", "", "far", ""),
]

KITS = [  # a kit in a repository of its own: what it is, its files, and a word of what is wrong
  ("a kit outside with a long license and README", {"kit.toml": "title = 'a'\n", "a.md": words(9000), "LICENSE": words(9000), "README.md": words(9000)}, ""),
  ("a kit outside that holds too much", {"kit.toml": "title = 'a'\n", "a.md": words(10001)}, "of 10,000 tokens"),
  ("one that says why it needs more", {"kit.toml": "size = { tokens = 11000, why = 'a' }\n", "a.md": words(10001)}, ""),
  ("one that says no why", {"kit.toml": "size = { tokens = 11000 }\n", "a.md": words(10001)}, "says no why"),
  ("one that says too much to an agent", {"kit.toml": "", "agent.py": kit(words(1100))["kits/web/agent.py"]}, "an agent reads"),
  ("a folder with no kit", {"a.md": "a"}, "holds no kit"),
]

def refused(at, bounds):
  """What the bounds of the last commit say of the next one, as the hook asks them."""
  sys.argv[1:] = ["--commit"]
  with contextlib.chdir(at):
    try: exec(bounds, {"__name__": "__main__"})
    except SystemExit as no: return str(no)
  return ""

def blind(name, want, said, ends=True):
  print(*("holds:", name) if (right := ends and want in said) else ("BLIND:", name, said[-400:]))
  return not right

def main():
  missed = 0
  with tempfile.TemporaryDirectory() as folder:
    at = pathlib.Path(folder)
    def git(*words): return subprocess.run(["git", "-c", "user.name=a", "-c", "user.email=a@b", *words], cwd=at, capture_output=True, text=True, start_new_session=True)
    git("init", "-qb", "main")
    for one in "check/builds.py", "check/github.py", "check/wall.py", "docs/check.py":  # what the hook asks of Rust, plays, holders and pages is no matter of a bound
      (at / one).parent.mkdir(exist_ok=True); (at / one).write_text("")
    for one in [*sys.modules.values()]:  # what the hook asks, with all that it imports
      if one.__name__ != "__main__" and pathlib.Path(getattr(one, "__file__", None) or "/").parent == here: shutil.copy(one.__file__, at / "check")
    git("add", "-A")
    git("commit", "-qm", "0")
    git("config", "core.hooksPath", "check/hooks")
    shutil.copytree(here / "hooks", at / "check/hooks")
    shutil.copy(here / "bounds.py", at / "check")
    git("add", "-A")
    assert not (first := git("commit", "-qm", "1")).returncode, first.stderr
    git("tag", "base")
    for name, commits, want in CASES:
      git("reset", "-q", "--hard", "base")
      git("clean", "-qfd")
      git("config", "--unset", "furb.bounds")
      for files in commits:
        for path, text in files.items():
          if path in ("force", "main", "hook"): continue
          one = at / path.removeprefix("open:")
          one.parent.mkdir(parents=True, exist_ok=True)
          one.write_text(text)
          path[:5] == "open:" or git("add", path)
        def commits():
          if not {"hook", "force"} & {*files} and (why := refused(at, git("show", "HEAD:check/bounds.py").stdout)): return why
          got = git("commit", "-qm", name, *["--no-verify"] * ("hook" not in files))
          return got.stderr * bool(got.returncode)
        why = commits()
        if "main" in files and (said := re.search(r"git config furb\.bounds \w+", why)): git(*said[0].split()[1:]); why = commits()
      missed += blind(name, want, why, bool(why) == bool(want))
    git("reset", "-q", "--hard", "base")
    git("worktree", "add", "-qb", "far", "far")
    for name, branch, folder, want in WHERE:
      git("config", *["furb.branch", branch] if branch else ["--unset", "furb.branch"])
      got = git("-C", folder, "commit", "-qm", name, "--allow-empty")
      missed += blind(name, want, got.stderr, bool(got.returncode) == bool(want))
    git("config", "furb.branch", "main")
    git("reset", "-q", "--hard", "base")
    for path, text in {"check/bounds.py": WIDER, **gives("sizes", kernel=2500), "check/hooks/pre-commit": "#!/bin/sh\n"}.items():
      (at / path).write_text(text)
      git("add", path)
      git("commit", "-qm", f"A change of {path}", "--no-verify")
    told = subprocess.run(["uv", "run", "-q", here / "bounds.py", "--range", "base..HEAD"], cwd=at, capture_output=True, text=True).stdout
    for want in f"all, tokens: {int(MOST[1]):,} to 3,000,000", "kernel whole, tokens: 2,300 to 2,500", "pre-commit is another one":
      missed += blind(f"GitHub names what went past the hook: {want}", want, told)
    for name, files, want in KITS:
      shutil.rmtree(at / "furb-web", ignore_errors=True)
      (at / "furb-web").mkdir()
      for path, text in files.items(): (at / "furb-web" / path).write_text(text)
      subprocess.run(["git", "init", "-q", at / "furb-web"], check=True)
      got = subprocess.run(["uv", "run", "-q", here / "bounds.py", "--kits", at / "furb-web"], capture_output=True, text=True)
      missed += blind(name, want, got.stderr, bool(got.returncode) == bool(want))
  sys.exit(bool(missed))

if __name__ == "__main__": main()
