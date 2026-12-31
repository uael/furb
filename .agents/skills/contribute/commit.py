"""commit.py 'TITLE' PATH[:FROM-TO | :LINE | :NAME] ..: commits the open changes of these files alone, or those of these lines, this definition or this story, also one that you deleted. What others have open or in the index stays so. land() in contribute.py calls it. With --tree in place of the title it commits nothing and prints the last commit and what this one would make of it, as a tree: so a reader sees that and no more."""
import difflib, os, pathlib, re, subprocess, sys, tempfile, time

def git(*words, fails=False, **more):
  got = subprocess.run(["git", *words], capture_output=True, **more)
  if got.returncode and not fails: sys.exit((got.stderr or got.stdout).decode(errors="replace") or f"git {' '.join(words)} ended with {got.returncode}")
  return got if fails else got.stdout.decode().strip()

def mine(path, spans, env):
  """The file as the last commit has it, with the open changes that touch one of these spans of lines. All at once: two stories that touch are one change."""
  old = subprocess.run(["git", "show", f":{path}"], capture_output=True, check=True, env=env).stdout.decode().splitlines(True)
  new, out, idle = pathlib.Path(path).read_text().splitlines(True), [], {*spans}
  for what, a, b, c, d in difflib.SequenceMatcher(None, old, new, False).get_opcodes():
    hit = {(first, last) for first, last in spans if what != "equal" and (c < last and d >= first if d > c else first - 1 <= c <= last)}
    out += new[c:d] if hit else old[a:b]
    idle -= hit
  if idle: sys.exit(f"{path} has no open change at the lines {', '.join(f'{first} to {last}' for first, last in sorted(idle))}")
  return "".join(out).encode()

def spans_of(path, name, env):
  """The lines of a story or a definition as it stands now, or the place where one stood that is deleted."""
  if name[0].isdigit(): return int(name.split("-")[0]), int(name.split("-")[-1])
  new, old = pathlib.Path(path).read_text().splitlines(), subprocess.run(["git", "show", f":{path}"], capture_output=True, check=True, env=env).stdout.decode().splitlines()
  if now := lines_of(new, path, name): return now
  if not (was := lines_of(old, path, name)): sys.exit(f"{path} has no {name}, now or in the last commit")
  return next((c + 1, d) for what, a, b, c, d in difflib.SequenceMatcher(None, old, new, False).get_opcodes() if what != "equal" and a < was[1] and b >= was[0])

def lines_of(rows, path, name):
  """Where a definition stands in these rows, with its decorators. By its lines, since the python3 of a Mac cannot read each file."""
  if path.endswith(".toml"):
    table, _, own = name.partition(".")
    begins = rows.index(f"[{table}]") + 1 if f"[{table}]" in rows else len(rows)
    ends = next((n for n in range(begins, len(rows)) if re.fullmatch(r"\[[\w.-]+\]", rows[n])), len(rows))
    first = next((n for n in range(begins, ends) if rows[n].startswith(f"{own} = '''")), None)
    if first is None: return None
    return first + 1, next(n for n in range(first, len(rows)) if rows[n].endswith("'''") and (n > first or rows[n].count("'''") > 1)) + 1
  at = next((n for n, row in enumerate(rows) if re.match(rf"((async )?def|class) {name}\b|{name}\b[^(]*=", row)), None)
  if at is None: return None
  first, last = at, next((n for n in range(at + 1, len(rows)) if rows[n][:1] not in ("", " ", ")", "]", "}")), len(rows))
  while first and rows[first - 1][:1] == "@": first -= 1
  while not rows[last - 1].strip(): last -= 1
  return first + 1, last

def built(those, env):
  """The last commit, and its tree with these open changes in it, which stands in the index of env then."""
  git("read-tree", head := git("rev-parse", "HEAD"), env=env)
  for path in dict.fromkeys(path for path, *_ in those):
    spans = [name and spans_of(path, name, env) for one, name in those if one == path]
    if None in spans: git("add", "-A", "--", path, env=env); continue
    mode, blob = git("ls-tree", head, "--", path).split()[0], git("hash-object", "-w", "--stdin", input=mine(path, spans, env))
    git("update-index", "--cacheinfo", f"{mode},{blob},{path}", env=env)
  if (tree := git("write-tree", env=env)) == git("rev-parse", head + "^{tree}"): sys.exit("nothing of this is open")
  return head, tree

def main():
  if len(sys.argv) < 3: sys.exit(__doc__)
  title, those = sys.argv[1], [re.fullmatch(r"(.+?)(?::(\d+(?:-\d+)?|[A-Za-z_][\w.-]*))?", one).groups() for one in sys.argv[2:]]
  os.chdir(git("rev-parse", "--show-toplevel"))
  hooks = pathlib.Path(git("config", "--default", "check/hooks", "core.hooksPath"))
  judged = None  # the commit on which the hooks said yes to these files as they are
  for _ in range(9):
    with tempfile.TemporaryDirectory() as folder:
      env = os.environ | {"GIT_INDEX_FILE": folder + "/index"}; head, tree = built(those, env)
      if title == "--tree": return print(head, tree)
      (message := pathlib.Path(folder, "message")).write_text(title + "\n")
      if not judged or git("diff", "--name-only", judged, head, "--", *{path for path, *_ in those}):  # what others landed beside it is judged already, and both together by the push
        got, late = None, False
        for hook in [hooks / "pre-commit"], [hooks / "commit-msg", message]:
          if not hook[0].exists(): continue
          got = subprocess.run(hook, env=env, stderr=subprocess.PIPE, text=True)
          late = got.returncode and "REFUSED: another commit landed" in got.stderr  # its last word, so all before it held
          if got.stderr and not late: print(got.stderr, end="", file=sys.stderr, flush=True)
          if got.returncode and not late: break
        if got and got.returncode and not late:
          if git("rev-parse", "HEAD") == head: sys.exit(got.returncode)
          print("Others committed while the hooks judged this against the commit before, so they judge it again", file=sys.stderr); continue
        judged = head
        if late: continue
      new = git("commit-tree", tree, "-p", head, "-F", message)
    if not git("update-ref", "-m", f"commit: {title}", "HEAD", new, head, fails=True).returncode:
      print(git("show", "--stat", "--format=%h %s", new), flush=True)
      (landed := pathlib.Path.home() / ".cache/furb/landed").parent.mkdir(parents=True, exist_ok=True)
      with landed.open("a") as file: file.write(f"{new} {os.environ.get('FURB_NAME', '')}\n")  # who hears what is found behind the push
      for _ in range(600):
        if b"index.lock" not in git("reset", "-q", "--", *{path for path, *_ in those}, fails=True).stderr: return  # it ends with 1 when something else is open
        time.sleep(1)  # another commit holds that index while its hooks judge. Left as it is, it would take these lines back with the next commit that names no path
      return print("Another commit held the shared index for ten minutes, so it has the older lines of these files. Once .git/index.lock is gone: git reset -- " + " ".join({path for path, *_ in those}), file=sys.stderr)
  sys.exit("others committed at each of nine tries: call it again")

if __name__ == "__main__": main()
