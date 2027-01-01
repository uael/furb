"""The rule files of a folder, and which known files changed."""
import glob, hashlib, os, re, time

def read(path):
  try:
    with open(os.path.expanduser(path), encoding="utf-8", errors="replace", newline="") as file: return file.read().replace("\r\n", "\n")
  except OSError: return ""

def digest(text): return hashlib.sha256(text.strip().encode()).hexdigest()

def whole(path, seen):
  """A rule file with what it imports as @path, which a copy of it elsewhere takes from its own folder. Each text comes once. seen holds [digest, file, lines] of each: the head alone of one for some paths, no file of one that only imports, -1 lines of one that is no UTF-8."""
  text = every = read(path).rstrip()
  if head := re.match(r"---\n(.+\n)*?paths:.*\n(.+\n)*---[ \t]*(?=\n|\Z)", text): text = head[0]
  if not text or (key := (text, os.path.realpath(os.path.dirname(path)))) in seen: return ""
  had = any(text == one for one, _ in seen)
  own = re.sub(r"@\S+|\s", "", text)
  seen[key] = digest(text), [os.path.normpath(path) if own else "", -1 if "\ufffd" in every else head and text.count("\n") + 1]
  names = re.findall(r"(?m)(?:^|\s)@([\w~./-]*\w)", re.sub(r"(?s)```.*?```|`[^`\n]*`", "", text))  # an image holds a \0
  more = [whole(at, seen) for one in names if "\0" not in read(at := one if one[0] in "~/" else os.path.join(os.path.dirname(path), one))]
  return "\n\n".join(filter(None, [text if own and not had else "", *more]))

def up(folder): return [folder, *(up(above) if (above := os.path.dirname(folder)) != folder else [])]

def now(cwd, wrote, names, rules, files, own="", last=()):
  """What is new to an agent with these digests, whose model has the names own: {path: [text, whether it knows what is new, digests of its files]} of the rules here, nearest to each folder in wrote and of before, {path: text} of its files, {folder: its nearest rules}, the notes on other models, which of the rules in last are still there, and home and the folder of the session."""
  full, place = lambda path: os.path.abspath(os.path.expanduser(path)), lambda path: os.path.realpath(os.path.expanduser(path))
  find = lambda folder, name: sorted(glob.glob(os.path.join(glob.escape(folder), name), recursive=True))
  plain = lambda folder: [path for name in names for path in find(folder, name)]
  notes = lambda folder, mine=True: [path for path in find(folder, "AGENTS.*.md") if path not in plain(folder) and (f"-{os.path.basename(path)[7:-3]}-" in own) == mine]
  there = lambda folder: plain(folder) + notes(folder)
  if any(not read(path) for path, had in {**files, **rules}.items() if had not in ({}, digest("")) and (path in rules or os.path.isfile(full(path)))): time.sleep(0.3)  # one that is written anew is empty for a moment
  nearest = lambda folder: there(folder) if plain(folder) or (over := os.path.dirname(folder)) == folder else nearest(over) + there(folder)  # what one model has there hides no rule of all above
  above, seen = up(full(cwd)), {}
  others = [path for folder in dict.fromkeys([full("~/.agents"), *above, *sum(map(up, wrote), [])]) for path in notes(folder, False)]
  near = {one: nearest(one) for one in [*wrote, above[0]]}  # the folders above each one, never those below
  at, had = {}, {}  # each file once, by the name that the agent knows, and what it holds before a copy of that
  for path in [*[path for path in rules if path not in notes(os.path.dirname(full(path)), False)], "~/.agents/AGENTS.md", *there(full("~/.agents")), "~/.claude/CLAUDE.md", "~/.codex/AGENTS.md", "~/.pi/agent/AGENTS.md", "~/.config/opencode/AGENTS.md", *sum(map(there, above[::-1]), []), *sum(near.values(), [])]: at.setdefault(place(path), full(path))
  for path in files: had.setdefault(place(path), []).append(path)
  new, known = {}, {full(path): one for path, one in rules.items()}
  for path in at.values():
    before, start = known.get(path, {}), len(seen)
    parts = dict([*seen.values()][start:]) if (text := whole(path, seen)) else before if os.path.isfile(path) and {*before} <= {*dict(seen.values())} else {}
    if {*parts} != {*before}: new[path] = [text, bool(more := {*parts} - {*before}) and more <= {*files.values()}, parts]
  now = {those[-1]: (read(one), {files[name] for name in those}) for one, those in had.items() if one not in at and os.path.isfile(one)}
  return new, {path: text for path, (text, those) in now.items() if digest(text) not in those}, {one: [at[place(path)] for path in found] for one, found in near.items()}, others, [path for path in last if os.path.isfile(full(path))], os.path.expanduser("~"), os.getcwd()
