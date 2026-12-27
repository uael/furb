"""commit.py 'TITLE' PATH[:FROM-TO | :NAME] ..: commits these open files on the last commit, and of a file with lines only the open changes that touch FROM to TO as it stands now,
or with a name those of this function, class or value of a Python file, or of a story, as check/stories.toml:sessions.folds: its lines move while others write.

What others have open stays open, and so does what they have in the index. The hooks judge it as each other commit, and when somebody else commits meanwhile it begins again."""
import difflib, os, pathlib, re, subprocess, sys, tempfile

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

def lines_of(path, name):
  """Where a definition stands now, with its decorators. By its lines, since the python3 of a Mac cannot read each file."""
  rows = pathlib.Path(path).read_text().splitlines()
  if path.endswith(".toml"):
    table, _, own = name.partition(".")
    first = next((n for n in range(rows.index(f"[{table}]"), len(rows)) if rows[n].startswith(f"{own} = '''")), None) if f"[{table}]" in rows else None
    if first is None: sys.exit(f"{path} has no story {name}")
    return first + 1, next(n for n in range(first, len(rows)) if rows[n].endswith("'''") and (n > first or rows[n].count("'''") > 1)) + 1
  at = next((n for n, row in enumerate(rows) if re.match(rf"((async )?def|class) {name}\b|{name}\b[^(]*=", row)), None)
  if at is None: sys.exit(f"{path} defines no {name}")
  first, last = at, next((n for n in range(at + 1, len(rows)) if rows[n][:1] not in ("", " ", ")", "]", "}")), len(rows))
  while first and rows[first - 1][:1] == "@": first -= 1
  while not rows[last - 1].strip(): last -= 1
  return first + 1, last

def main():
  if len(sys.argv) < 3: sys.exit(__doc__)
  title, those = sys.argv[1], [re.fullmatch(r"(.+?)(?::(?:(\d+)-(\d+)|([A-Za-z_][\w.-]*)))?", one).groups() for one in sys.argv[2:]]
  os.chdir(git("rev-parse", "--show-toplevel"))
  hooks = pathlib.Path(git("config", "--default", "check/hooks", "core.hooksPath"))
  for _ in range(9):
    with tempfile.TemporaryDirectory() as folder:
      env, head = os.environ | {"GIT_INDEX_FILE": folder + "/index"}, git("rev-parse", "HEAD")
      git("read-tree", head, env=env)
      for path in dict.fromkeys(path for path, *_ in those):
        spans = [lines_of(path, name) if name else first and (int(first), int(last)) for one, first, last, name in those if one == path]
        if None in spans: git("add", "-A", "--", path, env=env); continue
        mode, blob = git("ls-tree", head, "--", path).split()[0], git("hash-object", "-w", "--stdin", input=mine(path, spans, env))
        git("update-index", "--cacheinfo", f"{mode},{blob},{path}", env=env)
      if (tree := git("write-tree", env=env)) == git("rev-parse", head + "^{tree}"): sys.exit("nothing of this is open")
      (message := pathlib.Path(folder, "message")).write_text(title + "\n")
      for hook in [hooks / "pre-commit"], [hooks / "commit-msg", message]:
        if hook[0].exists() and (got := subprocess.run(hook, env=env)).returncode: sys.exit(got.returncode)
      new = git("commit-tree", tree, "-p", head, "-m", title)
    if not git("update-ref", "-m", f"commit: {title}", "HEAD", new, head, fails=True).returncode:
      git("reset", "-q", "--", *{path for path, *_ in those}, fails=True)  # the shared index alone: it ends with 1 when something else is open
      return print(git("show", "--stat", "--format=%h %s", new))
  sys.exit("others committed at each of nine tries: call it again")

if __name__ == "__main__": main()
