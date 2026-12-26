"""public.py: what a commit would show to strangers that they may not read. The repository is public, and nobody can take back what one push has shown.

It reads the message, the names of files and each added line of each commit that is not at GitHub yet, also of one whose line a later commit takes away. The hook `check/hooks/pre-push` asks it before each push.
It refuses a key by its form, the path of a home folder, and what `.git/info/never-public` holds: words of this machine, one regular expression on each line. It says where and which kind, and never the words.
It reads no image and no other binary file, so it refuses each one whose name the message does not say: five screenshots of a draft were public before anybody saw them. A stand-in for a key in a test is written in two parts.

  python3 -B check/public.py         one planted fault of each kind, and a commit with none
  python3 -B check/public.py --commit    what is about to be committed, since a commit that others stand on already stops the push of everybody
  python3 -B check/public.py REV     what this commit and those below it add to what GitHub has"""
# /// script
# requires-python = ">=3.9"
# ///
import pathlib, re, subprocess, sys, tempfile

KINDS = {f"a key of {kind}" if kind != "no maker" else "a key": re.compile(form) for kind, form in {
  "Anthropic": r"\bsk-ant-[\w-]{16,}", "OpenAI or OpenRouter": r"\bsk-(?!ant-)(?:proj-|or-|svcacct-)?[\w-]{24,}", "GitHub": r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,})",
  "AWS": r"\bAKIA[0-9A-Z]{16}\b", "Google": r"\bAIza[\w-]{30,}|\bya29\.[\w-]{20,}", "Slack": r"\bxox[abposr]-[0-9A-Za-z-]{10,}",
  "another service": r"\b(?:npm_|hf_|glpat-|figd_|ntn_|secret_)[A-Za-z0-9]{20,}|\btskey-\w{4,}|\beyJ[\w-]{15,}\.eyJ[\w-]{15,}\.[\w-]{10,}",
  "no maker": r"-----BEGIN [A-Z ]*PRIVATE KEY-----|(?i:api_?key|token|secret|password)[\"']?\s*[:=]\s*[\"'][\w\-/+]{28,}[\"']"}.items()}
KINDS["an image or another binary file that the title does not name"] = re.compile("^\0$")
KINDS["the name of a private network or a team"] = re.compile(r"\btail[0-9a-f]{4,}\.ts\.net|\bDEVELOPMENT_TEAM\W+[A-Z0-9]{10}\b")
KINDS["the path of a home folder"] = re.compile(re.escape(str(pathlib.Path.home())) + r"\b|/Users/(?!(?:me|you|name|x|ada|bob|runner)\b)\w+")

def git(*words, at): return subprocess.run(["git", "-c", "core.quotePath=false", *map(str, words)], cwd=at, check=True, stdout=subprocess.PIPE).stdout.decode(errors="replace")

def adds(at, *revs):
  """Each line that these commits bring, with its place."""
  for one in git("log", "-p", "--cc", "-U0", "--no-renames", "--no-color", "--no-ext-diff", "--format=%x00%h%n%B%x01", *revs, at=at).split("\0")[1:]:
    head, _, patch = one.partition("\1")
    commit, *said = head.split("\n")
    for text in said: yield f"the message of {commit}", text
    name, n, wide = "", 0, 0  # wide is how many parents a row of the patch speaks of, and 0 above the first part of a file
    for row in patch.split("\n"):
      if found := re.match(r"diff --(?:git a/(.*) b/\1|cc (.*))$", row): name, wide = found[1] or found[2], 0; yield f"the name of {name}", name
      elif not wide and re.match(r"Binary files .* and b/", row) and name.rsplit("/", 1)[-1] not in head: yield name, "\0"
      elif found := re.match(r"(@@+) .*?\+(\d+)", row): wide, n = len(found[1]) - 1, int(found[2]) - 1
      elif wide and "-" not in row[:wide] and row[:1] != "\\":
        n += 1
        if "+" in row[:wide]: yield f"{name}:{n}", row[wide:]

def kinds(at):
  """What nobody else may read, by its kind."""
  kept = pathlib.Path(git("rev-parse", "--path-format=absolute", "--git-common-dir", at=at).strip()) / "info/never-public"
  words = [line for line in (kept.read_text().split("\n") if kept.exists() else []) if line.strip() and line[0] != "#"]
  return {**KINDS, **{f"what line {n} of .git/info/never-public names": re.compile(line, re.I) for n, line in enumerate(words, 1)}}

def faults(at, *revs):
  """Where these commits show what nobody else may read, and of which kind."""
  own = kinds(at)
  return [*dict.fromkeys(f"{place} holds {kind}" for place, text in adds(at, *revs) for kind, form in own.items() if form.search(text))]

def staged(at):
  """What is about to be committed, as a commit that no branch bears."""
  return git("-c", "user.name=a", "-c", "user.email=a@example.com", "commit-tree", git("write-tree", at=at).strip(), "-p", "HEAD", "-m", "-", at=at).strip()

def refusal(found): return f"strangers would read this at GitHub: {'; '.join(found[:8])}{f'; and {len(found) - 8} more' * (len(found) > 8)}. Take it out of each commit that holds it, also when a later one removed it. A stand-in for a key is written in two parts, and an image that strangers may see is named in the title"

def control():
  """Each kind once, at each place where it can stand."""
  keys = ["sk-" + "ant-" + "a1" * 12, "sk-" + "or-" + "b2" * 14, "gh" + "p_" + "c3" * 18, "AK" + "IA" + "D4" * 8, "AI" + "za" + "e5" * 17, "xo" + "xb-" + "1234567890-ab", "hf" + "_" + "f6" * 12, "-----BEGIN RSA " + "PRIVATE KEY-----", "tok" + "en = '" + "g7" * 16 + "'", "tsk" + "ey-auth-h8"]
  home, wrong = "/Us" + "ers/somebody/src", []
  with tempfile.TemporaryDirectory() as folder:
    at = pathlib.Path(folder).resolve()
    def commit(said, files):
      for name, text in files.items(): (at / name).parent.mkdir(exist_ok=True); (at / name).write_text(text)
      git("add", "-A", at=at); git("-c", "user.name=a", "-c", "user.email=a@example.com", "commit", "-q", "--allow-empty", "-m", said, at=at)
    git("init", "-q", at=at)
    commit("first", {".git/info/never-public": "red ?door\n", "old.txt": "one\n"})
    def sees(what, want, *steps):
      base = git("rev-parse", "HEAD", at=at).strip()
      for step in steps: commit(*step)
      got = faults(at, f"{base}..HEAD")
      if len(got) != len(want) or not all(part in one for one, part in zip(got, want)): wrong.append(f"{what}: {got}")
      if any(key in one for key in keys for one in got): wrong.append(f"{what}: it tells the key")
    sees("nothing private", [], ("A tidy change of /Users/me/x", {"old.txt": "one\ntwo sk-short\n"}))
    for n, key in enumerate(keys): sees(f"key {n}", ["a.txt:2 holds a key"], ("a key", {"a.txt": f"line {n}\n{key}\n"}))
    sees("a home", ["b.txt:3 holds the path of a home"], ("a path", {"b.txt": f"1\n2\nat {home}\n4\n"}))
    sees("a network and a team", ["n.txt:1 holds the name of a", "n.txt:2 holds the name of a"], ("both", {"n.txt": "at a.tail" + "0a1b.ts.net\nDEVELOPMENT_TEAM " + "= AB12CD34EF\nDEVELOPMENT_TEAM = $(TEAM)\n"}))
    sees("a word", ["c.txt:1 holds what line 1"], ("a word", {"c.txt": "the Red Door\n"}))
    sees("a message", ["the message of"], ("about the red door", {"old.txt": "three\n"}))
    sees("an image", ["shot.png holds an image"], ("a screen", {"shot.png": "\0one"}))
    sees("an image with its name", [], ("a screen, shot.png", {"shot.png": "\0two"}))
    sees("a name", ["the name of reddoor.txt"], ("a file", {"reddoor.txt": "x\n"}))
    sees("taken away again", ["d.txt:1 holds a key"], ("in", {"d.txt": keys[0] + "\n"}), ("out", {"d.txt": "\n"}))
    sees("what only goes away", [], ("less", {"c.txt": "", "b.txt": "1\n"}))
    (at / "e.txt").write_text(keys[1] + "\n"); git("add", "e.txt", at=at)
    if (got := faults(at, f"HEAD..{staged(at)}")) != ["e.txt:1 holds a key of OpenAI or OpenRouter"]: wrong.append(f"about to be committed: {got}")
  for one in wrong: print(f"FAULT {one}")
  if not wrong: print(f"{len(keys)} keys, a home, a word, a message, a name and a key that went away again are seen, and two commits with none hold")
  return bool(wrong)

if __name__ == "__main__":
  if not sys.argv[1:]: sys.exit(control())
  if sys.argv[1] == "--commit":
    found = faults(".", f"HEAD..{staged('.')}")
    images = [one for one in found if "holds an image" in one]  # its title is not written yet
    if len(found) > len(images): sys.exit(refusal([one for one in found if one not in images]))
    if images: sys.stderr.write(f"Name it in the message of this commit, or no push of anybody goes through: {'; '.join(one.partition(' holds')[0] for one in images)}\n")
  elif found := faults(".", sys.argv[1], "--not", "--remotes"): sys.exit(refusal(found))
