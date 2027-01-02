import ast, os, re, shutil, subprocess, sys, tempfile, time

MOST = 100_000

def git(folder, *words, need=True, said="", **env):
  got = subprocess.run(["git", "-c", "core.quotePath=off", *words], cwd=os.path.expanduser(folder), capture_output=True, text=True, errors="replace", input=said, env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", **env})
  if got.returncode and need: sys.exit(got.stderr.strip() or f"git {words[0]} ended with {got.returncode}")
  return got.stdout

def changed(folder, since="HEAD"):
  """The top of the repository, the way from there to the folder, and the diff from a commit, or from where a branch left, with new files, one text for each file. Or why there is none."""
  if os.path.isfile(os.path.join(os.path.expanduser(folder), since)): return changed(folder) | {"file": since}
  try: return differs(folder, since)
  except SystemExit as why: return {"why": str(why)}
def differs(folder, since):
  now, (top, prefix) = time.time(), git(folder, "rev-parse", "--show-toplevel", "--show-prefix").split("\n")[:2]
  born = git(top, "rev-parse", "-q", "--verify", "HEAD", need=False)
  base = git(top, "merge-base", "HEAD", since).strip() if born else git(top, "hash-object", "-t", "tree", os.devnull).strip()
  with tempfile.TemporaryDirectory() as at:
    own = os.path.join(top, git(top, "rev-parse", "--git-path", "index").strip())
    if os.path.exists(own): shutil.copy2(own, at + "/index")  # with its time, by which git sees a change of the same second
    git(top, "add", "-A", "-N", ".", GIT_INDEX_FILE=at + "/index")
    got = git(top, "diff", "--src-prefix=a/", "--dst-prefix=b/", "--no-ext-diff", "--no-color", "--submodule=short", "--full-index", "-M", base, GIT_INDEX_FILE=at + "/index")
  plain = lambda name: ast.literal_eval(name) if name[0] == '"' else name  # git writes a name with a quote or a tab as a text of C
  files, left = re.split(r"(?m)^(?=diff --git )", got)[1:], 1_500_000
  for n, one in enumerate(files):
    head = one.partition("\n@@ ")[0]
    first, was, body = head.partition("\n")[0], re.search(r"(?m)^rename from (.*)\nrename to (.*)", head), one[len(head) + 1:]
    path = plain(was[2]) if was else plain(first[len(first) // 2 + 6:])[2:]  # it holds the path twice, and no sign where it begins again
    letter = "R" if was else "A" if "\nnew file" in head else "D" if "\ndeleted file" in head else "M"
    more, less, most = body.count("\n+"), body.count("\n-"), min(MOST, max(left, 1000))
    if len(body) > most: body = body[:most].rpartition("\n")[0] + f"\n@@ -1 +1 @@ {body.count(chr(10), most)} more lines of this file, too many to show here\n"
    left -= len(body)
    files[n] = dict(path=path, of=(re.findall(r"(?m)^index (\w+)\.\.(\w+)", head) or [["", ""]])[0], letter=letter, name=f"{plain(was[1])} → {path}" if was else path, more=more, less=less, body=body,
      kind="" if "\nBinary files" not in head else "image" if letter != "D" and re.search(r"(?i)\.(png|jpe?g|gif|webp)$", path) else "no text",
      at=next((os.lstat(at).st_mtime for at in (f"{top}/{path}", os.path.dirname(f"{top}/{path}")) if os.path.lexists(at)), 0))
  git(top, "hash-object", "-w", "--stdin-paths", need=False, said="\n".join(f["path"] for f in files[:999] if not f["kind"] and os.path.isfile(at := f"{top}/{f['path']}") and os.path.getsize(at) < 10 * MOST))  # went() needs these. git drops them after two weeks
  return dict(top=top, prefix=prefix, base=base, now=now, files=files)

def went(top, old, new, n):
  """Where a line of one text is in another, and whether it is that line still: exactly, or with no regard to blanks."""
  near = n
  for how in [], ["-w"]:
    far = 0
    for a, had, b, has in re.findall(r"(?m)^@@ -(\d+),?(\d*) \+(\d+),?(\d*)", git(top, "diff", "-U0", "--no-ext-diff", "--no-color", *how, old, new, need=False)):
      had, has = int(had or 1), int(has or 1)
      a, b = int(a) + (not had), int(b) + (not has)
      if n < a: return n + far, True
      if n < a + had: near = b + max(0, min(n - a, has - 1)); break
      far = b + has - a - had
    else: return n + far, True
  return near, False
