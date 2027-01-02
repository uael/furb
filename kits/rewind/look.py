"""The files of a folder as they stood at each message. They stay in a store beside the sessions, and nothing of the folder or of its git changes by it."""
import contextlib, difflib, fcntl, glob, hashlib, json, os, re, shutil, socket, subprocess, sys, time

STORE = os.environ["FURB_PROJECT"] + "/rewind"
WEEKS = STORE + "/????-??"  # beside the files of the sessions, whose ids begin with a 2 too
SESSION = os.path.basename(os.environ["FURB_SESSION"])
os.makedirs(STORE, exist_ok=True)
fcntl.flock(alone := open(f"{STORE}/{SESSION}.lock", "w"), fcntl.LOCK_EX)
APART = "node_modules", ".venv", "__pycache__", ".DS_Store"

def git(at, *words, stdin="", need=True):
  got = subprocess.run(["git", "-c", "core.quotePath=off", *words], cwd=at["top"], input=stdin, capture_output=True, text=True, errors="surrogateescape", env={**os.environ, **at["env"]})
  if got.returncode > 1 and need: sys.exit("git could not read them: " + (got.stderr.strip().splitlines() or ["it says nothing"])[-1])
  return got.stdout

def how(top, one):
  """What stands at a path, or None."""
  with contextlib.suppress(OSError): return os.lstat(f"{top}/{one}")

def walked(top):
  sizes = []
  for here, below, names in os.walk(top):
    below[:] = [one for one in below if one not in APART]
    sizes += [os.lstat(f"{here}/{one}").st_size for one in names]
    if len(sizes) > 2000 or sum(sizes) > 50e6: sys.exit("this folder is no git repository, and outside of one furb copies at most 2,000 files and 50 MB")

def place(folder):
  """Whose files these are, and what git needs to keep them in the store of this week. Four weeks stay."""
  top, week = os.path.realpath(os.path.expanduser(folder)), STORE + time.strftime("/%G-%V", time.gmtime())
  at = {"top": top, "env": {}}
  if not os.path.isdir(week):
    os.makedirs(week, exist_ok=True)
    for old in sorted(glob.glob(WEEKS))[:-4]: shutil.rmtree(old, ignore_errors=True)
  found = git(at, "rev-parse", "--path-format=absolute", "--show-toplevel", "--git-path", "objects", "--git-path", "index", need=False).splitlines()
  if found[2:] and (found[0] == top or git(at, "ls-files", "--", ".")): at["top"], objects, at["index"] = found
  else:  # a folder that no git tracks has one in the store, and nothing in itself
    walked(top)
    own = f"{STORE}/own-{hashlib.sha256(top.encode()).hexdigest()[:16]}"
    objects, at["index"], at["env"] = own + "/objects", "", {"GIT_DIR": own, "GIT_WORK_TREE": top}
    if not os.path.isdir(own):
      git(at, "init", "-q")
      with open(own + "/info/exclude", "w") as file: file.write("\n".join(APART))
  at["mine"] = f"{week}/index-{SESSION}-{hashlib.sha256(at['top'].encode()).hexdigest()[:8]}"
  at["env"].update(GIT_OBJECT_DIRECTORY=week, GIT_ALTERNATE_OBJECT_DIRECTORIES=objects, GIT_INDEX_FILE=at["mine"])
  return at

def notes(mark):
  with open(f"{STORE}/{SESSION}", "a") as file: file.write(json.dumps(mark) + "\n")
  return mark

def keep(row, folder):
  """The files as they are now, for the row of a message."""
  at = place(folder)
  with contextlib.suppress(FileNotFoundError): os.remove(at["mine"] + ".lock")  # of one that was cut off
  try:
    if not os.path.exists(at["mine"]) and os.path.exists(at["index"]): shutil.copy2(at["index"], at["mine"])
    new = [one for one in git(at, "ls-files", "-oz", "--exclude-standard").split("\0") if one]
    if len(new) > 20000: sys.exit(f"{len(new)} files are untracked. Add those that need no copy to .gitignore")
    large = [one for one in new if one[-1] == "/" or (it := how(at["top"], one)) and it.st_size > 20e6]  # a / ends a repository of its own
    git(at, "add", "-A", "--ignore-errors", "--pathspec-from-file=-", "--pathspec-file-nul", stdin="\0".join([".", *(":(exclude,top,literal)" + one.rstrip("/") for one in large)]))
    mark = {"row": row, "top": at["top"], "tree": git(at, "write-tree").strip()}
    return notes(mark) if row else mark
  except SystemExit:
    for one in glob.glob(at["mine"] + "*"): os.remove(one)
    raise

def drops(row):
  """Work began before all of them were read, so what was read is of no moment."""
  notes({"row": row, "tree": ""})

def wishes(words):
  """What the one who goes back wants beside it: files=False leaves them, and the agent reads note there."""
  for old in glob.glob(f"{STORE}/{SESSION}.wish*"): os.remove(old)
  with open(f"{STORE}/{SESSION}.wish", "w") as file: json.dump(words, file)

def asks(**line):
  """What the daemon says of this session."""
  link = socket.socket(socket.AF_UNIX)
  link.connect(os.environ["FURB_HOME"] + "/socket")
  with link, link.makefile("rw") as lines:
    print(json.dumps({"key": "rewind", "in": SESSION, **line}), file=lines, flush=True)
    got = next(one for one in map(json.loads, lines) if {"given", "refused"} & one.keys() and "rewind" in str(one)[:99])
  return got["given"]["value"] if "given" in got else sys.exit(got["refused"]["why"])

READS = re.compile(r"""\s*((cd|ls|cat|head|tail|wc|grep|rg|echo|printf|pwd|which|test|stat|file|du|df|date|sleep|sort|uniq|cut|tr|jq|ps|diff|sed -n|find(?!.* -(delete|exec|ok))|git (-\S+ (\S+ )?)*(diff|log|status|show|grep|blame|ls-files|rev-parse))\b((?!\$\()[^>`])*)?$""")
def reads(line): return all(map(READS.match, re.split(r"&&|\|\||[;|\n]", re.sub(r"\d?>(&\d|/dev/null)", "", line))))

def past(to, last):
  """What the agent or a person did from a row to another one, by the log: when each command that does more than read, each write and each way back began and ended, how many commands these were, and the writes that took, by their files."""
  calls, ends, writes, row = {}, {}, {}, 1 << 40
  while row > to:
    page = asks(do="past", before=row, most=1000)
    for one in reversed(page["rows"]):  # an end can stand there again after each way back, and the first one counts
      if one["did"] == "ended": ends[one["name"]] = one
      elif one["did"] == "call" and one["row"] >= to and (((one["by"] or "first")[:5] != "first" or one["by"] == "first rewind") and (one["kind"] == "write" or one["kind"] == "bash" and not reads(one["words"][0])) or one["kind"] == "look" and one["words"][1] == "goes"): calls[one["name"]] = one  # what a kit runs by itself is none of his work
    if page.get("first") or not page["rows"]: break
    row = page["rows"][0]["row"]
  spans = {name: (one["row"], one["at"] - .01, ends.get(name, {"at": time.time()})["at"] + .05, one["kind"]) for name, one in reversed(calls.items())}
  for name, (row, _, end, kind) in spans.items():
    if kind == "write" and row <= last and not ends.get(name, {"fails": 1})["fails"]: writes.setdefault(os.path.realpath(whole(*calls[name]["words"][2::-2])), []).append((row, end))
  return [*spans.values()], sum(kind == "bash" and row <= last for row, *_, kind in spans.values()), writes

def whole(at, path): return os.path.join(os.path.expanduser(at), os.path.expanduser(path))
def wrote(row):
  """Of a write its file, what the agent knew to stand there and what it wrote."""
  path, new, at, was = asks(do="whole", row=row)["words"][:4]
  return whole(at, path), was or None, new  # the log tells no file from an empty one
def text(path):
  with contextlib.suppress(FileNotFoundError), open(path, encoding="utf-8") as file: return file.read()
def few(those): return ", ".join(those[:12]) + f" and {len(those) - 12} more" * (len(those) > 12)

def joined(old, one, two):
  """A text with what two others changed in it, where None is no file. ValueError when both changed the same lines."""
  if one in (old, two): return two
  if two == old: return one
  if None in (old, one, two): raise ValueError
  rows, made, at, last = old.split("\n"), [], 0, None
  steps = [(i, j, n, new[k:l]) for n, new in enumerate((one.split("\n"), two.split("\n"))) for how_, i, j, k, l in difflib.SequenceMatcher(None, rows, new).get_opcodes() if how_ != "equal"]
  for i, j, _, new in sorted(steps):
    if last != (i, j, new):
      if last and (i < at or last[:2] == (i, j)) and (new or last[2]): raise ValueError
      made, at = made + rows[at:i] + new, max(at, j)
    last = i, j, new
  return "\n".join(made + rows[at:])

def without(was, steps, when, now, ran):
  """A text with nothing of the agent in it: what stood there first, with each change that others made between its writes. What changed while a command ran counts as done by that."""
  kept, stood, since = was, was, 0
  for begin, end, before, new in [*steps, (when, when or 1 << 40, now, now)]:
    since = begin or since
    if (before or "") != (stood or "") and not any(b < end and since < e for b, e in ran): kept = joined(stood, kept, before)
    stood, since = new, end
  return kept

def backs(names, back):
  """The files without what some writes changed in them, or with it again: all, or none and why."""
  files = {}
  for row in sorted(map(int, names), reverse=not back):
    path, *both = wrote(row)
    was, new = both[::-1] if back else both
    if path not in files: files[path] = [text(path)] * 2
    try: files[path][1] = joined(new, files[path][1], was)
    except ValueError: sys.exit(f"{path} wasn't changed: a later edit touches the lines of write{row}. Undo that one first")
  return files

def goes(to, row, folder):
  """Take what the agent did since a row out of the files, and keep what others changed in them. With 0 for the row of now it only says what would become of them."""
  wish, path, says = {}, f"{STORE}/{SESSION}", []
  if row:
    with contextlib.suppress(FileNotFoundError): os.replace(path + ".wish", f"{path}.wish{row}")  # the kit begins anew on this way, and asks again
    with contextlib.suppress(FileNotFoundError), open(f"{path}.wish{row}") as file: wish = json.load(file)
  gives = {"says": says, "puts": {}, "note": wish.get("note", ""), "still": wish.get("still")}
  try: gives["puts"] = turns(to, row, folder, says) if wish.get("files", True) else says.append("Files stay as they are, as asked.") or {}
  except SystemExit as why: says[:] = [f"Files stay as they are: {why}."]
  return gives

def turns(to, row, folder, says):
  last = row or 1 << 40
  spans, ran, writes = past(to, last)
  if all(one > last for one, *_ in spans): says.append("No files change."); return {}
  marks = [json.loads(one) for one in open(f"{STORE}/{SESSION}")] if os.path.exists(f"{STORE}/{SESSION}") else []
  near = min((one["row"] for one in marks if one["row"] >= to), default=row)  # a /clear has none of its own, and what stood there stands until the next work
  then = next((one for one in reversed(marks) if one["row"] == near), None) or {"top": folder, "tree": ""}
  now = next((one for one in marks if one["row"] == row), None) or keep(row, then.get("top", folder))  # one that was cut off goes on from there, and what stands now can come again by its row
  at = place(now["top"])
  at["env"]["GIT_ALTERNATE_OBJECT_DIRECTORIES"] += "".join(":" + one for one in glob.glob(WEEKS))
  top, tree = now["top"], then["tree"] if not any(one < near for one, *_ in spans) and then["tree"] and git(at, "cat-file", "-t", then["tree"], need=False) == "tree\n" else ""
  rows = git(at, "diff-tree", "-r", "-z", "--no-renames", "--name-status", now["tree"], tree).split("\0") if tree else []
  change = dict(zip(rows[1::2], rows[::2]))  # with no tree, between two messages or from before the four weeks, only the writes go back
  kept, own = {*change, *git(at, "ls-files", "-z").split("\0")}, {os.path.relpath(path, top): those for path, those in writes.items()}
  works = lambda it: [(begin, end) for one, begin, end, kind in spans if kind != "write" and (it or one <= last)]
  mine = lambda it: any(begin <= it.st_ctime <= end for _, begin, end, _ in spans) if it else works(it)  # nothing says when a file went
  puts, back, both, stay = {}, [], [], []
  for one in [*change, *(one for one in own if one not in kept or not tree)]:
    it = how(top, one)
    if one not in own: (back if mine(it) or not it and change[one] == "D" else stay).append(one); continue
    try:
      now_, steps = text(f"{top}/{one}"), [(0, end, *wrote(n)[1:]) for n, end in own[one]]
      was = steps[0][2] if one not in change else None if change[one] == "D" else git(at, "cat-file", "blob", f"{tree}:{one}")
      left = without(was, steps, it and it.st_ctime, now_, works(it))
    except ValueError: stay.append(one); continue
    if one in change or left != was or left != now_: (back if left == was else stay if left == now_ else both).append(one)
    if left != now_ and (left != was or one not in change): puts[os.path.normpath(f"{top}/{one}")] = [now_, left]
  apart = [one for one in git(at, "ls-files", "-oz", "--directory").split("\0") if one and one not in own and not {*one.split("/")} & {*APART} and mine(how(top, one))] if tree else []
  did = "Restored" if row else "Restores"
  says += [f"{said}: {few(sorted(those))}." for said, those in ((did, back), (did + ", keeping what a person or another agent changed in them", both), ("Left alone, since a person or another agent changed them", stay), ("Left alone, since furb has no copy of them", apart)) if those] or ["No files change."]
  if ran: says.append(f"What {ran} command{'s' * (ran > 1)} did{' outside this folder' * bool(tree)} can't be undone.")
  if not row: return {}
  for one in back:
    if change.get(one) != "D" or not how(top, one): continue
    os.remove(f"{top}/{one}")
    with contextlib.suppress(OSError): os.removedirs(os.path.dirname(f"{top}/{one}"))
  if tree:
    os.makedirs(top, exist_ok=True)
    at["env"]["GIT_INDEX_FILE"] = at["mine"] + ".then"
    git(at, "read-tree", tree)
    git(at, "checkout-index", "-f", "-z", "--stdin", stdin="\0".join(one for one in back if change.get(one, "D") != "D"))
  keep(row + 1, top)
  return puts
